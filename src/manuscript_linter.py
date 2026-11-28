"""Journal structure, caption and margin enforcer for .tex and .docx manuscripts.

Gates (HIGH findings block completion):

* In-text discussion audit - every figure/table must be (a) labelled, (b) introduced by a
  narrative sentence in the body (not only a bare parenthetical "(Fig. 2)") and (c) discussed
  analytically (>= 25 words across the sentences that mention it, with a comparison/causal cue).
* Concise caption gate - figure captions 15-35 words, table captions 8-20 words, max 2
  sentences each. Excess commentary is extracted and the Results paragraph that first cites the
  float is suggested as its new home.
* Overflow and float guard - .tex tables need ``tabularx`` or a ``\\resizebox`` width bound,
  floats need ``[htbp]`` placement and a ``\\FloatBarrier`` before the next section, no
  ``sidewaystable``/``landscape``; graphics must be bounded by the column/text width. In .docx,
  tables need ``autofit=False`` and total width <= 6.5 in, and images must be inline (no floating
  anchors) and no wider than the text block.

``fix_tex`` repairs placement, barriers, width bounds and caption length (moving excess text to a
``% scholar-studio`` comment next to the citing paragraph, never deleting it) and logs each repair
as a DPO pair.
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from pathlib import Path

from structural_dpo_collector import log_pair
from studio_common import (
    WIDTHS_IN,
    GateResult,
    Issue,
    expand_inputs,
    latex_to_words,
    line_of,
    read_braced,
    strip_comments,
)

CAPTION_LIMITS = {"figure": (15, 35), "table": (8, 20)}
MAX_CAPTION_SENTENCES = 2
MIN_DISCUSSION_WORDS = 25
FLOAT_RE = re.compile(r"\\begin\{(figure\*?|table\*?|sidewaystable\*?|sidewaysfigure\*?)\}"
                      r"(\[[^\]]*\])?")
REF_RE = re.compile(r"\\(?:ref|cref|Cref|autoref|subref|vref)\*?\{([^}]*)\}")
ANALYTIC = re.compile(r"\b(?:show|indicat|reveal|suggest|demonstrat|compar|higher|lower|larger|"
                      r"smaller|increas|decreas|reduc|improv|outperform|exceed|because|due to|"
                      r"whereas|while|trend|correlat|consistent|differ|relative|versus|than|"
                      r"drop|rise|gain|confirm|explain)\w*|\d", re.I)
SENT_SPLIT = re.compile(r"(?<=[.!?])\s+(?=[A-Z\\])")


@dataclass
class Float:
    kind: str          # figure | table
    env: str
    start: int
    end: int
    placement: str
    caption: str
    caption_span: tuple[int, int] | None
    labels: list[str]
    body: str
    line: int

    @property
    def name(self) -> str:
        return self.labels[0] if self.labels else f"{self.kind}@L{self.line}"


@dataclass
class LintResult:
    gate: GateResult
    floats: list = field(default_factory=list)
    fixed_text: str | None = None


# ------------------------------------------------------------------------------ parsing

def find_floats(tex: str) -> list[Float]:
    out = []
    for m in FLOAT_RE.finditer(tex):
        env = m.group(1)
        end_tag = f"\\end{{{env}}}"
        end = tex.find(end_tag, m.end())
        if end < 0:
            continue
        end += len(end_tag)
        body = tex[m.end():end]
        cap, span = "", None
        cm = re.search(r"\\caption(?:\[[^\]]*\])?\s*(?=\{)", body)
        if cm:
            brace = m.end() + cm.end()
            cap, close = read_braced(tex, brace)
            span = (brace + 1, close - 1)
        kind = "table" if "table" in env else "figure"
        out.append(Float(kind, env, m.start(), end, (m.group(2) or "").strip("[]"), cap, span,
                         re.findall(r"\\label\{([^}]*)\}", body), body, line_of(tex, m.start())))
    return out


def _blank_floats(tex: str, floats: list[Float]) -> str:
    chars = list(tex)
    for f in floats:
        for i in range(f.start, f.end):
            if chars[i] != "\n":
                chars[i] = " "
    return "".join(chars)


def _sentence_at(prose: str, off: int) -> tuple[str, int]:
    start = 0
    for m in SENT_SPLIT.finditer(prose, 0, off):
        start = m.end()
    para = prose.rfind("\n\n", 0, off)
    start = max(start, para + 2 if para >= 0 else 0)
    nxt = SENT_SPLIT.search(prose, off)
    end_para = prose.find("\n\n", off)
    end = min(x for x in (nxt.start() if nxt else len(prose),
                          end_para if end_para >= 0 else len(prose)))
    return prose[start:end], start


def _discussion(prose: str, start: int, sentence: str, follow: int = 2) -> list[str]:
    """The citing sentence plus up to ``follow`` following sentences of the same paragraph."""
    out = [sentence]
    pos = start + len(sentence)
    para_end = prose.find("\n\n", pos)
    para_end = para_end if para_end >= 0 else len(prose)
    rest = prose[pos:para_end].strip()
    if rest:
        parts = SENT_SPLIT.split(rest)
        out += [p for p in parts[:follow] if p.strip()]
    return out


def _parenthetical(sentence: str, rel: int) -> bool:
    depth = 0
    for ch in sentence[:rel]:
        depth += ch == "("
        depth -= ch == ")" and depth > 0
    return depth > 0


def caption_sentences(caption: str) -> list[str]:
    plain = re.sub(r"\\label\{[^}]*\}", "", caption).strip()
    plain = re.sub(r"\b(Fig|Figs|Eq|Eqs|Tab|e\.g|i\.e|vs|et al|approx)\.", r"\1<DOT>", plain)
    parts = [p.replace("<DOT>", ".").strip() for p in SENT_SPLIT.split(plain) if p.strip()]
    return parts


def split_caption(caption: str, kind: str) -> tuple[str, str]:
    """Return (kept, excess). Keeps leading sentences while within the word cap."""
    lo, hi = CAPTION_LIMITS[kind]
    sents = caption_sentences(caption)
    kept, n = [], 0
    for s in sents:
        w = len(latex_to_words(s))
        if kept and (n + w > hi or len(kept) >= MAX_CAPTION_SENTENCES):
            break
        kept.append(s)
        n += w
    excess = sents[len(kept):]
    return " ".join(kept), " ".join(excess)


# --------------------------------------------------------------------------------- .tex

def lint_tex_text(tex: str, width_class: str | None = None) -> LintResult:
    clean = strip_comments(tex)
    floats = find_floats(clean)
    doc_start = clean.find("\\begin{document}")
    preamble = clean[:doc_start] if doc_start >= 0 else ""
    prose = _blank_floats(clean, floats)
    gate = GateResult("manuscript_linter", metrics={"floats": len(floats)})
    twocol = bool(re.search(r"\\documentclass\[[^\]]*twocolumn|\\documentclass(\[[^\]]*\])?"
                            r"\{IEEEtran\}", preamble)) and "onecolumn" not in preamble
    refs: dict[str, list[int]] = {}
    for m in REF_RE.finditer(prose):
        for key in m.group(1).split(","):
            refs.setdefault(key.strip(), []).append(m.start())

    placeins_auto = bool(re.search(r"\\usepackage\[[^\]]*section[^\]]*\]\{placeins\}", preamble))
    for f in floats:
        t = f.name
        # ----------------------------------------------------- in-text discussion audit
        if not f.labels:
            gate.issues.append(Issue("HIGH", "unlabelled-float", f"{f.kind} has no \\label, so "
                                     "the text cannot cite it", f.line, t))
        else:
            offs = sorted(o for lab in f.labels for o in refs.get(lab, []))
            if not offs:
                gate.issues.append(Issue("HIGH", "orphan-float", f"{f.kind} is never referenced "
                                         "in the body text", f.line, t, "Introduce it with a "
                                         f"sentence such as '{f.kind.title()}~\\ref{{{f.labels[0]}}}"
                                         " shows ...' and discuss what it reveals."))
            else:
                sents, narrative = {}, False
                for o in offs:
                    s, s0 = _sentence_at(prose, o)
                    for part in _discussion(prose, s0, s):
                        sents[" ".join(part.split())] = part
                    if not _parenthetical(s, o - s0):
                        narrative = True
                words = sum(len(latex_to_words(s)) for s in sents.values())
                analytic = any(ANALYTIC.search(re.sub(REF_RE, "", s)) for s in sents.values())
                first_line = line_of(clean, offs[0])
                if not narrative:
                    gate.issues.append(Issue("HIGH", "bare-callout", f"{f.kind} is only cited "
                                             "in parentheses; no sentence introduces it",
                                             first_line, t, "Add a sentence whose subject is "
                                             f"the {f.kind} and say what it shows."))
                if words < MIN_DISCUSSION_WORDS or not analytic:
                    gate.issues.append(Issue("HIGH", "undiscussed-float", f"{f.kind} gets "
                                             f"{words} words of discussion"
                                             f"{'' if analytic else ' and no analytical claim'}",
                                             first_line, t, "Interpret the result: compare, "
                                             "quantify or explain the pattern it shows."))
                if offs[0] > f.start:
                    gate.issues.append(Issue("LOW", "late-callout", f"first citation (L"
                                             f"{first_line}) comes after the {f.kind}", f.line, t))
        # ------------------------------------------------------------- caption gate
        lo, hi = CAPTION_LIMITS[f.kind]
        if not f.caption.strip():
            gate.issues.append(Issue("HIGH", "missing-caption", f"{f.kind} has no caption",
                                     f.line, t))
        else:
            n_words = len(latex_to_words(re.sub(r"\\label\{[^}]*\}", "", f.caption)))
            n_sent = len(caption_sentences(f.caption))
            if n_words > hi or n_sent > MAX_CAPTION_SENTENCES:
                kept, excess = split_caption(f.caption, f.kind)
                where = (f"the Results paragraph at L{line_of(clean, refs[f.labels[0]][0])}"
                         if f.labels and refs.get(f.labels[0]) else "the paragraph that "
                         "introduces this float")
                gate.issues.append(Issue("HIGH", "caption-length", f"{n_words} words / {n_sent} "
                                         f"sentences (limit {lo}-{hi} words, "
                                         f"{MAX_CAPTION_SENTENCES} sentences)", f.line, t,
                                         f"Keep: \"{kept[:160]}\" | Move to {where}: "
                                         f"\"{excess[:200]}\""))
            elif n_words < lo:
                gate.issues.append(Issue("MEDIUM", "caption-too-short", f"{n_words} words < {lo}",
                                         f.line, t, "Name the quantity, the data and the "
                                         "condition shown."))
        # -------------------------------------------------------- overflow & float guard
        if f.env.startswith("sideways") or re.search(r"\\begin\{landscape\}", f.body):
            gate.issues.append(Issue("HIGH", "rotated-float", "rotated/landscape floats are not "
                                     "allowed; restyle to portrait width", f.line, t))
        if set("htbp") - set(f.placement.replace("!", "")):
            gate.issues.append(Issue("HIGH", "placement", f"placement [{f.placement or 'none'}] "
                                     "must be [htbp]", f.line, t))
        if not placeins_auto:
            nxt_sec = re.search(r"\\(?:section|chapter|bibliography|printbibliography|appendix"
                                r"|end\{document\})", clean[f.end:])
            seg = clean[f.end:f.end + (nxt_sec.start() if nxt_sec else len(clean))]
            if "\\FloatBarrier" not in seg:
                gate.issues.append(Issue("HIGH", "float-barrier", "no \\FloatBarrier before the "
                                         "next section; the float can drift", f.line, t))
        if f.kind == "table" and re.search(r"\\begin\{tabular\*?\}", f.body):
            bounded = re.search(r"\\resizebox\{\\(?:columnwidth|linewidth|textwidth)\}\{!\}",
                                f.body) or re.search(r"\\begin\{adjustbox\}\{[^}]*max width",
                                                     f.body)
            if not bounded:
                gate.issues.append(Issue("HIGH", "table-width-bound", "tabular without tabularx "
                                         "or \\resizebox{\\columnwidth}{!}", f.line, t))
        if f.kind == "table" and re.search(r"\\begin\{longtable\}", f.body):
            gate.issues.append(Issue("MEDIUM", "longtable", "longtable inside a float", f.line, t))
        for g in re.finditer(r"\\includegraphics(\[[^\]]*\])?\{", f.body):
            opts = g.group(1) or ""
            limit = WIDTHS_IN["double" if f.env.endswith("*") or not twocol else "single"]
            if width_class:
                limit = WIDTHS_IN[width_class]
            wm = re.search(r"width\s*=\s*([\d.]*)\s*\\(columnwidth|linewidth|textwidth)", opts)
            am = re.search(r"width\s*=\s*([\d.]+)\s*(in|cm|mm|pt)", opts)
            if wm:
                factor = float(wm.group(1) or 1)
                if factor > 1.0:
                    gate.issues.append(Issue("HIGH", "graphic-overflow", f"width={factor}\\"
                                             f"{wm.group(2)} exceeds the column", f.line, t))
                if twocol and not f.env.endswith("*") and wm.group(2) == "textwidth":
                    gate.issues.append(Issue("HIGH", "graphic-overflow", "\\textwidth graphic in "
                                             "a single-column float of a two-column layout",
                                             f.line, t, "use figure* or \\columnwidth"))
            elif am:
                inches = float(am.group(1)) / {"in": 1, "cm": 2.54, "mm": 25.4, "pt": 72}[am.group(2)]
                if inches > limit + 1e-6:
                    gate.issues.append(Issue("HIGH", "graphic-overflow", f"{inches:.2f} in wide; "
                                             f"limit {limit:.2f} in", f.line, t))
            elif not re.search(r"height\s*=|scale\s*=", opts):
                gate.issues.append(Issue("MEDIUM", "unbounded-graphic", "includegraphics without "
                                         "width; it renders at natural size", f.line, t))
    if floats and not placeins_auto and "placeins" not in preamble and doc_start >= 0:
        gate.issues.append(Issue("HIGH", "placeins", "\\usepackage{placeins} missing "
                                 "(needed for \\FloatBarrier)"))
    if doc_start >= 0 and re.search(r"\\usepackage(\[[^\]]*\])?\{[^}]*\b(lscape|pdflscape)\b",
                                    preamble):
        gate.issues.append(Issue("MEDIUM", "landscape-package", "lscape/pdflscape loaded; "
                                 "landscape pages are not allowed"))
    return LintResult(gate, floats)


def fix_tex_text(tex: str, log: bool = True) -> tuple[str, list[str]]:
    """Apply mechanical repairs; returns (new_text, list of change notes)."""
    notes: list[str] = []
    out = tex
    for _ in range(3):  # offsets shift after each edit, so re-parse
        floats = find_floats(strip_comments(out))
        changed = False
        for f in sorted(floats, key=lambda f: f.start, reverse=True):
            seg = out[f.start:f.end]
            new = seg
            if set("htbp") - set(f.placement.replace("!", "")):
                new = re.sub(r"^(\\begin\{" + re.escape(f.env) + r"\})(\[[^\]]*\])?",
                             r"\1[htbp]", new)
            if f.kind == "table" and re.search(r"\\begin\{tabular\}", new) and not re.search(
                    r"\\resizebox|max width", new):
                bound = "\\textwidth" if f.env.endswith("*") else "\\columnwidth"
                new = re.sub(r"(\\begin\{tabular\}.*?\\end\{tabular\})",
                             lambda m, b=bound: f"\\resizebox{{{b}}}{{!}}{{%\n{m.group(1)}}}",
                             new, count=1, flags=re.S)
            def clamp(m: re.Match) -> str:
                val, unit = float(m.group(1)), m.group(2)
                inches = val / {"in": 1, "cm": 2.54, "mm": 25.4, "pt": 72}[unit]
                return "width=\\linewidth" if inches > WIDTHS_IN["single"] else m.group(0)

            new = re.sub(r"width\s*=\s*([\d.]+)\s*(in|cm|mm|pt)", clamp, new)
            new = re.sub(r"width\s*=\s*([\d.]+)\s*\\(columnwidth|linewidth|textwidth)",
                         lambda m: f"width=\\{m.group(2)}" if float(m.group(1)) > 1 else
                         m.group(0), new)
            if new != seg:
                cat = "table_margin"
                if log:
                    log_pair(seg, new, cat, "manuscript_linter", {"float": f.name})
                out = out[:f.start] + new + out[f.end:]
                notes.append(f"{f.name}: placement/width bound")
                changed = True
        if not changed:
            break
    # caption length
    floats = find_floats(strip_comments(out))
    for f in sorted(floats, key=lambda f: f.start, reverse=True):
        if not f.caption_span:
            continue
        lo, hi = CAPTION_LIMITS[f.kind]
        n_words = len(latex_to_words(re.sub(r"\\label\{[^}]*\}", "", f.caption)))
        if n_words <= hi and len(caption_sentences(f.caption)) <= MAX_CAPTION_SENTENCES:
            continue
        kept, excess = split_caption(f.caption, f.kind)
        labels = "".join(re.findall(r"\\label\{[^}]*\}", f.caption))
        if not excess or len(latex_to_words(kept)) < lo // 2:
            continue
        s, e = f.caption_span
        old_float = out[f.start:f.end]
        out = out[:s] + kept + labels + out[e:]
        note = (f"\n% scholar-studio: caption commentary moved here for {f.name}; integrate it "
                f"into the Results prose:\n% {excess}\n")
        ref = None
        if f.labels:
            ref = re.search(r"\\(?:c|C|auto)?ref\{[^}]*" + re.escape(f.labels[0]), out)
        if ref:
            para_end = out.find("\n\n", ref.end())
            para_end = para_end if para_end >= 0 else len(out)
            out = out[:para_end] + note + out[para_end:]
        else:
            end = out.find(f"\\end{{{f.env}}}", f.start) + len(f"\\end{{{f.env}}}")
            out = out[:end] + note + out[end:]
        if log:
            new_float = find_floats(strip_comments(out))
            match = next((g for g in new_float if g.labels == f.labels), None)
            if match:
                log_pair(old_float, out[match.start:match.end], "caption_conciseness",
                         "manuscript_linter", {"float": f.name, "moved_words":
                                               len(latex_to_words(excess))})
        notes.append(f"{f.name}: caption trimmed, {len(latex_to_words(excess))} words moved")
    # float barriers
    clean = strip_comments(out)
    floats = find_floats(clean)
    for f in sorted(floats, key=lambda f: f.start, reverse=True):
        nxt = re.search(r"\\(?:section|chapter|bibliography|printbibliography|appendix|"
                        r"end\{document\})", clean[f.end:])
        seg = clean[f.end:f.end + (nxt.start() if nxt else len(clean))]
        if "\\FloatBarrier" not in seg:
            out = out[:f.end] + "\n\\FloatBarrier" + out[f.end:]
            notes.append(f"{f.name}: \\FloatBarrier added")
    if floats and "placeins" not in out[:max(0, out.find("\\begin{document}"))]:
        out = out.replace("\\begin{document}", "\\usepackage{placeins}\n\\begin{document}", 1)
        notes.append("added \\usepackage{placeins}")
    return out, notes


# -------------------------------------------------------------------------------- .docx

CAP_RE = re.compile(r"^\s*(Figure|Fig\.|Table)\s+(\d+)\s*[.:|]\s*(.*)", re.I | re.S)
MENTION_RE = re.compile(r"\b(Figures?|Figs?\.|Tables?)\s+(\d+)", re.I)


def _kind(word: str) -> str:
    return "table" if word.lower().startswith("tab") else "figure"


def lint_docx(path: str | Path, max_width_in: float = WIDTHS_IN["margin"]) -> LintResult:
    from docx import Document
    from docx.oxml.ns import qn

    doc = Document(str(path))
    gate = GateResult("manuscript_linter_docx")
    sec = doc.sections[0]
    text_w = (sec.page_width - sec.left_margin - sec.right_margin) / 914400
    limit = min(max_width_in, text_w)
    gate.metrics["text_width_in"] = round(text_w, 3)
    captions, prose = {}, []
    for i, p in enumerate(doc.paragraphs):
        m = CAP_RE.match(p.text)
        if m and (p.style.name.lower().startswith("caption") or len(p.text) < 600):
            captions[(_kind(m.group(1)), m.group(2))] = (m.group(3).strip(), i + 1)
        else:
            prose.append((i + 1, p.text))
    for (kind, num), (cap, para) in captions.items():
        t = f"{kind.title()} {num}"
        sents, narrative = [], False
        for _pi, txt in prose:
            for mm in MENTION_RE.finditer(txt):
                if _kind(mm.group(1)) == kind and mm.group(2) == num:
                    s, s0 = _sentence_at(txt, mm.start())
                    sents.append(s)
                    narrative |= not _parenthetical(s, mm.start() - s0)
        if not sents:
            gate.issues.append(Issue("HIGH", "orphan-float", f"{t} is never mentioned in the "
                                     "body text", para, t))
        else:
            words = sum(len(s.split()) for s in set(sents))
            if not narrative:
                gate.issues.append(Issue("HIGH", "bare-callout", f"{t} only cited in "
                                         "parentheses", para, t))
            if words < MIN_DISCUSSION_WORDS or not any(ANALYTIC.search(
                    MENTION_RE.sub("", s)) for s in sents):
                gate.issues.append(Issue("HIGH", "undiscussed-float", f"{t} gets {words} words "
                                         "of discussion", para, t))
        lo, hi = CAPTION_LIMITS[kind]
        n = len(cap.split())
        ns = len(caption_sentences(cap))
        if n > hi or ns > MAX_CAPTION_SENTENCES:
            kept, excess = split_caption(cap, kind)
            gate.issues.append(Issue("HIGH", "caption-length", f"{n} words / {ns} sentences "
                                     f"(limit {lo}-{hi})", para, t, f"Keep: \"{kept[:120]}\" | "
                                     f"Move to the citing paragraph: \"{excess[:160]}\""))
        elif n < lo:
            gate.issues.append(Issue("MEDIUM", "caption-too-short", f"{n} words < {lo}", para, t))
    for ti, table in enumerate(doc.tables, 1):
        t = f"docx table {ti}"
        layout = table._tbl.tblPr.find(qn("w:tblLayout"))
        if layout is None or layout.get(qn("w:type")) != "fixed":
            gate.issues.append(Issue("HIGH", "table-autofit", "autofit is on; Word can widen the "
                                     "table past the margins", target=t, suggestion="set "
                                     "table.autofit = False (fixed layout)"))
        cols = table._tbl.tblGrid.findall(qn("w:gridCol"))
        w = sum(int(c.get(qn("w:w"), "0")) for c in cols) / 1440
        if w > limit + 0.01:
            gate.issues.append(Issue("HIGH", "table-width", f"{w:.2f} in > {limit:.2f} in",
                                     target=t))
    body = doc.element.body
    anchors = body.findall(".//" + qn("wp:anchor"))
    for _a in anchors:
        gate.issues.append(Issue("HIGH", "floating-image", "image is anchored (floating) and can "
                                 "overlap text", suggestion="set wrapping to 'In line with text'"))
    for shape in doc.inline_shapes:
        w = shape.width / 914400 if shape.width else 0
        if w > limit + 0.01:
            gate.issues.append(Issue("HIGH", "image-width", f"inline image {w:.2f} in > "
                                     f"{limit:.2f} in"))
    gate.metrics.update({"captions": len(captions), "tables": len(doc.tables),
                         "images": len(doc.inline_shapes) + len(anchors)})
    return LintResult(gate)


def fix_docx(path: str | Path, out: str | Path | None = None,
             max_width_in: float = WIDTHS_IN["margin"]) -> list[str]:
    from docx import Document
    from docx.oxml import OxmlElement
    from docx.oxml.ns import qn
    from docx.shared import Emu

    doc = Document(str(path))
    sec = doc.sections[0]
    limit = min(max_width_in, (sec.page_width - sec.left_margin - sec.right_margin) / 914400)
    notes = []
    for ti, table in enumerate(doc.tables, 1):
        table.autofit = False
        pr = table._tbl.tblPr
        lay = pr.find(qn("w:tblLayout"))
        if lay is None:
            lay = OxmlElement("w:tblLayout")
            pr.append(lay)
        lay.set(qn("w:type"), "fixed")
        cols = table._tbl.tblGrid.findall(qn("w:gridCol"))
        w = sum(int(c.get(qn("w:w"), "0")) for c in cols) / 1440
        if w > limit and w > 0:
            k = limit / w
            for c in cols:
                c.set(qn("w:w"), str(int(int(c.get(qn("w:w"))) * k)))
            for row in table.rows:
                for cell in row.cells:
                    if cell.width:
                        cell.width = Emu(int(cell.width * k))
            notes.append(f"table {ti}: scaled {w:.2f} -> {limit:.2f} in")
        notes.append(f"table {ti}: fixed layout")
    for shape in doc.inline_shapes:
        w = shape.width / 914400 if shape.width else 0
        if w > limit:
            k = limit / w
            shape.width, shape.height = Emu(int(shape.width * k)), Emu(int(shape.height * k))
            notes.append(f"image scaled {w:.2f} -> {limit:.2f} in")
    doc.save(str(out or path))
    return notes


# -------------------------------------------------------------------------------- entry

def lint_path(path: str | Path, width_class: str | None = None) -> LintResult:
    p = Path(path)
    if p.suffix.lower() == ".docx":
        return lint_docx(p)
    tex = expand_inputs(p.read_text(encoding="utf-8", errors="replace"), p.parent)
    return lint_tex_text(tex, width_class)


def fix_path(path: str | Path, out: str | Path | None = None, log: bool = True) -> list[str]:
    p = Path(path)
    if p.suffix.lower() == ".docx":
        return fix_docx(p, out)
    new, notes = fix_tex_text(p.read_text(encoding="utf-8", errors="replace"), log)
    Path(out or p).write_text(new, encoding="utf-8")
    return notes
