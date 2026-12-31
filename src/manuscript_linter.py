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

import layout_ref_miner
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

BRIDGE_DEFAULT, BRIDGE_MIN, BRIDGE_MAX = 40, 25, 60


def _float_spacing(clean: str, floats: list[Float], gate: GateResult) -> None:
    """Block floats with nothing between them; flag a bridge of only a line or two."""
    p25 = layout_ref_miner.norm("bridge_words")[0].get("p25", BRIDGE_DEFAULT)
    floor = min(max(p25, BRIDGE_MIN), BRIDGE_MAX)
    spans = []
    for m in re.finditer(r"\\begin\{(figure|table)\*?\}.*?\\end\{\1\*?\}", clean, re.S):
        label = re.search(r"\\label\{([^}]*)\}", m.group(0))
        spans.append((m.start(), m.end(), label.group(1) if label else m.group(1)))
    for (_, end, a), (start, _, b) in zip(spans, spans[1:]):
        between = re.sub(r"\\(FloatBarrier|clearpage|newpage|vspace\*?\{[^}]*\})", " ", clean[end:start])
        line = line_of(clean, start)
        if not between.strip():
            gate.issues.append(Issue("HIGH", "stacked-floats", f"{a} and {b} have no text between "
                                     "them", line, b, "Put the paragraph that introduces the "
                                     "second float between the two."))
        elif (n := len(latex_to_words(between))) < floor:
            gate.issues.append(Issue("MEDIUM", "thin-bridge", f"only {n} words between {a} and {b};"
                                     f" aim for at least {floor}", line, b, "Explain what the data "
                                     "in the float show. Never pad with filler."))


def _reference_count(full_text: str, venue: str | None, gate: GateResult) -> None:
    keys: set[str] = set()
    for m in re.finditer(r"\\[A-Za-z]*cite[A-Za-z]*\*?(?:\[[^\]]*\])*\{([^}]*)\}", full_text):
        keys.update(k.strip() for k in m.group(1).split(",") if k.strip())
    stats, source = layout_ref_miner.norm("references", venue)
    gate.metrics["references"] = len(keys)
    if stats and len(keys) < stats["p25"]:
        gate.issues.append(Issue("MEDIUM", "reference-count", f"{len(keys)} references cited; a "
                                 f"quarter of articles have under {stats['p25']} and the median is "
                                 f"{stats['median']} ({source})", 0, "", "Add only sources that "
                                 "were checked and support a specific claim."))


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

    _float_spacing(clean, floats, gate)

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


# ===================================================================== section structure
#
# Section-count / section-order gate and one structural check per canonical section. Every
# check works on LaTeX (raw text plus a plain-text rendering) and on markdown-like text, which is
# what .docx manuscripts and harvested JATS/S2ORC sections are converted to.

ABSTRACT_WORDS = (150, 250)
_CUES = {
    "problem": r"\b(?:challeng\w*|problems?|difficult\w*|lack\w*|limited|limitations?|remains?|"
               r"however|costly|unreliable|fail\w*|gaps?|bottlenecks?|vulnerab\w*|hard to|unclear|"
               r"issues?|risks?|threats?|struggle\w*)\b",
    "method": r"\b(?:we (?:propose|present|develop|introduce|design|build|formulate|devise|train|"
              r"combine|describe)|this (?:paper|study|work|article) (?:proposes|presents|develops|"
              r"introduces|describes)|our (?:method|approach|framework|model|system|pipeline)|"
              r"(?:is|are) proposed)\b",
    "impact": r"\b(?:enabl\w*|implications?|practical\w*|deploy\w*|supports?|benefit\w*|"
              r"can (?:be used|help|inform|guide|serve)|applicab\w*|impact\w*|real-world|"
              r"operators?|practitioners?|decisions?|policy|scales? to|useful|safer|"
              r"cost-effective|in practice)\b",
    "result": r"\b(?:achiev\w*|improv\w*|reduc\w*|increas\w*|outperform\w*|lower\w*|higher|"
              r"reach\w*|gains?|accuracy|error|F1|faster|speed-?up|cuts?)\b",
    "motivation": r"\b(?:increasing\w*|growing|critical|important|essential|widely|safety|costs?|"
                  r"demand\w*|rel(?:y|ies) on|central|key (?:role|component)|millions?|billions?|"
                  r"every year|annually|need for|crucial|vital|ubiquitous|common)\b",
    "gap": r"\b(?:however|remains? (?:open|unclear|unexplored|unaddressed|difficult|limited)|"
           r"lack\w*|limited|few (?:studies|works|methods)|no (?:prior|existing|previous)|"
           r"not yet|gaps?|fail\w* to|cannot|unclear|unexplored|overlook\w*|ignore\w*)\b",
    "taxonomy": r"\b(?:(?:we|this section) (?:group|organi[sz]e|categori[sz]e|classif(?:y|ies)|"
                r"divide)|(?:two|three|four|five|several) (?:lines|streams|families|categories|"
                r"groups|threads|classes) of (?:work|research|studies|methods|approaches)|"
                r"taxonomy)\b",
    "bridge": r"\b(?:however|unlike|in contrast|none of (?:these|the)|no (?:prior|existing|"
              r"previous)|remains? (?:open|unexplored|unaddressed|unclear)|gaps?|we (?:address|"
              r"fill|close)|this (?:work|paper|study) (?:differs|addresses|fills|extends|"
              r"complements|closes))\b",
    "architecture": r"\b(?:architecture|overview|pipeline|framework|workflow|schematic|block "
                    r"diagram|modules?|components?|stages?)\b",
    "implementation": r"\b(?:implemented (?:in|with|using)|pytorch|tensorflow|jax|scikit-learn|"
                      r"matlab|python|gpus?|cpus?|nvidia|rtx|a100|v100|hardware|source code|code "
                      r"(?:is|will be) (?:publicly )?available|github|adam|sgd|optimi[sz]er|"
                      r"learning rate|batch size|epochs?|training (?:took|time)|inference time)\b",
    "dataset": r"\b(?:datasets?|data ?sets?|corpus|corpora|benchmarks?|collected|records|samples|"
               r"recordings|traces|logs)\b",
    "baseline": r"\b(?:baselines?|compar(?:e|ed|ing) (?:against|with|to)|state-of-the-art|"
                r"competing (?:methods|models)|reference (?:methods|models))\b",
    "hyper": r"\b(?:learning rate|batch size|epochs?|hyper-?parameters?|dropout|weight decay|"
             r"optimi[sz]er|momentum|regulari[sz]ation|grid search|tuned|kernel size|hidden "
             r"(?:units|size|dimension)|number of (?:layers|trees|estimators|neighbou?rs|heads)|"
             r"window (?:size|length)|thresholds? (?:of|was|is|set))\b|\\(?:alpha|beta|lambda|"
             r"gamma|eta)\s*=",
    "metric": r"\b(?:metrics?|accuracy|F1|F-?score|precision|recall|RMSE|MAE|MAPE|AUC|ROC|mAP|"
              r"IoU|BLEU|latency|throughput|error rate|R\^?2|mean (?:absolute|squared)|false "
              r"(?:alarm|positive) rate|detection rate|success rate)\b",
    "benchmark": r"\b(?:outperform\w*|compared (?:with|to)|versus|vs\.?|than (?:the )?(?:baselines?|"
                 r"best|competing)|baselines?|state-of-the-art|benchmark\w*)\b",
    "ablation": r"\b(?:ablat\w*|without (?:the|its|our)|w/o|removing (?:the|each)|removes? (?:the|"
                r"each)|component (?:analysis|contribution)|contribution of each|sensitivity "
                r"analysis)\b",
    "mechanism": r"\b(?:because|due to|explain\w*|mechanisms?|attribut\w* to|driven by|stems? "
                 r"from|caus\w*|leads? to|this (?:suggests|indicates|implies))\b",
    "limitation": r"\b(?:limitations?|shortcomings?|caveats?|limited (?:to|by)|does not "
                  r"(?:capture|account|generali[sz]e|handle|model)|we did not)\b",
    "threats": r"\b(?:threats? to (?:the )?validity|(?:internal|external|construct|conclusion) "
               r"validity|generali[sz]\w*|confound\w*|(?:selection|sampling) bias|biase?s?|"
               r"representativeness|may not (?:hold|transfer|generali[sz]e))\b",
    "future": r"\b(?:future (?:work|research|studies|versions?)|in the future|next step|"
              r"we (?:plan|intend) to|"
              r"will (?:extend|investigate|explore|evaluate|integrate|deploy|release|study)|"
              r"remains? to be|further work)\b",
}
CUE = {k: re.compile(v, re.I) for k, v in _CUES.items()}
_LAUNDRY = re.compile(r"^(?:in (?:19|20)\d\d\b|[A-Z][a-z]+ et al\.|[A-Z][a-z]+ and [A-Z][a-z]+ "
                      r"\[|in \[\d+\]|the authors (?:of|in) \[|refs?\.? \[|\[\d+(?:[,-]\s?\d+)*\] "
                      r"(?:propos|present|develop|introduc|stud|us|appl|extend|show))", re.I)
_VAGUE_FUTURE = re.compile(r"^(?:in (?:the )?future,? )?(?:we will|future work (?:will|could|may))"
                           r" (?:further )?(?:improve|explore|study|investigate) (?:the |this |"
                           r"our )?(?:method|model|approach|performance|other|more)\b", re.I)


def tex_to_plain(tex: str) -> str:
    """Readable plain text of a LaTeX fragment; floats dropped, lists become '- ' lines."""
    t = strip_comments(tex)
    t = re.sub(r"\\begin\{(figure|table|sidewaystable|sidewaysfigure)(\*?)\}.*?\\end\{\1\2\}", " ",
               t, flags=re.S)
    t = re.sub(r"\\(?:citet|citeauthor)\*?(?:\[[^\]]*\])*\{[^}]*\}", "Smith et al. [1]", t)
    t = re.sub(r"~?\\(?:cite\w*)\*?(?:\[[^\]]*\])*\{[^}]*\}", " [1]", t)
    t = re.sub(r"\\(?:c|C|auto|eq|v)?ref\*?\{[^}]*\}", "1", t)
    t = re.sub(r"\\label\{[^}]*\}", "", t)
    t = re.sub(r"\\begin\{(equation|align|gather|multline)(\*?)\}.*?\\end\{\1\2\}", " X ", t,
               flags=re.S)
    t = re.sub(r"\$\$.*?\$\$|\\\[.*?\\\]", " X ", t, flags=re.S)
    t = re.sub(r"\$[^$]*\$", "X", t)
    t = re.sub(r"\\item\s*(?:\[[^\]]*\])?", "\n- ", t)
    t = re.sub(r"\\(?:sub)*section\*?\{([^}]*)\}", r"\n### \1\n", t)
    t = re.sub(r"\\paragraph\*?\{([^}]*)\}", r"\n### \1\n", t)
    t = re.sub(r"\\begin\{[^}]*\}(?:\{[^}]*\}|\[[^\]]*\])*|\\end\{[^}]*\}", "\n", t)
    t = t.replace("\\%", "%").replace("~", " ")
    t = re.sub(r"\\[a-zA-Z]+\*?(?:\[[^\]]*\])?", "", t)
    t = re.sub(r"[{}]", "", t)
    t = re.sub(r"[ \t]+", " ", t)
    return re.sub(r"\n\s*\n(?:\s*\n)+", "\n\n", t).strip()


def plain_of(text: str, fmt: str) -> str:
    return tex_to_plain(text) if fmt == "tex" else text


def sentences(plain: str) -> list[str]:
    plain = re.sub(r"\b(Fig|Figs|Eq|Eqs|Tab|Ref|Refs|e\.g|i\.e|vs|et al|approx|cf)\.", r"\1<DOT>",
                   plain)
    out = []
    for para in re.split(r"\n\s*\n", plain):
        lines = [ln.strip() for ln in para.splitlines() if not ln.lstrip().startswith("#")]
        for ln in lines:
            for s in SENT_SPLIT.split(ln):
                s = s.replace("<DOT>", ".").strip().lstrip("-*\u2022 ").strip()
                if len(s.split()) >= 3:
                    out.append(s)
    return out


def words_of(plain: str) -> int:
    return len(re.findall(r"[A-Za-z0-9]+(?:[.'\-][A-Za-z0-9]+)*",
                          re.sub(r"(?m)^#+\s.*$", "", plain)))


def _has(key: str, *texts: str) -> bool:
    return any(CUE[key].search(t) for t in texts if t)


def _bullets(text: str, fmt: str) -> int:
    if fmt == "tex":
        best = 0
        for m in re.finditer(r"\\begin\{(itemize|enumerate|description)\}(.*?)\\end\{\1\}", text,
                             re.S):
            best = max(best, len(re.findall(r"\\item\b", m.group(2))))
        return best
    return len(re.findall(r"(?m)^\s*(?:[-*\u2022]|\d+[.)]|\(\d+\)|\([a-z]\))\s+\S", text))


def _issue(sev: str, rule: str, msg: str, section: str, line: int = 0, fix: str = "") -> Issue:
    return Issue(sev, rule, msg, line, section, fix)


def check_abstract(text: str, fmt: str, ctx: dict) -> list[Issue]:
    plain = plain_of(text, fmt)
    n = words_of(plain)
    out = []
    lo, hi = ctx.get("abstract_words", ABSTRACT_WORDS)
    if not lo <= n <= hi:
        out.append(_issue("HIGH", "abstract-length", f"{n} words (target {lo}-{hi})", "abstract",
                          fix="Cut background sentences or add the missing result/impact."))
    sents = sentences(plain)
    moves = {"problem": _has("problem", plain),
             "method": _has("method", plain),
             "quantitative result": any(re.search(r"\d", s) and CUE["result"].search(s)
                                        for s in sents),
             "impact": _has("impact", plain)}
    fixes = {"problem": "State the problem or gap in one sentence.",
             "method": "Say what you propose (We propose/present ...).",
             "quantitative result": "Report the headline number with its metric and baseline.",
             "impact": "Close with what the result enables in practice."}
    for move, ok in moves.items():
        if not ok:
            out.append(_issue("HIGH", "abstract-move", f"no {move} sentence", "abstract",
                              fix=fixes[move]))
    return out


def check_introduction(text: str, fmt: str, ctx: dict) -> list[Issue]:
    plain = plain_of(text, fmt)
    out = []
    if not _has("motivation", plain):
        out.append(_issue("HIGH", "intro-motivation", "no motivation (why the problem matters)",
                          "introduction"))
    if not _has("gap", plain):
        out.append(_issue("HIGH", "intro-gap", "no technical gap (what prior work cannot do)",
                          "introduction", fix="Add a 'However, ...' sentence naming the gap."))
    n = _bullets(text, fmt)
    if n < 2:
        out.append(_issue("HIGH", "intro-contributions", "no bulleted contribution list",
                          "introduction", fix="End with 'The contributions of this paper are:' and "
                          "an itemize list of 3-4 concrete contributions."))
    elif not re.search(r"\bcontribution", plain, re.I):
        out.append(_issue("MEDIUM", "intro-contribution-lead", "list present but never introduced "
                          "as the paper's contributions", "introduction"))
    return out


def _table_ok(body: str) -> tuple[bool, str]:
    if "\\toprule" not in body or "\\bottomrule" not in body:
        return False, "no booktabs rules (\\toprule/\\midrule/\\bottomrule)"
    if "\\hline" in body or re.search(r"\\begin\{tabular\w*\}(?:\{[^}]*\})?\{[^}]*\|", body):
        return False, "vertical rules or \\hline (not booktabs style)"
    if not (re.search(r"\\begin\{tabularx\}", body) or re.search(
            r"\\resizebox\{\\(?:columnwidth|linewidth|textwidth)\}", body) or
            re.search(r"max width", body)):
        return False, "not width-bounded (use tabularx or \\resizebox{\\columnwidth}{!})"
    return True, ""


def check_related_work(text: str, fmt: str, ctx: dict) -> list[Issue]:
    plain = plain_of(text, fmt)
    out = []
    sents = sentences(plain)
    heads = (len(re.findall(r"\\(?:sub)+section\*?\{|\\paragraph\*?\{", text)) if fmt == "tex"
             else len(re.findall(r"(?m)^#{3,}\s+\S|^\*\*[^*]{3,60}\*\*", text)))
    if heads < 2 and not _has("taxonomy", plain):
        out.append(_issue("HIGH", "related-work-taxonomy", "no thematic taxonomy (fewer than two "
                          "themed subsections and no grouping sentence)", "related_work",
                          fix="Group prior work into 2-4 themes, one \\paragraph{} each."))
    if len(sents) >= 4:
        laundry = sum(bool(_LAUNDRY.match(s)) for s in sents)
        years = re.findall(r"(?:^|[.] )In ((?:19|20)\d\d)\b", " ".join(sents))
        chrono = len(years) >= 3 and years == sorted(years)
        if laundry / len(sents) >= 0.35 or chrono:
            out.append(_issue("HIGH", "related-work-laundry-list", f"{laundry}/{len(sents)} "
                              "sentences open with an author or reference (chronological "
                              "summary)", "related_work", fix="Lead each sentence with the idea, "
                              "then cite: 'Graph models capture X [3,5], but ...'."))
    if fmt == "tex":
        tabs = [f for f in find_floats(text) if f.kind == "table"]
        refs = {k.strip() for m in REF_RE.finditer(text) for k in m.group(1).split(",")}
        local = {lab for t in tabs for lab in t.labels}
        tabs += [f for f in ctx.get("floats", []) if f.kind == "table" and set(f.labels) & refs
                 and not set(f.labels) & local]
        if not tabs:
            out.append(_issue("HIGH", "related-work-table", "no comparison table of prior work",
                              "related_work", fix="Add a booktabs table: rows = works, columns = "
                              "the capabilities your gap is about."))
        elif not any(_table_ok(t.body)[0] for t in tabs):
            out.append(_issue("HIGH", "related-work-table-style", _table_ok(tabs[0].body)[1],
                              "related_work", tabs[0].line))
    elif not re.search(r"\btable\b", plain, re.I) and not re.search(r"(?m)^\|", text) and \
            "[docx-table]" not in text:
        out.append(_issue("MEDIUM", "related-work-table", "no comparison table of prior work",
                          "related_work"))
    paras = [p for p in re.split(r"\n\s*\n", plain) if words_of(p) >= 15]
    tail = " ".join(sentences(paras[-1] if paras else plain)[-3:])
    if not _has("bridge", tail):
        out.append(_issue("HIGH", "related-work-gap-bridge", "the section does not end by "
                          "stating the gap this paper fills", "related_work",
                          fix="Close with 'None of these ... ; this paper ...'."))
    return out


_VEC = re.compile(r"\\(mathbf|boldsymbol|bm|vec|mathbfit)\{\\?([A-Za-z]+)\}")
_DEF = re.compile(r"(?:let|where|and)\s+\$([^$]{1,30})\$\s+(?:denotes?|be|is|represents?)\s+"
                  r"(?:the\s+|an?\s+)?([a-z][a-z\- ]{2,40})", re.I)


def check_methodology(text: str, fmt: str, ctx: dict) -> list[Issue]:
    plain = plain_of(text, fmt)
    out = []
    if fmt == "tex":
        styles: dict[str, set[str]] = {}
        for m in _VEC.finditer(text):
            styles.setdefault(m.group(2), set()).add(m.group(1))
        mixed = sorted(s for s, v in styles.items() if len(v) > 1)
        if mixed:
            out.append(_issue("HIGH", "notation-inconsistent", "symbol(s) "
                              f"{', '.join(mixed)} typeset with different vector styles",
                              "methodology", fix="Pick one style (e.g. \\mathbf) for vectors."))
        meaning: dict[str, str] = {}
        for m in _DEF.finditer(text):
            sym = m.group(1).replace(" ", "")
            head = " ".join(m.group(2).lower().split()[:2])
            if sym in meaning and meaning[sym].split()[0] != head.split()[0]:
                out.append(_issue("HIGH", "notation-redefined", f"${sym}$ is defined as "
                                  f"'{meaning[sym]}' and later as '{head}'", "methodology"))
            meaning.setdefault(sym, head)
        has_eq = bool(re.search(r"\\begin\{(?:equation|align)|\$[^$]*[=_^\\][^$]*\$", text))
        if has_eq and not re.search(r"\b(?:where|denotes?|let|represents?|is the|are the)\b",
                                    plain, re.I):
            out.append(_issue("MEDIUM", "notation-undefined", "equations without symbol "
                              "definitions ('where X denotes ...')", "methodology"))
    fig_sent = [s for s in sentences(plain) if re.search(r"\bFig(?:ure)?s?\.?\s*\d", s)]
    if fmt == "tex":
        local = find_floats(text)
        fig_labels = {lab for f in ctx.get("floats", []) + local if f.kind == "figure"
                      for lab in f.labels}
        prose = _blank_floats(text, local)
        for m in REF_RE.finditer(prose):
            keys = {k.strip() for k in m.group(1).split(",")}
            if keys & fig_labels or any(k.startswith("fig") for k in keys):
                s, s0 = _sentence_at(prose, m.start())
                if not _parenthetical(s, m.start() - s0):
                    fig_sent.append(tex_to_plain(s))
    if not any(CUE["architecture"].search(s) for s in fig_sent):
        out.append(_issue("HIGH", "architecture-diagram", "no sentence discusses an architecture "
                          "or pipeline figure", "methodology", fix="Introduce the overview "
                          "figure: 'Figure~\\ref{fig:arch} shows the pipeline; ...'."))
    if not _has("implementation", plain, text):
        sev = "MEDIUM" if _has("implementation", ctx.get("experimental_setup", "")) else "HIGH"
        out.append(_issue(sev, "implementation-details", "no implementation details (software, "
                          "hardware, training settings or code availability)", "methodology"))
    if ctx.get("setup_in_methods"):
        out += [Issue(i.severity, i.rule, i.message, i.line, "methodology", i.suggestion)
                for i in check_experimental_setup(text, fmt, ctx)]
    return out


def check_experimental_setup(text: str, fmt: str, ctx: dict) -> list[Issue]:
    plain = plain_of(text, fmt)
    out = []
    for key, rule, what in (("dataset", "setup-datasets", "datasets"),
                            ("baseline", "setup-baselines", "baselines"),
                            ("hyper", "setup-hyperparameters", "hyperparameters"),
                            ("metric", "setup-metrics", "evaluation metrics")):
        if not _has(key, plain, text):
            out.append(_issue("HIGH", rule, f"no {what} described", "experimental_setup"))
    return out


def _float_narratives(text: str, fmt: str, ctx: dict) -> list[Issue]:
    out = []
    if fmt == "tex":
        local = find_floats(text)
        prose = _blank_floats(text, local)
        cited: dict[str, list[int]] = {}
        for m in REF_RE.finditer(prose):
            for k in m.group(1).split(","):
                cited.setdefault(k.strip(), []).append(m.start())
        known = {lab: f for f in ctx.get("floats", []) + local for lab in f.labels}
        targets = {f.name: f for f in local}
        targets.update({known[k].name: known[k] for k in cited if k in known})
        for name, f in targets.items():
            offs = sorted(o for lab in f.labels for o in cited.get(lab, []))
            if not offs:
                out.append(_issue("HIGH", "results-float-undiscussed", f"{f.kind} {name} sits in "
                                  "Results but no sentence there discusses it", "results", f.line))
                continue
            sents, narrative = {}, False
            for o in offs:
                s, s0 = _sentence_at(prose, o)
                for part in _discussion(prose, s0, s):
                    sents[" ".join(part.split())] = part
                narrative |= not _parenthetical(s, o - s0)
            words = sum(len(latex_to_words(s)) for s in sents.values())
            if not narrative or words < MIN_DISCUSSION_WORDS:
                what = "no narrative sentence" if not narrative else f"{words} words"
                out.append(_issue("HIGH", "results-float-undiscussed", f"{f.kind} {name}: {what} "
                                  "of discussion in Results", "results", f.line,
                                  "Say what the float shows and why, in a sentence whose subject "
                                  "is the float."))
    else:
        mentions: dict[tuple[str, str], list[bool]] = {}
        for s in sentences(text):
            for mm in MENTION_RE.finditer(s):
                key = (_kind(mm.group(1)), mm.group(2))
                mentions.setdefault(key, []).append(not _parenthetical(s, mm.start()))
        for (kind, num), flags in mentions.items():
            if not any(flags):
                out.append(_issue("HIGH", "results-float-undiscussed", f"{kind} {num} only cited "
                                  "in parentheses", "results"))
    return out


def check_results(text: str, fmt: str, ctx: dict) -> list[Issue]:
    plain = plain_of(text, fmt)
    out = []
    if not _has("benchmark", plain):
        out.append(_issue("HIGH", "results-benchmark", "no benchmark comparison against baselines",
                          "results"))
    if not _has("ablation", plain):
        out.append(_issue("HIGH", "results-ablation", "no ablation study", "results",
                          fix="Remove each component in turn and report the change."))
    if not re.search(r"\\(?:c|C|auto)?ref\{|\b(?:Fig(?:ure)?s?\.?|Tables?)\s*\d", text):
        out.append(_issue("HIGH", "results-no-evidence", "Results cite no figure or table",
                          "results"))
    return out + _float_narratives(text, fmt, ctx)


def check_discussion(text: str, fmt: str, ctx: dict) -> list[Issue]:
    plain = plain_of(text, fmt)
    out = []
    for key, rule, what in (("mechanism", "discussion-mechanism", "mechanistic interpretation "
                             "(why the results occur)"),
                            ("limitation", "discussion-limitations", "explicit limitations"),
                            ("threats", "discussion-threats", "threats to validity "
                             "(generalisation, bias, confounds)")):
        if not _has(key, plain):
            out.append(_issue("HIGH", rule, f"no {what}", "discussion"))
    return out


def _shingles(plain: str, n: int = 6) -> set[tuple[str, ...]]:
    w = re.findall(r"[a-z0-9]+", plain.lower())
    return {tuple(w[i:i + n]) for i in range(max(0, len(w) - n + 1))}


def copy_overlap(a: str, b: str) -> float:
    """Share of ``a``'s 6-gram shingles that also occur in ``b``."""
    sa, sb = _shingles(a), _shingles(b)
    return len(sa & sb) / len(sa) if sa else 0.0


def check_conclusion(text: str, fmt: str, ctx: dict) -> list[Issue]:
    plain = plain_of(text, fmt)
    out = []
    abstract = ctx.get("abstract", "")
    if abstract:
        ov = copy_overlap(plain, plain_of(abstract, fmt))
        if ov >= 0.25:
            out.append(_issue("HIGH", "conclusion-copies-abstract", f"{ov:.0%} of the conclusion's "
                              "6-word phrases repeat the abstract", "conclusion",
                              fix="Synthesise what the results mean together; do not restate."))
    fut = [s for s in sentences(plain) if CUE["future"].search(s)]
    if not fut:
        out.append(_issue("HIGH", "conclusion-future-work", "no future work", "conclusion",
                          fix="Name the next concrete step (data, setting or method)."))
    elif all(_VAGUE_FUTURE.search(s) or len(s.split()) < 10 for s in fut):
        out.append(_issue("MEDIUM", "conclusion-vague-future", "future work is generic",
                          "conclusion", fix="Say which extension, on what data, and why."))
    if words_of(plain) < 60:
        out.append(_issue("MEDIUM", "conclusion-thin", f"{words_of(plain)} words; no synthesis of "
                          "takeaways", "conclusion"))
    return out


# Named analyses and metrics only: study-specific variables cannot be matched reliably by pattern.
_ANALYSES = {name: re.compile(rf"\b(?:{pattern})\b", re.I) for name, pattern in {
    "ablation study": r"ablat\w*",
    "sensitivity analysis": r"sensitivity\s+(?:analys[ie]s|stud(?:y|ies))",
    "cross-validation": r"cross[\s-]+validat\w*",
    "ANOVA": r"ANOVA|analysis\s+of\s+variance",
    "t-test": r"t[\s-]tests?",
    "Wilcoxon test": r"wilcoxon",
    "Mann-Whitney test": r"mann[\s\u2013-]+whitney",
    "Kruskal-Wallis test": r"kruskal[\s\u2013-]+wallis",
    "chi-square test": r"chi[\s-]+squared?",
    "linear regression": r"linear\s+regression",
    "logistic regression": r"logistic\s+regression",
    "correlation analysis": r"correlation\s+analys[ie]s|(?:pearson|spearman)(?:'s)?",
    "survival analysis": r"survival\s+analys[ie]s|kaplan[\s\u2013-]+meier|cox\s+regression",
    "accuracy": r"accuracy",
    "precision": r"precision",
    "recall": r"recall(?!\s+that)",
    "F1 score": r"F1",
    "AUC": r"(?-i:AUC|AUROC)",
    "RMSE": r"RMSE|root[\s-]+mean[\s-]+squared?[\s-]+error",
    "MAE": r"(?-i:MAE)|mean\s+absolute\s+error",
    "MAPE": r"(?-i:MAPE)|mean\s+absolute\s+percentage\s+error",
    "latency": r"latency",
    "throughput": r"throughput",
}.items()}


def _analyses_in(text: str, fmt: str, floats: list) -> set[str]:
    """Named analyses in a section's prose, its subheadings and the floats it holds or cites."""
    if fmt == "tex":
        text = strip_comments(text)
        text = re.sub(r"\$F_\{?1\}?\$", "F1", text)
        text = re.sub(r"\$t\$", "t", text)
        text = re.sub(r"\$\\chi\^\{?2\}?\$", "chi-square", text)
        cited = {k.strip() for m in REF_RE.finditer(text) for k in m.group(1).split(",")}
        shown = find_floats(text) + [f for f in floats if set(f.labels) & cited]
        cells = " ".join(re.sub(r"\\(?:label|ref|includegraphics(?:\[[^\]]*\])?)\{[^}]*\}", " ",
                                f.body) for f in shown)
        text = f"{tex_to_plain(text)}\n{cells}"
    return {name for name, rx in _ANALYSES.items() if rx.search(text)}


def check_methods_results(texts: dict, fmt: str, floats: list) -> list[Issue]:
    """Advisory two-way match between what the methods announce and what the results report."""
    methods = "\n\n".join(dict.fromkeys(
        texts[s] for s in ("methodology", "experimental_setup") if s in texts))
    results = texts.get("results", "")
    if not methods or not results:
        return []
    planned = _analyses_in(methods, fmt, floats)
    reported = _analyses_in(results, fmt, floats)
    out = []
    # .docx table cells are not read, so absence from the Results text proves nothing there.
    missing = [] if "[docx-table]" in results else sorted(planned - reported)
    if missing:
        out.append(_issue("MEDIUM", "methods-without-result", "named in the methods but not found "
                          f"in Results: {', '.join(missing)}", "results",
                          fix="Report each one, or remove it from the methods."))
    undescribed = sorted(reported - planned)
    if undescribed:
        out.append(_issue("MEDIUM", "result-without-method", "reported in Results but not found "
                          f"in the methods: {', '.join(undescribed)}", "methodology",
                          fix="Describe how each one was computed."))
    return out


SECTION_CHECKS = {"abstract": check_abstract,"introduction": check_introduction,
                  "related_work": check_related_work, "methodology": check_methodology,
                  "experimental_setup": check_experimental_setup, "results": check_results,
                  "discussion": check_discussion, "conclusion": check_conclusion}


def lint_section(section: str, text: str, fmt: str = "tex", ctx: dict | None = None) -> GateResult:
    """Structural gate for one section's text (no heading needed)."""
    from section_architecture import canonical

    section = canonical(section)
    if section not in SECTION_CHECKS:
        raise KeyError(f"unknown section {section!r}; choose from {sorted(SECTION_CHECKS)}")
    gate = GateResult(f"section:{section}", metrics={"words": words_of(plain_of(text, fmt))})
    gate.issues += SECTION_CHECKS[section](text, fmt, ctx or {})
    return gate


def lint_structure(segments: list, venue: str | None = "ieee", only: str | None = None,
                   full_text: str = "") -> GateResult:
    """Section-count + order gate against the venue blueprint, then every per-section check."""
    from section_architecture import bucket_sequence, canonical, load_blueprint, merge_buckets

    bp = load_blueprint(venue)
    order = [canonical(s) for s in bp["order"]]
    fmt = "tex" if not segments or segments[0].fmt == "tex" else "md"
    seq = bucket_sequence(segments)
    texts = merge_buckets(segments)
    lo, hi = bp["core_section_count"]["target"]
    gate = GateResult("section_structure", metrics={
        "venue": venue, "blueprint": bp.get("source", ""), "sections": len(seq),
        "target_count": f"{lo}-{hi}", "order": " > ".join(seq)})
    if only is None:
        if not lo <= len(seq) <= hi:
            gate.issues.append(Issue("HIGH", "section-count", f"{len(seq)} core sections "
                                     f"({', '.join(seq) or 'none'}); {venue} expects {lo}-{hi}",
                                     suggestion="expected: " + " > ".join(order)))
        for s in order:
            if s not in seq and bp.get("frequency", {}).get(s, 1.0) >= 0.8:
                gate.issues.append(Issue("HIGH", "section-missing", f"no {s} section", target=s))
        ranked = [s for s in seq if s in order]
        for a, b in zip(ranked, ranked[1:]):
            if order.index(a) > order.index(b):
                seg = next(x for x in segments if b in x.buckets)
                gate.issues.append(Issue("HIGH", "section-order", f"{b} comes after {a}; {venue} "
                                         f"order is {' > '.join(order)}", seg.line, b))
        for s in seq:
            if s not in order:
                seg = next(x for x in segments if s in x.buckets)
                gate.issues.append(Issue("MEDIUM", "section-not-in-venue", f"{s} is not a core "
                                         f"section of {venue}", seg.line, s))
        unknown = [x.title for x in segments if not x.buckets and x.title]
        if unknown:
            gate.issues.append(Issue("LOW", "unmapped-heading", "headings not mapped to a core "
                                     f"section: {unknown}"))
        counts = {s: words_of(plain_of(texts[s], fmt)) for s in seq}
        total = sum(counts.values()) or 1
        shares = {s: round(n / total, 3) for s, n in counts.items()}
        gate.metrics["word_share"] = shares
        for s, share in shares.items():
            target = bp.get("word_share", {}).get(s)
            rng = bp.get("word_share_range", {}).get(s)
            if not target:
                continue
            lo_s, hi_s = rng if rng else (target * 0.5, target * 2.0)
            if not lo_s <= share <= hi_s:
                gate.issues.append(Issue("MEDIUM", "section-word-share", f"{s} is {share:.0%} of "
                                         f"the text; {venue} target {target:.0%} "
                                         f"({lo_s:.0%}-{hi_s:.0%})", target=s))
    floats = find_floats(strip_comments(full_text)) if fmt == "tex" and full_text else []
    if only is None and fmt == "tex" and full_text:
        _reference_count(strip_comments(full_text), venue, gate)
    ctx = {"floats": floats, "abstract": texts.get("abstract", ""),
           "experimental_setup": texts.get("experimental_setup", ""),
           "setup_in_methods": "experimental_setup" not in order and "experimental_setup" not in
           seq}
    for s in ([canonical(only)] if only else seq):
        if s not in SECTION_CHECKS:
            continue
        if s not in texts:
            gate.issues.append(Issue("HIGH", "section-missing", f"no {s} section", target=s))
            continue
        seg_line = next((x.line for x in segments if s in x.buckets), 0)
        for i in SECTION_CHECKS[s](texts[s], fmt, ctx):
            i.line = seg_line + i.line - 1 if i.line else seg_line
            gate.issues.append(i)
    if only is None:
        for i in check_methods_results(texts, fmt, floats):
            i.line = next((x.line for x in segments if i.target in x.buckets), 0)
            gate.issues.append(i)
    return gate


def lint_sections_path(path: str | Path, venue: str | None = "ieee",
                       only: str | None = None) -> GateResult:
    from section_architecture import split_manuscript

    p = Path(path)
    segs = split_manuscript(p)
    full = (expand_inputs(p.read_text(encoding="utf-8", errors="replace"), p.parent)
            if p.suffix.lower() == ".tex" else "")
    gate = lint_structure(segs, venue, only, full)
    gate.name = f"section_structure[{p.name}]"
    return gate
