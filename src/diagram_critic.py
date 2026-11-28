"""Closed-loop geometry + aesthetics gate for diagrams, tables and charts.

* Diagrams: exact checks on the renderer's geometry sidecar (overlapping boxes, clipped or
  colliding labels, crossed connectors, connectors through cards, column-width fit) plus a raster
  check of the exported 300-400 DPI image (pure white background, ink coverage). Pass requires
  zero geometric violations and an aesthetic score >= 95.
* Tables: compiles the LaTeX table at the target width with ``pdflatex`` and fails on any
  ``Overfull \\hbox``; the rendered page is rasterised to measure the ink width.
* Charts: delegates to ``scholar_viz.viz_critic`` (label/tick collision + style scoring).

``refine()`` re-renders a diagram up to three times, mutating the layout after each failed
critique, and logs the (rejected, chosen) spec pair for DPO training when it repairs one.
"""

from __future__ import annotations

import copy
import json
import re
import shutil
import subprocess
import tempfile
from dataclasses import dataclass
from itertools import combinations
from pathlib import Path

from structural_dpo_collector import log_pair
from studio_common import GateResult, Issue

AESTHETIC_MIN = 95.0
MAX_ITER = 3
PALETTE_TONES = {"slate", "teal", "amber", "coral", "lavender"}


# ----------------------------------------------------------------------------- geometry

def _inter(a, b, tol: float = 0.0) -> bool:
    return a[0] < b[2] - tol and b[0] < a[2] - tol and a[1] < b[3] - tol and b[1] < a[3] - tol


def _inside(inner, outer, tol: float = 0.6) -> bool:
    return (inner[0] >= outer[0] - tol and inner[1] >= outer[1] - tol
            and inner[2] <= outer[2] + tol and inner[3] <= outer[3] + tol)


def _segments(points) -> list[tuple[tuple[float, float], tuple[float, float]]]:
    return [(tuple(points[i]), tuple(points[i + 1])) for i in range(len(points) - 1)]


def _orient(p, q, r) -> float:
    return (q[0] - p[0]) * (r[1] - p[1]) - (q[1] - p[1]) * (r[0] - p[0])


def _proper_cross(s1, s2, eps: float = 1e-6) -> bool:
    """True when the two segments cross at a point interior to both."""
    p1, p2 = s1
    q1, q2 = s2
    d1, d2 = _orient(q1, q2, p1), _orient(q1, q2, p2)
    d3, d4 = _orient(p1, p2, q1), _orient(p1, p2, q2)
    return ((d1 > eps and d2 < -eps) or (d1 < -eps and d2 > eps)) and \
           ((d3 > eps and d4 < -eps) or (d3 < -eps and d4 > eps))


def _seg_hits_box(seg, box, shrink: float = 1.0) -> bool:
    x0, y0, x1, y1 = box[0] + shrink, box[1] + shrink, box[2] - shrink, box[3] - shrink
    (ax, ay), (bx, by) = seg
    # Liang-Barsky clip
    t0, t1 = 0.0, 1.0
    dx, dy = bx - ax, by - ay
    for p, q in ((-dx, ax - x0), (dx, x1 - ax), (-dy, ay - y0), (dy, y1 - ay)):
        if abs(p) < 1e-12:
            if q < 0:
                return False
            continue
        t = q / p
        if p < 0:
            t0 = max(t0, t)
        else:
            t1 = min(t1, t)
        if t0 > t1:
            return False
    return t1 - t0 > 1e-6


def check_geometry(geo: dict) -> list[Issue]:
    issues: list[Issue] = []
    W, H = geo["width_in"] * 72, geo["height_in"] * 72
    nodes = {n["id"]: n for n in geo["nodes"]}
    for a, b in combinations(geo["nodes"], 2):
        if _inter(a["bbox"], b["bbox"], 0.25):
            issues.append(Issue("HIGH", "box-overlap", f"'{a['id']}' overlaps '{b['id']}'"))
    for a, b in combinations(geo["zones"], 2):
        if _inter(a["bbox"], b["bbox"], 0.25):
            issues.append(Issue("HIGH", "zone-overlap", f"zone '{a['id']}' overlaps '{b['id']}'"))
    zones = {z["id"]: z for z in geo["zones"]}
    for t in geo["texts"]:
        kind, _, owner = t["id"].partition(":")
        if not _inside(t["bbox"], [0, 0, W, H], 0.1):
            issues.append(Issue("HIGH", "clipped-label", f"{t['id']} leaves the canvas"))
        container = nodes.get(owner) if kind in ("text", "badge") else (
            zones.get(owner) if kind == "zonelabel" else None)
        if container and not _inside(t["bbox"], container["bbox"]):
            issues.append(Issue("HIGH", "clipped-label", f"{t['id']} overflows its container",
                                suggestion="wrap the label or reduce the font size"))
    for a, b in combinations(geo["texts"], 2):
        if _inter(a["bbox"], b["bbox"], 0.3):
            issues.append(Issue("HIGH", "label-collision", f"{a['id']} collides with {b['id']}"))
    for e in geo["edges"]:
        for seg in _segments(e["points"]):
            for nid, n in nodes.items():
                if nid in (e["src"], e["dst"]):
                    continue
                if _seg_hits_box(seg, n["bbox"]):
                    issues.append(Issue("HIGH", "edge-through-box",
                                        f"edge {e['src']}->{e['dst']} passes through '{nid}'"))
                    break
    for e1, e2 in combinations(geo["edges"], 2):
        shared = {e1["src"], e1["dst"]} & {e2["src"], e2["dst"]}
        if shared:
            continue
        if any(_proper_cross(s1, s2) for s1 in _segments(e1["points"])
               for s2 in _segments(e2["points"])):
            issues.append(Issue("HIGH", "edge-crossing",
                                f"{e1['src']}->{e1['dst']} crosses {e2['src']}->{e2['dst']}",
                                suggestion="reorder nodes (barycentre) or use orthogonal bus"))
    target = geo.get("target_width_in")
    if target and abs(geo["width_in"] - target) > 0.01:
        issues.append(Issue("HIGH", "width-fit", f"figure is {geo['width_in']:.2f} in, column "
                            f"is {target:.2f} in"))
    return _dedupe(issues)


def _dedupe(issues: list[Issue]) -> list[Issue]:
    seen, out = set(), []
    for i in issues:
        key = (i.rule, i.message)
        if key not in seen:
            seen.add(key)
            out.append(i)
    return out


# ------------------------------------------------------------------------------ raster

def raster_stats(image_path: str | Path) -> dict:
    import matplotlib.image as mpimg
    import numpy as np

    img = mpimg.imread(str(image_path))
    if img.dtype != np.uint8:
        img = (img * 255).astype(np.uint8)
    rgb = img[..., :3].astype(int)
    h, w = rgb.shape[:2]
    k = max(2, min(h, w) // 100)
    corners = np.concatenate([rgb[:k, :k].reshape(-1, 3), rgb[:k, -k:].reshape(-1, 3),
                              rgb[-k:, :k].reshape(-1, 3), rgb[-k:, -k:].reshape(-1, 3)])
    ink = (rgb.min(axis=2) < 235).mean()
    return {"px_w": w, "px_h": h, "corner_min": int(corners.min()), "ink": float(ink)}


def aesthetic_score(geo: dict, raster: dict | None, n_geometry: int) -> tuple[float, list[Issue]]:
    score, issues = 100.0, []

    def ded(points: float, sev: str, rule: str, msg: str):
        nonlocal score
        score -= points
        issues.append(Issue(sev, rule, msg))

    if "Times" not in geo.get("font", ""):
        ded(6, "MEDIUM", "typography", f"font is {geo.get('font')}, not Times New Roman")
    if geo.get("min_font_size", 8) < 6.0:
        ded(10, "HIGH", "legibility", f"smallest text {geo['min_font_size']:.1f} pt < 6 pt")
    elif geo.get("min_font_size", 8) < 6.5:
        ded(3, "LOW", "legibility", f"smallest text {geo['min_font_size']:.1f} pt")
    if geo.get("linewidth", 0.75) > 1.0:
        ded(4, "LOW", "hairline", "card borders heavier than 1 pt")
    if geo.get("background", "#FFFFFF").upper() != "#FFFFFF":
        ded(10, "HIGH", "background", "background is not pure white")
    tones = set(geo.get("tones", []))
    if tones - PALETTE_TONES:
        ded(5, "MEDIUM", "palette", f"non-palette tones {sorted(tones - PALETTE_TONES)}")
    if len(tones) > 5:
        ded(3, "LOW", "palette", f"{len(tones)} tones; keep to <= 5")
    bends = [len(e["points"]) - 2 for e in geo["edges"] if e["kind"] not in ("bezier",)]
    for b in bends:
        if b > 4:
            ded(2, "LOW", "routing", f"connector with {b} bends")
    ratio = geo["height_in"] / geo["width_in"]
    if not 0.12 <= ratio <= 1.2:
        ded(3, "LOW", "proportion", f"aspect ratio {ratio:.2f} outside 0.12-1.2")
    if raster:
        if raster["corner_min"] < 250:
            ded(10, "HIGH", "background", "raster corners are not white")
        if raster["ink"] > 0.45:
            ded(5, "MEDIUM", "crowding", f"ink coverage {raster['ink']:.0%} (crowded)")
        elif raster["ink"] < 0.02:
            ded(3, "LOW", "sparse", f"ink coverage {raster['ink']:.1%} (sparse)")
        dpi = raster["px_w"] / geo["width_in"]
        if dpi < 299:
            ded(10, "HIGH", "resolution", f"raster is {dpi:.0f} DPI < 300")
    score -= 10 * n_geometry
    return max(0.0, round(score, 1)), issues


def critique_geometry(geo: dict, image: str | Path | None = None) -> GateResult:
    geom = check_geometry(geo)
    raster = raster_stats(image) if image and Path(image).exists() else None
    score, aest = aesthetic_score(geo, raster, len(geom))
    gate = GateResult("diagram_critic", geom + aest, {"aesthetic": score,
                                                      "geometry_violations": len(geom)})
    if score < AESTHETIC_MIN and not geom:
        gate.issues.insert(0, Issue("HIGH", "aesthetic-gate", f"score {score} < {AESTHETIC_MIN}"))
    return gate


def critique_files(geometry_json: str | Path) -> GateResult:
    p = Path(geometry_json)
    geo = json.loads(p.read_text(encoding="utf-8"))
    stem = p.name.removesuffix(".geometry.json")
    image = next((p.with_name(f"{stem}.{e}") for e in ("jpg", "png")
                  if p.with_name(f"{stem}.{e}").exists()), None)
    return critique_geometry(geo, image)


# ------------------------------------------------------------------------------ refine

@dataclass
class RefineResult:
    spec: dict
    gate: GateResult
    iterations: int
    history: list[dict]
    render: object


def _mutate(spec: dict, gate: GateResult, it: int) -> dict:
    import modern_architecture_renderer as mar

    s = copy.deepcopy(spec)
    st = s.setdefault("style", {})
    rules = {i.rule for i in gate.issues if i.severity == "HIGH"}
    if rules & {"edge-crossing", "edge-through-box"}:
        s = mar.order_nodes(s)
        st = s.setdefault("style", {})
        if it >= 1:
            s["routing"] = "orthogonal"
    if rules & {"clipped-label", "label-collision", "box-overlap"}:
        st["max_lines"] = st.get("max_lines", 3) + 1
        st["font_size"] = max(6.5, st.get("font_size", 8.0) - 0.5)
        st["node_gap"] = st.get("node_gap", 9.0) + 3
    if "legibility" in rules:
        st["font_size"] = 7.0
        st["min_font_size"] = 6.5
    if "crowding" in {i.rule for i in gate.issues}:
        st["gap"] = st.get("gap", 22.0) + 6
        st["node_gap"] = st.get("node_gap", 9.0) + 3
    return s


def refine(spec: dict, out_dir: str | Path | None = None, dpi: int = 300,
           max_iter: int = MAX_ITER, log: bool = True) -> RefineResult:
    import modern_architecture_renderer as mar

    history, current = [], copy.deepcopy(spec)
    first_spec = copy.deepcopy(spec)
    res = gate = None
    for it in range(max_iter):
        res = mar.render(current, out_dir, dpi=dpi)
        gate = critique_geometry(res.geometry, res.paths.get("jpg"))
        history.append({"iteration": it + 1, "passed": gate.passed, **gate.metrics,
                        "issues": [i.message for i in gate.blocking]})
        if gate.passed:
            break
        current = _mutate(current, gate, it)
    if log and gate and gate.passed and len(history) > 1:
        log_pair(json.dumps(first_spec, sort_keys=True, ensure_ascii=False),
                 json.dumps(current, sort_keys=True, ensure_ascii=False), "diagram_aesthetics",
                 "diagram_critic", {"iterations": len(history),
                                    "fixed": history[0]["issues"][:10]})
    return RefineResult(current, gate, len(history), history, res)


# ------------------------------------------------------------------------------ tables

TABLE_DOC = r"""\documentclass[10pt]{article}
\usepackage[paperwidth=%(pw).3fin,paperheight=11in,margin=0.5in]{geometry}
\usepackage{newtxtext,newtxmath}
\usepackage{booktabs,threeparttable,colortbl,tabularx,multirow,graphicx,xcolor,siunitx,array}
\setlength{\textwidth}{%(w).3fin}\setlength{\columnwidth}{%(w).3fin}\setlength{\linewidth}{%(w).3fin}
\pagestyle{empty}
\begin{document}
\renewcommand{\textwidth}{\columnwidth}
%(body)s
\end{document}
"""


def critique_table_tex(table_tex: str, width_in: float, keep: str | Path | None = None
                       ) -> GateResult:
    """Compile ``table_tex`` at ``width_in``; fail on Overfull boxes or ink wider than allowed."""
    gate = GateResult("table_critic", metrics={"width_in": width_in})
    if not shutil.which("pdflatex"):
        gate.issues.append(Issue("MEDIUM", "no-pdflatex", "pdflatex not found; render skipped"))
        return gate
    body = re.sub(r"\\begin\{table\*?\}(\[[^\]]*\])?", r"\\begin{center}", table_tex)
    body = re.sub(r"\\end\{table\*?\}", r"\\end{center}", body)
    body = body.replace(r"\FloatBarrier", "")
    with tempfile.TemporaryDirectory() as td:
        tex = Path(td) / "t.tex"
        tex.write_text(TABLE_DOC % {"pw": width_in + 1.0, "w": width_in, "body": body},
                       encoding="utf-8")
        proc = subprocess.run(["pdflatex", "-interaction=nonstopmode", "-halt-on-error",
                               "t.tex"], cwd=td, capture_output=True, text=True,
                              encoding="utf-8", errors="replace", timeout=180)
        log = (Path(td) / "t.log").read_text(encoding="utf-8", errors="replace") \
            if (Path(td) / "t.log").exists() else proc.stdout
        if proc.returncode != 0:
            err = re.findall(r"^! .*", log, re.M)[:3]
            gate.issues.append(Issue("HIGH", "compile-error", "; ".join(err) or "pdflatex failed"))
            return gate
        for m in re.finditer(r"Overfull \\hbox \(([\d.]+)pt too wide\)", log):
            gate.issues.append(Issue("HIGH", "overfull-hbox", f"table overflows by {m.group(1)} pt"))
        pdf = Path(td) / "t.pdf"
        ink = _pdf_ink_width(pdf)
        if ink is not None:
            gate.metrics["ink_width_in"] = round(ink, 3)
            if ink > width_in + 0.02:
                gate.issues.append(Issue("HIGH", "table-width", f"rendered table is {ink:.2f} in "
                                         f"wide; limit {width_in:.2f} in"))
        if keep:
            shutil.copy(pdf, keep)
    return gate


def _pdf_ink_width(pdf: Path) -> float | None:
    try:
        import pymupdf as fitz
    except ImportError:
        return None
    doc = fitz.open(str(pdf))
    page = doc[0]
    xs = []
    for b in page.get_text("dict")["blocks"]:
        xs += [b["bbox"][0], b["bbox"][2]]
    for d in page.get_drawings():
        xs += [d["rect"].x0, d["rect"].x1]
    doc.close()
    return (max(xs) - min(xs)) / 72 if xs else None


# ------------------------------------------------------------------------------ charts

def critique_chart(fig, journal: str = "nature") -> GateResult:
    from scholar_viz import viz_critic as vc

    rep = vc.layout_check(fig)
    sc = vc.score_figure(fig, journal)
    gate = GateResult("chart_critic", metrics={"aesthetic": sc.score})
    for a, b in rep.overlaps:
        gate.issues.append(Issue("HIGH", "label-collision", f"{a} overlaps {b}"))
    for c in rep.clipped:
        gate.issues.append(Issue("HIGH", "clipped-label", str(c)))
    for i in sc.issues:
        gate.issues.append(Issue("MEDIUM", i.code, i.message))
    if sc.score < AESTHETIC_MIN:
        gate.issues.append(Issue("HIGH", "aesthetic-gate", f"score {sc.score} < {AESTHETIC_MIN}"))
    return gate
