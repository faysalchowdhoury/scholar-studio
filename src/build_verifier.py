"""Zero-warning PDF build verifier.

1. ``pdflatex`` -> ``bibtex`` (when the document has a bibliography) -> ``pdflatex`` x2.
2. Log gate: any ``Overfull \\hbox``, undefined reference (``??``), undefined citation,
   ``Float too large`` or LaTeX error fails the build; other warnings fail with ``strict``.
3. ``chktex``: serious checks (mismatched brackets/environments) fail; style hints are listed.
4. Visual gate: every PDF page is checked with PyMuPDF for text or images crossing the page
   margins and for images overlapping text blocks; pages are rasterised to PNG for review.
5. Publisher limits from the preset: title characters, abstract words, keyword count
   (3-10 unless the preset says otherwise) and total submission package size (< 40 MB).
"""

from __future__ import annotations

import re
import shutil
import subprocess
from pathlib import Path

from studio_common import GateResult, Issue, latex_to_words, read_braced, strip_comments

SERIOUS_CHKTEX = {9, 10, 15, 16, 17}   # bracket / environment mismatches
MIN_MARGIN_IN = 0.35                    # nothing may print closer than this to the paper edge


def _run(cmd: list[str], cwd: Path, timeout: int = 300) -> subprocess.CompletedProcess:
    return subprocess.run(cmd, cwd=cwd, capture_output=True, text=True, encoding="utf-8",
                          errors="replace", timeout=timeout)


def compile_tex(tex_path: Path) -> tuple[Path | None, str, list[str]]:
    """Full compile cycle. Returns (pdf, final log text, notes)."""
    cwd, stem = tex_path.parent, tex_path.stem
    notes = []
    base = ["pdflatex", "-interaction=nonstopmode", "-halt-on-error", "-file-line-error",
            tex_path.name]
    first = _run(base, cwd)
    if first.returncode != 0:
        log = (cwd / f"{stem}.log").read_text(encoding="utf-8", errors="replace") \
            if (cwd / f"{stem}.log").exists() else first.stdout
        return None, log, ["pdflatex failed on pass 1"]
    src = tex_path.read_text(encoding="utf-8", errors="replace")
    if re.search(r"\\bibliography\{|\\addbibresource", strip_comments(src)):
        if "\\addbibresource" in src and shutil.which("biber"):
            r = _run(["biber", stem], cwd)
        else:
            r = _run(["bibtex", stem], cwd)
        notes.append(f"{r.args[0]} exit {r.returncode}")
        blg = cwd / f"{stem}.blg"
        if blg.exists():
            for w in re.findall(r"^Warning--.*", blg.read_text(encoding="utf-8",
                                                                 errors="replace"), re.M):
                notes.append("bibtex " + w)
    for _ in range(2):
        r = _run(base, cwd)
        if r.returncode != 0:
            break
    log = (cwd / f"{stem}.log").read_text(encoding="utf-8", errors="replace")
    pdf = cwd / f"{stem}.pdf"
    return (pdf if pdf.exists() and r.returncode == 0 else None), log, notes


def parse_log(log: str, strict: bool = False) -> list[Issue]:
    issues = []
    joined = log
    for m in re.finditer(r"^(?:\S+:\d+: |! )(.+)$", joined, re.M):
        if "Warning" not in m.group(1):
            issues.append(Issue("HIGH", "latex-error", m.group(1)[:200]))
    for m in re.finditer(r"Overfull \\hbox \(([\d.]+)pt too wide\)(?:[^\n]*?lines? (\d+))?",
                         joined):
        issues.append(Issue("HIGH", "overfull-hbox", f"{m.group(1)} pt into the margin",
                            int(m.group(2) or 0)))
    for m in re.finditer(r"Overfull \\vbox \(([\d.]+)pt too high\)", joined):
        issues.append(Issue("HIGH", "overfull-vbox", f"{m.group(1)} pt too high"))
    for m in re.finditer(r"LaTeX Warning: Reference `([^']+)' on page \d+ undefined", joined):
        issues.append(Issue("HIGH", "undefined-ref", f"\\ref{{{m.group(1)}}} prints ??"))
    for m in re.finditer(r"(?:LaTeX|Package natbib) Warning: Citation `([^']+)'.*?undefined",
                         joined):
        issues.append(Issue("HIGH", "undefined-cite", f"\\cite{{{m.group(1)}}} is undefined"))
    if "There were undefined references" in joined and not any(
            i.rule in ("undefined-ref", "undefined-cite") for i in issues):
        issues.append(Issue("HIGH", "undefined-ref", "undefined references remain"))
    if re.search(r"Label\(s\) may have changed", joined):
        issues.append(Issue("HIGH", "rerun", "labels changed; cross-references not settled"))
    for m in re.finditer(r"LaTeX Warning: Float too large for page by ([\d.]+)pt", joined):
        issues.append(Issue("HIGH", "float-too-large", f"float exceeds the page by {m.group(1)} pt"))
    for m in re.finditer(r"Missing character: There is no (\S+) in font", joined):
        issues.append(Issue("HIGH", "missing-glyph", f"glyph {m.group(1)} missing"))
    if strict:
        for m in re.finditer(r"(?:LaTeX|Package \w+|Class \w+) Warning: ([^\n]+)", joined):
            msg = m.group(1)
            if not re.search(r"Reference|Citation|Float too large|undefined references", msg):
                issues.append(Issue("HIGH", "warning", msg[:160]))
        for m in re.finditer(r"Underfull \\hbox \(badness (\d+)\)[^\n]*?lines? (\d+)", joined):
            issues.append(Issue("LOW", "underfull-hbox", f"badness {m.group(1)}", int(m.group(2))))
    return _dedupe(issues)


def _dedupe(issues: list[Issue]) -> list[Issue]:
    seen, out = set(), []
    for i in issues:
        if (i.rule, i.message, i.line) not in seen:
            seen.add((i.rule, i.message, i.line))
            out.append(i)
    return out


def run_chktex(tex_path: Path) -> list[Issue]:
    if not shutil.which("chktex"):
        return [Issue("LOW", "chktex-missing", "chktex not installed; lint skipped")]
    r = _run(["chktex", "-q", "-f%l:%n:%m\n", tex_path.name], tex_path.parent, 120)
    issues = []
    for line in r.stdout.splitlines():
        m = re.match(r"(\d+):(\d+):(.*)", line)
        if not m:
            continue
        num = int(m.group(2))
        sev = "HIGH" if num in SERIOUS_CHKTEX else "LOW"
        issues.append(Issue(sev, f"chktex-{num}", m.group(3).strip()[:140], int(m.group(1))))
    return issues


# ------------------------------------------------------------------------------ visual

def visual_check(pdf: Path, png_dir: Path | None = None, dpi: int = 110) -> tuple[list[Issue],
                                                                                    dict]:
    try:
        import pymupdf
    except ImportError:
        return [Issue("LOW", "pymupdf-missing", "PyMuPDF not installed; visual check skipped")], {}
    issues, meta = [], {}
    doc = pymupdf.open(str(pdf))
    meta["pages"] = doc.page_count
    margin = MIN_MARGIN_IN * 72
    for pno, page in enumerate(doc, 1):
        W = page.rect.width
        blocks = [b for b in page.get_text("dict")["blocks"]]
        text_boxes = [pymupdf.Rect(b["bbox"]) for b in blocks if b.get("type") == 0]
        img_boxes = [pymupdf.Rect(i["bbox"]) for i in page.get_image_info()]
        for r in text_boxes + img_boxes:
            if r.x0 < margin - 0.5 or r.x1 > W - margin + 0.5:
                issues.append(Issue("HIGH", "margin-overflow", f"page {pno}: content at x="
                                    f"{(r.x1 if r.x1 > W - margin else r.x0) / 72:.2f} in "
                                    "crosses the margin"))
                break
        for ib in img_boxes:
            for tb in text_boxes:
                inter = ib & tb
                if not inter.is_empty and inter.get_area() > 0.15 * min(tb.get_area(), 1e9) \
                        and inter.get_area() > 20:
                    issues.append(Issue("HIGH", "image-text-overlap", f"page {pno}: an image "
                                        "covers a text block"))
                    break
        if png_dir:
            png_dir.mkdir(parents=True, exist_ok=True)
            page.get_pixmap(dpi=dpi).save(str(png_dir / f"page_{pno:03d}.png"))
    doc.close()
    return _dedupe(issues), meta


# ------------------------------------------------------------------------------ limits

def front_matter(tex: str) -> dict:
    t = strip_comments(tex)
    out = {"title": "", "abstract": "", "keywords": []}
    m = re.search(r"\\title(?:\[[^\]]*\])?\s*\{", t)
    if m:
        out["title"] = " ".join(read_braced(t, m.end() - 1)[0].split())
    m = re.search(r"\\begin\{abstract\}(.*?)\\end\{abstract\}", t, re.S)
    if m:
        out["abstract"] = m.group(1)
    m = re.search(r"\\begin\{(keyword|IEEEkeywords)\}(.*?)\\end\{\1\}", t, re.S) or \
        re.search(r"\\(?:keywords|kwd)\s*\{([^}]*)\}()", t) or \
        re.search(r"\\textbf\{Keywords?:?\}:?\s*([^\n]+)()", t)
    if m:
        raw = m.group(2) if m.re.groups == 2 and m.group(2) else m.group(1)
        out["keywords"] = [k.strip() for k in re.split(r"\\sep|;|,", raw) if k.strip()]
    return out


def check_limits(tex: str, preset=None, package_dir: Path | None = None) -> list[Issue]:
    from journal_presets import get_preset

    p = get_preset(preset) if isinstance(preset, str) else preset
    fm = front_matter(tex)
    issues = []
    title_plain = " ".join(latex_to_words(fm["title"]))
    t_max = p.title_max_chars if p else 200
    if fm["title"] and len(title_plain) > t_max:
        issues.append(Issue("HIGH", "title-length", f"title has {len(title_plain)} characters > "
                            f"{t_max}"))
    a_max = p.abstract_max_words if p else 250
    n_abs = len(latex_to_words(fm["abstract"]))
    if fm["abstract"] and n_abs > a_max:
        issues.append(Issue("HIGH", "abstract-length", f"abstract has {n_abs} words > {a_max}"))
    if not fm["abstract"]:
        issues.append(Issue("MEDIUM", "abstract-missing", "no abstract environment found"))
    lo, hi = p.keywords if p else (3, 10)
    lo, hi = (max(lo, 3), min(hi, 10)) if hi else (lo, hi)
    n_kw = len(fm["keywords"])
    if hi and not lo <= n_kw <= hi:
        issues.append(Issue("HIGH", "keyword-count", f"{n_kw} keywords; required {lo}-{hi}"))
    if package_dir and package_dir.exists():
        size = sum(f.stat().st_size for f in package_dir.rglob("*") if f.is_file())
        mb = size / 2**20
        limit = p.max_package_mb if p else 40
        if mb >= limit:
            issues.append(Issue("HIGH", "package-size", f"submission package {mb:.1f} MB >= "
                                f"{limit} MB"))
    return issues


# -------------------------------------------------------------------------------- main

def verify(tex_path: str | Path, preset: str | None = None, strict: bool = False,
           png_dir: str | Path | None = None, package_dir: str | Path | None = None
           ) -> GateResult:
    tp = Path(tex_path).resolve()
    gate = GateResult("build_verifier")
    if not shutil.which("pdflatex"):
        gate.issues.append(Issue("HIGH", "no-pdflatex", "pdflatex is not on PATH"))
        return gate
    pdf, log, notes = compile_tex(tp)
    gate.metrics["compiled"] = bool(pdf)
    gate.issues += parse_log(log, strict)
    for n in notes:
        if n.startswith("bibtex Warning"):
            gate.issues.append(Issue("HIGH" if strict else "MEDIUM", "bibtex", n[15:160]))
    gate.issues += run_chktex(tp)
    if pdf:
        vis, meta = visual_check(pdf, Path(png_dir) if png_dir else None)
        gate.issues += vis
        gate.metrics.update(meta)
        gate.metrics["pdf"] = str(pdf)
    tex = tp.read_text(encoding="utf-8", errors="replace")
    gate.issues += check_limits(tex, preset, Path(package_dir) if package_dir else None)
    gate.metrics["errors"] = len(gate.blocking)
    return gate
