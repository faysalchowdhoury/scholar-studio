"""Modern vector architecture renderer (Matplotlib layered, exported to SVG/PDF/JPG).

A diagram is a JSON/dict spec::

    {
      "name": "pipeline",
      "width": "double",                  # single (3.5 in) | double (7.16 in) | margin (6.5 in) | inches
      "routing": "orthogonal",            # orthogonal | bezier
      "zones": [
        {"id": "enc", "label": "Encoder", "tone": "teal",
         "nodes": [{"id": "emb", "label": "Token embedding", "badge": "B×T×256"},
                   {"id": "add", "kind": "op", "op": "+"}]}
      ],
      "edges": [{"src": "emb", "dst": "add", "label": "", "style": "solid"}],
      "panel_b": {"type": "bar", "categories": [...], "values": [...], "ylabel": "Latency (ms)",
                  "line": {"values": [...], "ylabel": "Accuracy (%)"}}
    }

Geometry (boxes, text extents, edge polylines, in points) is written next to the figure as
``<name>.geometry.json`` so ``diagram_critic.py`` can verify zero overlaps, zero clipped labels
and zero crossings exactly instead of guessing from pixels.
"""

from __future__ import annotations

import copy
import json
from dataclasses import dataclass, field
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.font_manager import FontProperties  # noqa: E402
from matplotlib.patches import Circle, FancyArrowPatch, FancyBboxPatch  # noqa: E402
from matplotlib.path import Path as MPath  # noqa: E402
from matplotlib.textpath import TextPath  # noqa: E402

from studio_common import FIGURES, WIDTHS_IN, serif_font, write_json  # noqa: E402

PT_PER_IN = 72.0
WHITE = "#FFFFFF"
INK = "#1F2933"
WIRE = "#475569"
HAIRLINE = 0.75
CARD_RX = 8.0
MIN_PT = 6.0  # no text in a figure may be smaller than this


def _small(fs: float) -> float:
    """Secondary text size (badges, ticks, edge labels), floored at MIN_PT."""
    return max(MIN_PT, fs - 1.5)

#: Muted colorblind-safe tints: (fill, edge). Hue order keeps neighbours distinguishable
#: under deuteranopia/protanopia because lightness differs as well as hue.
TONES: dict[str, tuple[str, str]] = {
    "slate": ("#EEF1F5", "#64748B"),
    "teal": ("#E3F2F1", "#2F7F79"),
    "amber": ("#FBF0DC", "#A86B12"),
    "coral": ("#FBE5DF", "#B4533E"),
    "lavender": ("#EEEAF6", "#6B5CA5"),
}
ZONE_FILL, ZONE_EDGE = "#FAFBFC", "#CBD2DB"
OPS = {"+": r"$\oplus$", "add": r"$\oplus$", "x": r"$\otimes$", "*": r"$\otimes$",
       "mul": r"$\otimes$", "concat": r"$\Vert$", "||": r"$\Vert$", "sigma": r"$\sigma$",
       "σ": r"$\sigma$", "softmax": r"$\mathrm{sm}$", "sum": r"$\Sigma$", "dot": r"$\odot$"}

DEFAULT_STYLE = {"font_size": 8.0, "min_font_size": 6.5, "gap": 22.0, "node_gap": 9.0,
                 "pad_x": 7.0, "pad_y": 5.0, "zone_pad": 7.0, "margin": 4.0,
                 "min_card_w": 46.0, "op_d": 16.0, "max_lines": 3}


@dataclass
class Box:
    id: str
    kind: str
    x0: float
    y0: float
    x1: float
    y1: float
    zone: str = ""
    lines: list[str] = field(default_factory=list)
    badge: str = ""

    @property
    def cx(self) -> float:
        return (self.x0 + self.x1) / 2

    @property
    def cy(self) -> float:
        return (self.y0 + self.y1) / 2

    @property
    def w(self) -> float:
        return self.x1 - self.x0

    @property
    def h(self) -> float:
        return self.y1 - self.y0


@dataclass
class RenderResult:
    name: str
    paths: dict[str, Path]
    geometry: dict
    fig: object = None


# --------------------------------------------------------------------------- measuring

_FONT_CACHE: dict[str, FontProperties] = {}


def _prop(size: float, weight: str = "normal") -> FontProperties:
    key = f"{size}-{weight}"
    if key not in _FONT_CACHE:
        _FONT_CACHE[key] = FontProperties(family=serif_font(), size=size, weight=weight)
    return _FONT_CACHE[key]


def text_width(s: str, size: float, weight: str = "normal") -> float:
    if not s:
        return 0.0
    ext = TextPath((0, 0), s, size=size, prop=_prop(size, weight)).get_extents()
    return float(ext.width)


def wrap(label: str, size: float, max_w: float, max_lines: int = 3) -> list[str]:
    """Greedy word wrap of ``label`` to ``max_w`` points (explicit newlines are kept)."""
    out: list[str] = []
    for para in label.split("\n"):
        words, line = para.split(), ""
        for w in words:
            cand = f"{line} {w}".strip()
            if line and text_width(cand, size) > max_w:
                out.append(line)
                line = w
            else:
                line = cand
        out.append(line)
    if len(out) > max_lines:
        out = out[:max_lines - 1] + [" ".join(out[max_lines - 1:])]
    return out


def resolve_width(width) -> float:
    if isinstance(width, (int, float)):
        return float(width)
    return WIDTHS_IN.get(str(width), WIDTHS_IN["double"])


# ----------------------------------------------------------------------------- layout

def _node_size(node: dict, st: dict, max_text_w: float) -> tuple[float, float, list[str]]:
    fs = st["font_size"]
    if node.get("kind") == "op":
        return st["op_d"], st["op_d"], [node.get("op", "+")]
    lines = wrap(node.get("label", node["id"]), fs, max_text_w, st["max_lines"])
    tw = max(text_width(ln, fs) for ln in lines)
    badge = node.get("badge", "")
    bw = text_width(badge, _small(fs)) + 8 if badge else 0
    w = max(st["min_card_w"], tw + 2 * st["pad_x"], bw + 2 * st["pad_x"])
    h = len(lines) * fs * 1.22 + 2 * st["pad_y"] + (_small(fs) + 4.5 if badge else 0)
    return w, h, lines


def layout(spec: dict, avail_w: float) -> tuple[list[Box], list[Box], float, dict]:
    """Return (zone_boxes, node_boxes, height_pt, style) for the given available width."""
    st = {**DEFAULT_STYLE, **spec.get("style", {})}
    zones = spec["zones"]
    n = len(zones)
    for _attempt in range(40):
        fs = st["font_size"]
        max_text = (avail_w - (n - 1) * st["gap"]) / max(n, 1) - 2 * (st["zone_pad"] + st["pad_x"])
        sizes = [[_node_size(nd, st, max(30.0, max_text)) for nd in z["nodes"]] for z in zones]
        card_w = [max((s[0] for s in zs if True), default=st["min_card_w"]) for zs in sizes]
        zone_w = [cw + 2 * st["zone_pad"] for cw in card_w]
        total = sum(zone_w) + (n - 1) * st["gap"]
        if total <= avail_w + 0.01:
            break
        if fs > st["min_font_size"]:
            st["font_size"] = round(fs - 0.25, 2)
        elif st["gap"] > 12:
            st["gap"] -= 2
        elif st["pad_x"] > 4:
            st["pad_x"] -= 1
        else:
            break
    extra = max(0.0, avail_w - total)
    gap = st["gap"] + (min(extra / max(n - 1, 1), 40.0) if n > 1 else 0.0)
    total = sum(zone_w) + (n - 1) * gap
    x = st["margin"] + max(0.0, (avail_w - total) / 2)
    header = st["font_size"] + 6
    heights = [sum(s[1] for s in zs) + (len(zs) - 1) * st["node_gap"] + 2 * st["zone_pad"] + header
               for zs in sizes]
    H = max(heights) + 2 * st["margin"]
    zone_boxes, node_boxes = [], []
    for z, zs, zw, cw, zh in zip(zones, sizes, zone_w, card_w, heights):
        zy0 = (H - zh) / 2
        zone_boxes.append(Box(z["id"], "zone", x, zy0, x + zw, zy0 + zh, lines=[z.get("label", "")],
                              badge=z.get("tone", "slate")))
        y = zy0 + zh - st["zone_pad"] - header
        for nd, (w, h, lines) in zip(z["nodes"], zs):
            kind = nd.get("kind", "card")
            nx0 = x + st["zone_pad"] + (cw - w) / 2 if kind == "op" else x + st["zone_pad"]
            nw = w if kind == "op" else cw
            node_boxes.append(Box(nd["id"], kind, nx0, y - h, nx0 + nw, y, z["id"], lines,
                                  nd.get("badge", "")))
            y -= h + st["node_gap"]
        x += zw + gap
    st["gap_used"] = gap
    return zone_boxes, node_boxes, H, st


def _route(spec: dict, zones: list[Box], nodes: list[Box], H: float, st: dict
           ) -> tuple[list[dict], float]:
    """Return edge polylines (points) and the extra bottom channel height needed.

    Adjacent-zone edges use orthogonal elbows in the gap between zones; edges from the same
    source share one vertical lane (a bus). Edges that skip zones drop into a channel below the
    intermediate zones so they never pass through a card. Backward edges also use that channel.
    """
    by_id = {b.id: b for b in nodes}
    zone_idx = {z.id: i for i, z in enumerate(zones)}
    routing = spec.get("routing", "orthogonal")
    lanes: dict[int, list[str]] = {}

    def lane(gap: int, key: str) -> tuple[int, str]:
        keys = lanes.setdefault(gap, [])
        if key not in keys:
            keys.append(key)
        return gap, key

    def lane_x(ref: tuple[int, str]) -> float:
        gap, key = ref
        keys = lanes[gap]
        gx0, gx1 = zones[gap].x1, zones[gap + 1].x0
        return gx0 + (gx1 - gx0) * (keys.index(key) + 1) / (len(keys) + 1)

    fan_in: dict[str, int] = {}
    for e in spec.get("edges", []):
        if zone_idx[by_id[e["dst"]].zone] > zone_idx[by_id[e["src"]].zone]:
            fan_in[e["dst"]] = fan_in.get(e["dst"], 0) + 1

    def last_key(e: dict) -> str:  # converging edges share the destination bus
        return "d:" + e["dst"] if fan_in.get(e["dst"], 0) > 1 else "s:" + e["src"]

    plans, channel = [], 0
    for k, e in enumerate(spec.get("edges", [])):
        a, b = by_id[e["src"]], by_id[e["dst"]]
        ia, ib = zone_idx[a.zone], zone_idx[b.zone]
        base = {"id": f"e{k}", "src": e["src"], "dst": e["dst"], "label": e.get("label", ""),
                "style": e.get("style", "solid")}
        if ia == ib:
            top, bot = (a, b) if a.cy > b.cy else (b, a)
            pts = [(top.cx, top.y0), (bot.cx, bot.y1)]
            plans.append({**base, "kind": "vertical", "pts": pts if a is top else pts[::-1]})
        elif ib == ia + 1:
            p, q = (a.x1, a.cy), (b.x0, b.cy)
            if abs(p[1] - q[1]) < 0.5:
                plans.append({**base, "kind": "straight", "pts": [p, q]})
            elif routing == "bezier":
                d = max(8.0, (q[0] - p[0]) * 0.45)
                plans.append({**base, "kind": "bezier",
                              "pts": [p, (p[0] + d, p[1]), (q[0] - d, q[1]), q]})
            else:
                plans.append({**base, "kind": "orthogonal", "p": p, "q": q,
                              "l1": lane(ia, last_key(e))})
        elif ib > ia + 1:
            channel += 1
            floor = min(z.y0 for z in zones[ia + 1:ib])
            plans.append({**base, "kind": "skip", "p": (a.x1, a.cy), "q": (b.x0, b.cy),
                          "l1": lane(ia, "s:" + e["src"]), "l2": lane(ib - 1, last_key(e)),
                          "y": floor - 6.0 * channel})
        else:
            channel += 1
            floor = min(z.y0 for z in zones[ib:ia + 1])
            plans.append({**base, "kind": "feedback", "p": (a.cx, a.y0), "q": (b.cx, b.y0),
                          "y": floor - 6.0 * channel})
    edges, min_y = [], 0.0
    for pl in plans:
        kind = pl.pop("kind")
        if kind in ("vertical", "straight", "bezier"):
            pts = pl.pop("pts")
        elif kind == "orthogonal":
            p, q, xm = pl.pop("p"), pl.pop("q"), lane_x(pl.pop("l1"))
            pts = [p, (xm, p[1]), (xm, q[1]), q]
        elif kind == "skip":
            p, q, y = pl.pop("p"), pl.pop("q"), pl.pop("y")
            x1, x2 = lane_x(pl.pop("l1")), lane_x(pl.pop("l2"))
            pts = [p, (x1, p[1]), (x1, y), (x2, y), (x2, q[1]), q]
            min_y = min(min_y, y)
        else:
            p, q, y = pl.pop("p"), pl.pop("q"), pl.pop("y")
            pts = [p, (p[0], y), (q[0], y), q]
            min_y = min(min_y, y)
        edges.append({**pl, "kind": kind, "points": pts})
    return edges, (-min_y + 4.0) if min_y < 0 else 0.0


def order_nodes(spec: dict) -> dict:
    """Barycentre heuristic: reorder nodes inside each zone to reduce edge crossings."""
    spec = copy.deepcopy(spec)
    pos: dict[str, float] = {}
    for z in spec["zones"]:
        for i, nd in enumerate(z["nodes"]):
            pos[nd["id"]] = i
    preds: dict[str, list[str]] = {}
    for e in spec.get("edges", []):
        preds.setdefault(e["dst"], []).append(e["src"])
    for z in spec["zones"][1:]:
        def bary(nd):
            ps = [pos[p] for p in preds.get(nd["id"], []) if p in pos]
            return sum(ps) / len(ps) if ps else pos[nd["id"]]
        z["nodes"].sort(key=bary)
        for i, nd in enumerate(z["nodes"]):
            pos[nd["id"]] = i
    return spec


# ---------------------------------------------------------------------------- drawing

def _draw_diagram(ax, spec: dict, avail_w: float, x_off: float = 0.0, y_off: float = 0.0
                  ) -> dict:
    zones, nodes, H, st = layout(spec, avail_w - 2 * DEFAULT_STYLE["margin"])
    edges, lane_h = _route(spec, zones, nodes, H, st)
    shift = lane_h
    fs = st["font_size"]

    def T(x, y):
        return x + x_off, y + y_off + shift

    for z in zones:
        ax.add_patch(FancyBboxPatch(T(z.x0, z.y0), z.w, z.h,
                                    boxstyle=f"round,pad=0,rounding_size={CARD_RX}",
                                    fc=ZONE_FILL, ec=ZONE_EDGE, lw=HAIRLINE, zorder=1))
        tone_edge = TONES.get(z.badge, TONES["slate"])[1]
        ax.text(*T(z.x0 + st["zone_pad"], z.y1 - st["zone_pad"] + 1), z.lines[0],
                fontsize=max(MIN_PT, fs - 0.5), color=tone_edge, ha="left", va="top", weight="bold",
                zorder=5, gid=f"zonelabel:{z.id}")
    tone_of = {z["id"]: z.get("tone", "slate") for z in spec["zones"]}
    for e in edges:
        pts = [T(*p) for p in e["points"]]
        if e["kind"] == "bezier":
            path = MPath(pts, [MPath.MOVETO, MPath.CURVE4, MPath.CURVE4, MPath.CURVE4])
        else:
            path = MPath(pts, [MPath.MOVETO] + [MPath.LINETO] * (len(pts) - 1))
        ax.add_patch(FancyArrowPatch(path=path, arrowstyle="-|>", mutation_scale=6,
                                     lw=0.8, color=WIRE, zorder=2, shrinkA=0, shrinkB=0.5,
                                     linestyle="--" if e["style"] == "dashed" else "-",
                                     joinstyle="round", capstyle="round"))
        if e["label"]:
            mx = (pts[0][0] + pts[-1][0]) / 2
            my = (pts[0][1] + pts[-1][1]) / 2 if e["kind"] not in ("feedback", "skip") else pts[2][1] - 1
            ax.text(mx, my + 2, e["label"], fontsize=_small(fs), color=WIRE, ha="center",
                    va="bottom", zorder=6, gid=f"edgelabel:{e['id']}",
                    bbox=dict(fc=WHITE, ec="none", pad=0.6))
    for b in nodes:
        fill, edge = TONES.get(tone_of[b.zone], TONES["slate"])
        if b.kind == "op":
            ax.add_patch(Circle(T(b.cx, b.cy), b.w / 2, fc=WHITE, ec=edge, lw=HAIRLINE, zorder=3))
            sym = OPS.get(b.lines[0], b.lines[0])
            ax.text(*T(b.cx, b.cy - 0.3), sym, fontsize=fs + 1, color=edge, ha="center",
                    va="center", zorder=4, gid=f"text:{b.id}")
            continue
        rx = min(CARD_RX, b.h / 2) if b.kind == "io" else CARD_RX
        ax.add_patch(FancyBboxPatch(T(b.x0, b.y0), b.w, b.h,
                                    boxstyle=f"round,pad=0,rounding_size={min(rx, b.h / 2)}",
                                    fc=WHITE if b.kind == "io" else fill, ec=edge, lw=HAIRLINE,
                                    zorder=3))
        badge_h = _small(fs) + 4.5 if b.badge else 0
        ty = b.y0 + badge_h + (b.h - badge_h) / 2
        ax.text(*T(b.cx, ty), "\n".join(b.lines), fontsize=fs, color=INK, ha="center",
                va="center", linespacing=1.15, zorder=4, gid=f"text:{b.id}")
        if b.badge:
            bw = text_width(b.badge, _small(fs)) + 8
            bx, by = b.cx - bw / 2, b.y0 + st["pad_y"] - 1.5
            ax.add_patch(FancyBboxPatch(T(bx, by), bw, _small(fs) + 2,
                                        boxstyle="round,pad=0,rounding_size=3", fc=WHITE,
                                        ec=edge, lw=0.5, zorder=4))
            ax.text(*T(b.cx, by + (_small(fs) + 2) / 2), b.badge, fontsize=_small(fs), color=edge,
                    ha="center", va="center", zorder=5, gid=f"badge:{b.id}")
    return {"zones": zones, "nodes": nodes, "edges": edges, "height": H + shift, "style": st,
            "offset": (x_off, y_off + shift)}


def _draw_micro_chart(fig, rect, pb: dict, fs: float) -> None:
    ax = fig.add_axes(rect)
    cats = pb.get("categories", [])
    vals = pb.get("values", [])
    fill, edge = TONES[pb.get("tone", "teal")]
    xs = range(len(cats))
    ax.bar(xs, vals, width=0.6, color=fill, edgecolor=edge, linewidth=HAIRLINE, zorder=2)
    ax.set_xticks(list(xs), cats, fontsize=_small(fs))
    ax.set_ylabel(pb.get("ylabel", ""), fontsize=max(MIN_PT, fs - 0.5), color=edge)
    ax.tick_params(axis="y", labelsize=_small(fs), colors=edge, width=HAIRLINE, length=2)
    ax.tick_params(axis="x", width=HAIRLINE, length=2)
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    for s in ("left", "bottom"):
        ax.spines[s].set_linewidth(HAIRLINE)
        ax.spines[s].set_color("#94A3B8")
    ax.grid(axis="y", color="#E5E9EF", linewidth=0.5, zorder=0)
    if pb.get("title"):
        ax.set_title(pb["title"], fontsize=fs, color=INK, pad=3)
    line = pb.get("line")
    if line:
        ax2 = ax.twinx()
        lfill, ledge = TONES[line.get("tone", "coral")]
        ax2.plot(list(xs), line["values"], color=ledge, lw=1.0, marker="o", ms=2.5, zorder=3)
        ax2.set_ylabel(line.get("ylabel", ""), fontsize=max(MIN_PT, fs - 0.5), color=ledge)
        ax2.tick_params(axis="y", labelsize=_small(fs), colors=ledge, width=HAIRLINE, length=2)
        for s in ("top", "left", "bottom"):
            ax2.spines[s].set_visible(False)
        ax2.spines["right"].set_linewidth(HAIRLINE)
        ax2.spines["right"].set_color("#94A3B8")


def render(spec: dict, out_dir: str | Path | None = None, dpi: int = 300,
           formats: tuple[str, ...] = ("svg", "pdf", "jpg"), keep_open: bool = False
           ) -> RenderResult:
    """Lay out, draw and export ``spec``; returns paths and the geometry sidecar."""
    if not 300 <= dpi <= 400:
        raise ValueError("dpi must be within 300-400 for publication export")
    name = spec.get("name", "diagram")
    out = Path(out_dir) if out_dir else FIGURES
    out.mkdir(parents=True, exist_ok=True)
    font = serif_font()
    plt.rcParams.update({"font.family": "serif", "font.serif": [font], "mathtext.fontset": "stix",
                         "svg.fonttype": "none", "pdf.fonttype": 42, "axes.linewidth": HAIRLINE})
    W = resolve_width(spec.get("width", "double")) * PT_PER_IN
    pb = spec.get("panel_b")
    diag_w = W * (spec.get("panel_split", 0.68) if pb else 1.0)
    label_h = 10.0 if pb else 0.0
    zones, nodes, H, st = layout(spec, diag_w - 2 * DEFAULT_STYLE["margin"])
    _, lane_h = _route(spec, zones, nodes, H, st)
    H_tot = max(H + lane_h, 1.45 * PT_PER_IN if pb else 0) + label_h
    fig = plt.figure(figsize=(W / PT_PER_IN, H_tot / PT_PER_IN), facecolor=WHITE)
    ax = fig.add_axes((0, 0, 1, 1))
    ax.set_xlim(0, W)
    ax.set_ylim(0, H_tot)
    ax.set_aspect("equal")
    ax.axis("off")
    y_off = (H_tot - label_h - (H + lane_h)) / 2
    drawn = _draw_diagram(ax, spec, diag_w, 0.0, y_off)
    fs = drawn["style"]["font_size"]
    if pb:
        ax.text(2, H_tot - 2, "(a)", fontsize=fs + 0.5, weight="bold", va="top", color=INK)
        ax.text(diag_w + 2, H_tot - 2, "(b)", fontsize=fs + 0.5, weight="bold", va="top",
                color=INK)
        left = (diag_w + 30) / W
        _draw_micro_chart(fig, (left, 0.2, 1 - left - (34 if pb.get("line") else 8) / W,
                                1 - 0.2 - (label_h + 8) / H_tot), pb, fs)
    geometry = _geometry(fig, drawn, W, H_tot, dpi, font, spec)
    paths = {}
    for fmt in formats:
        p = out / f"{name}.{fmt}"
        kw = {"pil_kwargs": {"quality": 95}} if fmt == "jpg" else {}
        fig.savefig(p, dpi=dpi, facecolor=WHITE, **kw)
        paths[fmt] = p
    geo_path = write_json(out / f"{name}.geometry.json", geometry)
    paths["geometry"] = geo_path
    write_json(out / f"{name}.spec.json", spec)
    if not keep_open:
        plt.close(fig)
        fig = None
    return RenderResult(name, paths, geometry, fig)


def _geometry(fig, drawn: dict, W: float, H: float, dpi: int, font: str, spec: dict) -> dict:
    fig.set_dpi(dpi)
    renderer = fig.canvas.get_renderer()
    scale = PT_PER_IN / dpi
    ox, oy = drawn["offset"]
    texts = []
    for t in fig.axes[0].texts:
        gid = t.get_gid() or ""
        if not gid:
            continue
        bb = t.get_window_extent(renderer)
        texts.append({"id": gid, "bbox": [bb.x0 * scale, bb.y0 * scale, bb.x1 * scale,
                                          bb.y1 * scale], "size": t.get_fontsize()})

    def sh(b: Box) -> dict:
        return {"id": b.id, "kind": b.kind, "zone": b.zone,
                "bbox": [b.x0 + ox, b.y0 + oy, b.x1 + ox, b.y1 + oy]}

    edges = []
    for e in drawn["edges"]:
        pts = [(x + ox, y + oy) for x, y in e["points"]]
        if e["kind"] == "bezier":
            pts = _sample_bezier(pts)
        edges.append({"id": e["id"], "src": e["src"], "dst": e["dst"], "kind": e["kind"],
                      "points": [[round(x, 3), round(y, 3)] for x, y in pts]})
    st = drawn["style"]
    return {"name": spec.get("name", "diagram"), "width_in": W / PT_PER_IN,
            "height_in": H / PT_PER_IN, "target_width_in": resolve_width(spec.get("width",
                                                                                   "double")),
            "dpi": dpi, "font": font, "font_size": st["font_size"],
            "min_font_size": min([t["size"] for t in texts] or [st["font_size"]]),
            "linewidth": HAIRLINE, "card_rx": CARD_RX, "background": WHITE,
            "tones": sorted({z.get("tone", "slate") for z in spec["zones"]}),
            "routing": spec.get("routing", "orthogonal"),
            "zones": [sh(z) for z in drawn["zones"]], "nodes": [sh(b) for b in drawn["nodes"]],
            "edges": edges, "texts": texts, "style": {k: v for k, v in st.items()
                                                      if isinstance(v, (int, float))}}


def _sample_bezier(p: list[tuple[float, float]], n: int = 24) -> list[tuple[float, float]]:
    (x0, y0), (x1, y1), (x2, y2), (x3, y3) = p
    out = []
    for i in range(n + 1):
        t = i / n
        a, b, c, d = (1 - t) ** 3, 3 * t * (1 - t) ** 2, 3 * t * t * (1 - t), t ** 3
        out.append((a * x0 + b * x1 + c * x2 + d * x3, a * y0 + b * y1 + c * y2 + d * y3))
    return out


def load_spec(path: str | Path) -> dict:
    return json.loads(Path(path).read_text(encoding="utf-8"))


EXAMPLE_SPEC = {
    "name": "example_pipeline",
    "width": "double",
    "routing": "orthogonal",
    "zones": [
        {"id": "in", "label": "Input", "tone": "slate", "nodes": [
            {"id": "x", "label": "Sensor stream", "kind": "io", "badge": "B×T×64"},
            {"id": "meta", "label": "Context tokens", "kind": "io", "badge": "B×8×64"}]},
        {"id": "enc", "label": "Encoder", "tone": "teal", "nodes": [
            {"id": "emb", "label": "Patch embedding", "badge": "B×T×256"},
            {"id": "att", "label": "Multi-head attention", "badge": "h=8"},
            {"id": "add", "kind": "op", "op": "+"}]},
        {"id": "fuse", "label": "Fusion", "tone": "amber", "nodes": [
            {"id": "xatt", "label": "Cross-attention fusion", "badge": "B×T×256"}]},
        {"id": "head", "label": "Decision", "tone": "coral", "nodes": [
            {"id": "cls", "label": "Anomaly head", "badge": "B×2"},
            {"id": "y", "label": "Alert / score", "kind": "io"}]},
    ],
    "edges": [
        {"src": "x", "dst": "emb"}, {"src": "emb", "dst": "att"}, {"src": "att", "dst": "add"},
        {"src": "add", "dst": "xatt"}, {"src": "meta", "dst": "xatt"},
        {"src": "xatt", "dst": "cls"}, {"src": "cls", "dst": "y"},
    ],
    "panel_b": {"type": "bar", "categories": ["Base", "+Att", "+Fuse"],
                "values": [12.4, 9.8, 7.1], "ylabel": "Latency (ms)",
                "line": {"values": [88.1, 91.6, 94.2], "ylabel": "Accuracy (%)"}},
}
