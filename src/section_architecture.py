"""Canonical section taxonomy, manuscript splitters and per-venue section blueprints.

Every module that reasons about paper structure shares this file:

* ``SECTIONS`` - the eight canonical buckets (``abstract`` ... ``conclusion``).
* ``classify_heading`` - maps a heading ("III. Experimental Setup", "Materials and methods",
  "Results and Discussion") to one or more buckets; back matter maps to nothing.
* ``split_manuscript`` - splits .tex, .md/.txt and .docx manuscripts into ``Segment`` objects.
* ``compute_blueprint`` - turns parsed papers (bucket order + word counts) into a journal
  blueprint: core section count, ordering, order family and word-share targets.
* ``FAMILY_BLUEPRINTS`` / ``load_blueprint`` - prior blueprints per publisher family, replaced by
  measured ones once ``harvest-sections`` has profiled the target ISSN.
"""

from __future__ import annotations

import re
import statistics
from dataclasses import dataclass
from pathlib import Path

from studio_common import JOURNAL_PRESETS, line_of, read_braced, read_json, strip_comments

SECTIONS = ("abstract", "introduction", "related_work", "methodology", "experimental_setup",
            "results", "discussion", "conclusion")
LEGACY_NAMES = {"methods": "methodology", "data": "experimental_setup"}
TITLES = {"abstract": "Abstract", "introduction": "Introduction", "related_work": "Related Work",
          "methodology": "Methodology", "experimental_setup": "Experimental Setup",
          "results": "Results", "discussion": "Discussion", "conclusion": "Conclusion"}

_NUM = r"^(?:(?:\d+(?:\.\d+)*|[ivxlc]+|[a-h])[.)]?\s+)?"
_RULES: tuple[tuple[str, tuple[str, ...]], ...] = (
    (r"^abstract\b", ("abstract",)),
    (r"^(?:acknowledg|references|bibliography|appendi|supplementa|data (?:and code )?availab|"
     r"code availab|author (?:contribution|information)|funding|competing|conflicts? of|"
     r"declaration|ethics|nomenclature|abbreviations|biograph)", ()),
    (r"results? and discussions?", ("results", "discussion")),
    (r"discussions? and conclu|conclusions? and discussion", ("discussion", "conclusion")),
    (r"conclu|closing remarks|summary and (?:outlook|future)|^summary$|^outlook$|^future work",
     ("conclusion",)),
    (r"related (?:work|studies|research)|literature|state[- ]of[- ]the[- ]art|prior work|"
     r"previous work|background and related", ("related_work",)),
    (r"^introduction|^background$|^motivation", ("introduction",)),
    (r"experimental (?:setup|set-up|settings?|design|protocol|configuration|details)|"
     r"experiments? (?:setup|set-up)|evaluation (?:setup|protocol|settings?|methodology)|"
     r"implementation details|^datasets?\b|^data (?:collection|description|sets?|sources?)|^data$|"
     r"study (?:area|site)|^baselines?\b|^setup$", ("experimental_setup",)),
    (r"^experiments?$|^experiments? and (?:results|evaluation)|^experimental (?:evaluation|study)$",
     ("experimental_setup", "results")),
    (r"results?|findings|evaluation|benchmark|ablation|case stud|performance (?:analysis|"
     r"comparison)", ("results",)),
    (r"discussion|implications|limitations|threats to validity", ("discussion",)),
    (r"method|materials|approach|proposed|framework|model|architecture|system (?:design|overview)|"
     r"algorithm|problem (?:formulation|statement|definition)|preliminar|^theory|formulation|design",
     ("methodology",)),
)


def classify_heading(title: str) -> list[str]:
    """Buckets a heading covers (empty for back matter or unknown headings)."""
    t = re.sub(r"\\[a-zA-Z]+\*?|[{}]", " ", title)
    t = re.sub(_NUM, "", " ".join(t.lower().split()))
    for rx, buckets in _RULES:
        if re.search(rx, t):
            return list(buckets)
    return []


def canonical(name: str) -> str:
    return LEGACY_NAMES.get(name, name)


# ------------------------------------------------------------------------- segments

@dataclass
class Segment:
    title: str
    buckets: list[str]
    text: str
    line: int = 0
    fmt: str = "tex"     # tex | md | docx
    tables: int = 0      # non-LaTeX table blocks inside the segment (docx/md)

    @property
    def primary(self) -> str | None:
        return self.buckets[0] if self.buckets else None


_SEC = re.compile(r"\\section\*?\s*(?:\[[^\]]*\])?\s*(?=\{)")
_END = re.compile(r"\\(?:appendix\b|bibliography\{|printbibliography|begin\{thebibliography\}|"
                  r"end\{document\}|begin\{IEEEbiography)")


def split_tex(tex: str) -> list[Segment]:
    clean = strip_comments(tex)
    segs: list[Segment] = []
    am = re.search(r"\\begin\{abstract\}(.*?)\\end\{abstract\}", clean, re.S)
    if am:
        segs.append(Segment("Abstract", ["abstract"], am.group(1).strip(),
                            line_of(clean, am.start())))
    end_m = _END.search(clean, am.end() if am else 0)
    stop = end_m.start() if end_m else len(clean)
    heads = []
    for m in _SEC.finditer(clean, 0, stop):
        title, close = read_braced(clean, m.end())
        heads.append((m.start(), close, title))
    for i, (start, close, title) in enumerate(heads):
        end = heads[i + 1][0] if i + 1 < len(heads) else stop
        body = clean[close:end]
        buckets = classify_heading(title)
        if buckets == ["abstract"]:  # \section*{Abstract} style
            if am:
                continue
        segs.append(Segment(" ".join(title.split()), buckets, body, line_of(clean, start)))
    return segs


_MD_HEAD = re.compile(r"^(#{1,2})\s+(.+?)\s*#*\s*$")


def split_markdown(text: str, fmt: str = "md") -> list[Segment]:
    """Split ``#``/``##`` headed text (``###`` and deeper stay inside the section)."""
    segs: list[Segment] = []
    cur: Segment | None = None
    buf: list[str] = []

    def flush():
        if cur is not None:
            cur.text = "\n".join(buf).strip()
            cur.tables = len(re.findall(r"(?m)^\|.*\|\s*\n\|[\s:|-]+\|", cur.text)) + \
                len(re.findall(r"(?m)^\[(?:docx-)?table\b", cur.text, re.I))
            segs.append(cur)

    lines = text.splitlines()
    for i, line in enumerate(lines, 1):
        m = _MD_HEAD.match(line)
        bold = re.match(r"^\*\*(Abstract)\*\*[.:]?\s*(.*)", line, re.I)
        if m or bold:
            flush()
            title = m.group(2) if m else "Abstract"
            cur = Segment(title, classify_heading(title), "", i, fmt)
            buf = [bold.group(2)] if bold and bold.group(2) else []
        elif cur is not None:
            buf.append(line)
    flush()
    return segs


def split_docx(path: str | Path) -> list[Segment]:
    """Heading 1 paragraphs start sections; lists, sub-headings and tables become markdown."""
    from docx import Document
    from docx.oxml.ns import qn

    doc = Document(str(path))
    by_el = {p._p: p for p in doc.paragraphs}
    lines: list[str] = []
    for el in doc.element.body.iterchildren():
        if el.tag == qn("w:tbl"):
            lines.append("[docx-table]")
            continue
        p = by_el.get(el)
        if p is None:
            continue
        style = (p.style.name if p.style is not None else "").lower()
        txt = p.text.strip()
        if not txt:
            lines.append("")
            continue
        if style in ("heading 1", "title") or (style.startswith("heading 1")):
            lines.append(f"# {txt}")
        elif style.startswith("heading"):
            lines.append(f"### {txt}")
        elif "list" in style:
            lines.append(f"- {txt}")
        elif re.match(r"^abstract[.:\s]", txt, re.I) and not any(
                ln.startswith("# ") for ln in lines):
            lines.append("# Abstract")
            lines.append(re.sub(r"^abstract[.:]?\s*", "", txt, flags=re.I))
        else:
            lines.append(txt)
        lines.append("")
    return split_markdown("\n".join(lines), "docx")


def split_manuscript(path: str | Path) -> list[Segment]:
    from studio_common import expand_inputs

    p = Path(path)
    suf = p.suffix.lower()
    if suf == ".docx":
        return split_docx(p)
    text = p.read_text(encoding="utf-8", errors="replace")
    if suf == ".tex":
        return split_tex(expand_inputs(text, p.parent))
    return split_markdown(text, "md")


def split_text(text: str, fmt: str = "tex") -> list[Segment]:
    return split_tex(text) if fmt == "tex" else split_markdown(text, fmt)


def bucket_sequence(segs: list[Segment]) -> list[str]:
    """Distinct buckets in order of first appearance."""
    return list(dict.fromkeys(b for s in segs for b in s.buckets))


def merge_buckets(segs: list[Segment]) -> dict[str, str]:
    out: dict[str, list[str]] = {}
    for s in segs:
        for b in s.buckets:
            out.setdefault(b, []).append(s.text)
    return {k: "\n\n".join(v) for k, v in out.items()}


# ------------------------------------------------------------------------ blueprints

FAMILY_BLUEPRINTS: dict[str, dict] = {
    "nature": {
        "order": ["abstract", "introduction", "results", "discussion", "methodology"],
        "core_section_count": {"target": [5, 6], "median": 5},
        "word_share": {"abstract": 0.03, "introduction": 0.12, "results": 0.40,
                       "discussion": 0.18, "methodology": 0.27},
        "order_family": "nature",
    },
    "ieee_elsevier": {
        "order": ["abstract", "introduction", "related_work", "methodology", "experimental_setup",
                  "results", "discussion", "conclusion"],
        "core_section_count": {"target": [6, 8], "median": 8},
        "word_share": {"abstract": 0.03, "introduction": 0.12, "related_work": 0.12,
                       "methodology": 0.25, "experimental_setup": 0.10, "results": 0.23,
                       "discussion": 0.10, "conclusion": 0.05},
        "order_family": "ieee_elsevier",
    },
    "imrad": {
        "order": ["abstract", "introduction", "methodology", "experimental_setup", "results",
                  "discussion", "conclusion"],
        "core_section_count": {"target": [6, 7], "median": 6},
        "word_share": {"abstract": 0.03, "introduction": 0.14, "methodology": 0.28,
                       "experimental_setup": 0.08, "results": 0.27, "discussion": 0.14,
                       "conclusion": 0.06},
        "order_family": "imrad",
    },
}
PRESET_FAMILY = {"nature": "nature", "ieee": "ieee_elsevier", "elsevier": "ieee_elsevier",
                 "acm": "ieee_elsevier", "springer": "ieee_elsevier", "wiley": "ieee_elsevier",
                 "asce": "imrad"}


def family_blueprint(family: str) -> dict:
    bp = FAMILY_BLUEPRINTS[family]
    return {**bp, "core_sections": list(bp["order"]), "frequency": {s: 1.0 for s in bp["order"]},
            "word_share_range": {}, "n_papers": 0, "source": f"prior:{family}"}


def order_family(order: list[str]) -> str:
    pos = {s: i for i, s in enumerate(order)}
    if "methodology" in pos and "results" in pos and pos["methodology"] > pos["results"]:
        return "nature"
    if "related_work" in pos or ("experimental_setup" in pos and "conclusion" in pos):
        return "ieee_elsevier"
    return "imrad"


def _q(values: list[float], q: float) -> float:
    if not values:
        return 0.0
    v = sorted(values)
    return float(v[min(len(v) - 1, int(round(q * (len(v) - 1))))])


def compute_blueprint(papers: list[list[tuple[str, int]]], fallback: str = "ieee_elsevier",
                      min_papers: int = 5, core_threshold: float = 0.5) -> dict:
    """``papers``: per paper, ordered (bucket, words) pairs. Returns a section blueprint.

    Core sections are buckets present in >= ``core_threshold`` of papers, ordered by their
    median relative position. With fewer than ``min_papers`` usable papers the family prior is
    returned (marked ``source: prior:...``).
    """
    usable = [p for p in papers if len({b for b, _ in p}) >= 3]
    if len(usable) < min_papers:
        bp = family_blueprint(fallback)
        bp["n_papers"] = len(usable)
        return bp
    counts: dict[str, int] = {}
    positions: dict[str, list[float]] = {}
    shares: dict[str, list[float]] = {}
    per_paper_core: list[int] = []
    for paper in usable:
        words: dict[str, int] = {}
        for b, w in paper:
            words[b] = words.get(b, 0) + w
        seq = list(dict.fromkeys(b for b, _ in paper))
        total = max(1, sum(words.values()))
        for i, b in enumerate(seq):
            counts[b] = counts.get(b, 0) + 1
            positions.setdefault(b, []).append(i / max(1, len(seq) - 1))
            shares.setdefault(b, []).append(words.get(b, 0) / total)
        per_paper_core.append(len(seq))
    n = len(usable)
    freq = {b: round(c / n, 3) for b, c in counts.items()}
    core = [b for b in counts if freq[b] >= core_threshold]
    core.sort(key=lambda b: (b != "abstract", statistics.median(positions[b])))
    share = {b: round(statistics.median(shares[b]), 4) for b in core}
    norm = sum(share.values()) or 1.0
    lo = int(_q(per_paper_core, 0.1))
    hi = int(_q(per_paper_core, 0.9))
    return {
        "order": core, "core_sections": core, "order_family": order_family(core),
        "core_section_count": {"target": [max(1, min(lo, len(core))), max(hi, len(core))],
                               "median": int(statistics.median(per_paper_core)),
                               "p10": lo, "p90": hi},
        "word_share": {b: round(v / norm, 4) for b, v in share.items()},
        "word_share_range": {b: [round(_q(shares[b], 0.1), 4), round(_q(shares[b], 0.9), 4)]
                             for b in core},
        "frequency": {b: freq[b] for b in sorted(freq, key=lambda x: -freq[x])},
        "n_papers": n, "source": "measured",
    }


def load_blueprint(venue: str | None) -> dict:
    """Blueprint for a preset key (ieee, nature, ...), family name or a profiled ISSN."""
    v = (venue or "ieee").strip().lower()
    if v in FAMILY_BLUEPRINTS:
        return family_blueprint(v)
    if v in PRESET_FAMILY:
        return family_blueprint(PRESET_FAMILY[v])
    if re.match(r"^\d{4}-?\d{3}[\dx]$", v):
        issn = (v if "-" in v else f"{v[:4]}-{v[4:]}").upper()
        prof = read_json(JOURNAL_PRESETS / f"{issn}.json")
        if prof and prof.get("section_blueprint"):
            return prof["section_blueprint"]
        if prof:
            from journal_presets import publisher_key

            return family_blueprint(PRESET_FAMILY[publisher_key(prof.get("publisher", ""))])
        raise KeyError(f"no section blueprint for ISSN {issn}; run "
                       f"`cli.py harvest-sections {issn}` first")
    raise KeyError(f"unknown venue {venue!r}; use an ISSN, {sorted(PRESET_FAMILY)} or "
                   f"{sorted(FAMILY_BLUEPRINTS)}")

