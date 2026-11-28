"""Publisher layout presets plus dynamic per-ISSN presets distilled by the harvester.

Numbers follow each publisher's author guidelines as of 2026 but journals override them; the
``guidelines`` URL of every preset should be checked before submission. Dynamic presets
(``presets/journals/{issn}.json``) inherit the publisher preset and replace caption norms,
section order, citation style and abstract/keyword norms with values measured on that journal.

``render_skeleton`` writes a portrait-only manuscript skeleton with the author/affiliation block
placed below the title in the class's own macros, so wide tables stay in ``table*``/``tabularx``
inside the page margins instead of rotating to landscape.
"""

from __future__ import annotations

import re
from dataclasses import asdict, dataclass, field, replace
from pathlib import Path

from section_architecture import TITLES, canonical
from studio_common import JOURNAL_PRESETS, PRESETS, read_json

MM = 1 / 25.4


@dataclass(frozen=True)
class Preset:
    key: str
    name: str
    publisher: str
    documentclass: str
    class_options: str
    bib_style: str
    single_col_in: float
    double_col_in: float
    two_column: bool
    abstract_max_words: int
    title_max_chars: int
    keywords: tuple[int, int]
    caption_words: dict = field(default_factory=lambda: {"figure": (15, 35), "table": (8, 20)})
    citation_style: str = "numeric-bracket"
    sections: tuple[str, ...] = ("introduction", "related_work", "methodology",
                                 "experimental_setup", "results",
                                 "discussion", "conclusion")
    highlights: bool = False
    graphical_abstract_px: tuple[int, int] | None = None   # (width, height)
    biographies: bool = False
    max_package_mb: int = 40
    guidelines: str = ""
    issn: str = ""

    def to_dict(self) -> dict:
        return asdict(self)


PRESETS_BY_KEY: dict[str, Preset] = {
    "elsevier": Preset(
        "elsevier", "Elsevier (elsarticle)", "Elsevier", "elsarticle", "preprint,12pt,authoryear",
        "elsarticle-harv", 90 * MM, 190 * MM, False, 250, 200, (3, 7), highlights=True,
        graphical_abstract_px=(1328, 531), citation_style="author-year",
        guidelines="https://www.elsevier.com/researcher/author/policies-and-guidelines/"
                   "latex-instructions"),
    "ieee": Preset(
        "ieee", "IEEE Transactions (IEEEtran)", "IEEE", "IEEEtran", "journal", "IEEEtran",
        3.5, 7.16, True, 250, 200, (3, 10), biographies=True,
        guidelines="https://journals.ieeeauthorcenter.ieee.org/"),
    "nature": Preset(
        "nature", "Nature Portfolio - Scientific Reports", "Springer Nature", "article",
        "11pt", "naturemag", 89 * MM, 183 * MM, False, 200, 120, (0, 10),
        citation_style="numeric-superscript",
        sections=("introduction", "results", "discussion", "methodology"),
        guidelines="https://www.nature.com/srep/author-instructions/submission-guidelines"),
    "acm": Preset(
        "acm", "ACM (acmart sigconf/acmsmall)", "ACM", "acmart", "sigconf", "ACM-Reference-Format",
        3.33, 7.0, True, 250, 200, (3, 10),
        guidelines="https://www.acm.org/publications/authors/submissions"),
    "springer": Preset(
        "springer", "Springer Nature (sn-jnl)", "Springer Nature", "sn-jnl", "pdflatex,sn-mathphys-num",
        "sn-mathphys-num", 84 * MM, 174 * MM, False, 250, 200, (4, 6),
        guidelines="https://www.springernature.com/gp/authors/campaigns/latex-author-support"),
    "wiley": Preset(
        "wiley", "Wiley (WileyNJD v5)", "Wiley", "WileyNJDv5", "AMS,Times1COL", "wileyNJD-AMS",
        80 * MM, 180 * MM, False, 250, 200, (3, 6),
        guidelines="https://authorservices.wiley.com/author-resources/Journal-Authors/Prepare/"
                   "manuscript-preparation-guidelines.html/index.html"),
    "asce": Preset(
        "asce", "ASCE Journals (ascelike-new)", "ASCE", "ascelike-new",
        "Journal,letterpaper,InsideFigs,NoLineNumbers", "ascelike-new", 3.5, 6.5, False, 175, 200,
        (3, 8), citation_style="author-year",
        sections=("introduction", "methodology", "experimental_setup", "results", "discussion",
                  "conclusion"),
        guidelines="https://ascelibrary.org/doi/book/10.1061/9780784479018"),
}
PUBLISHER_ALIASES = {"elsevier": "elsevier", "ieee": "ieee", "institute of electrical": "ieee",
                     "springer": "springer", "nature": "nature", "wiley": "wiley",
                     "association for computing": "acm", "acm": "acm",
                     "american society of civil": "asce", "asce": "asce"}
ISSN_RE = re.compile(r"^\d{4}-?\d{3}[\dXx]$")


def publisher_key(publisher: str) -> str:
    p = publisher.lower()
    for alias, key in PUBLISHER_ALIASES.items():
        if alias in p:
            return key
    return "elsevier"


def dynamic_preset(profile: dict) -> Preset:
    base = PRESETS_BY_KEY[publisher_key(profile.get("publisher", ""))]
    caps = profile.get("caption_limits", {})
    abstract = profile.get("abstract_words", {})
    kw = profile.get("keywords", {})
    upd = {"key": profile["issn"], "issn": profile["issn"], "name": profile.get("journal", base.name),
           "publisher": profile.get("publisher") or base.publisher}
    if caps:
        upd["caption_words"] = {k: tuple(v) for k, v in caps.items()}
    bp = profile.get("section_blueprint") or {}
    if bp.get("source") == "measured" and bp.get("order"):
        upd["sections"] = tuple(s for s in bp["order"] if s != "abstract")
    elif profile.get("section_structure"):
        upd["sections"] = tuple(canonical(s) for s in profile["section_structure"])
    if profile.get("citation_style") not in (None, "unknown"):
        upd["citation_style"] = profile["citation_style"]
    if abstract.get("n", 0) >= 5:
        upd["abstract_max_words"] = int(max(100, abstract["p90"]))
    if kw.get("n", 0) >= 5 and kw.get("p90"):
        upd["keywords"] = (max(1, int(kw["p10"])), int(kw["p90"]))
    return replace(base, **upd)


def get_preset(key_or_issn: str) -> Preset:
    k = key_or_issn.strip().lower()
    if k in PRESETS_BY_KEY:
        return PRESETS_BY_KEY[k]
    if ISSN_RE.match(k):
        issn = k.upper() if "-" in k else f"{k[:4]}-{k[4:]}".upper()
        prof = read_json(JOURNAL_PRESETS / f"{issn}.json")
        if prof:
            return dynamic_preset(prof)
        raise KeyError(f"no profile for ISSN {issn}; run `cli.py profile-journal {issn}` first")
    raise KeyError(f"unknown preset {key_or_issn!r}; choose from {sorted(PRESETS_BY_KEY)} or an "
                   "ISSN")


def list_presets() -> list[str]:
    dyn = sorted(p.stem for p in JOURNAL_PRESETS.glob("*.json")) if JOURNAL_PRESETS.exists() else []
    return sorted(PRESETS_BY_KEY) + dyn


# ------------------------------------------------------------------------- skeletons

def load_authors(path: str | Path | None = None) -> dict:
    return read_json(path or PRESETS / "authors.json", {"authors": [], "affiliations": []})


def _author_block(p: Preset, a: dict) -> str:
    authors, affs = a.get("authors", []), a.get("affiliations", [])
    if p.documentclass == "IEEEtran":
        names = ", ".join(x["name"] for x in authors[:-1]) + (", and " if len(authors) > 1
                                                              else "") + authors[-1]["name"]
        thanks = " ".join(f"{x['name']} is with {affs[x['affil'][0] - 1]}." for x in authors)
        return f"\\author{{{names}%\n\\thanks{{{thanks}}}}}"
    if p.documentclass == "elsarticle":
        lines = []
        for x in authors:
            mark = ",".join(str(i) for i in x["affil"])
            lines.append(f"\\author[{mark}]{{{x['name']}}}" + ("\\corref{cor1}" if
                                                                  x.get("corresponding") else ""))
        lines += [f"\\affiliation[{i}]{{organization={{{af}}}}}" for i, af in enumerate(affs, 1)]
        if any(x.get("corresponding") for x in authors):
            lines.append("\\cortext[cor1]{Corresponding author}")
        return "\n".join(lines)
    if p.documentclass == "acmart":
        return "\n".join(f"\\author{{{x['name']}}}\n\\affiliation{{\\institution{{"
                         f"{affs[x['affil'][0] - 1]}}}}}" for x in authors)
    # article / sn-jnl / Wiley / ASCE: authblk-style block centred below the title
    lines = [f"\\author[{','.join(str(i) for i in x['affil'])}{',*' if x.get('corresponding') else ''}]"
             f"{{{x['name']}}}" for x in authors]
    lines += [f"\\affil[{i}]{{{af}}}" for i, af in enumerate(affs, 1)]
    return "\n".join(lines)


def render_skeleton(preset: Preset | str, title: str, authors: dict | None = None,
                    out: str | Path | None = None) -> str:
    p = get_preset(preset) if isinstance(preset, str) else preset
    a = authors or load_authors()
    if not a.get("authors"):
        a = {"authors": [{"name": "Author Name", "affil": [1], "corresponding": True}],
             "affiliations": ["Department, Institution, City, Country"]}
    uses_authblk = p.documentclass not in ("IEEEtran", "elsarticle", "acmart")
    pkgs = ["graphicx", "booktabs", "threeparttable", "tabularx", "colortbl", "placeins",
            "amsmath", "siunitx"]
    if uses_authblk:
        pkgs.append("authblk")
    sec_titles = {**TITLES, "methodology": "Methods" if p.key == "nature" else "Methodology"}
    font = "\\usepackage{newtxtext,newtxmath}\n" if p.documentclass in ("article",) else ""
    head = [f"\\documentclass[{p.class_options}]{{{p.documentclass}}}",
            "\\usepackage[table]{xcolor}", f"\\usepackage{{{','.join(pkgs)}}}", font.strip(),
            f"% preset: {p.name} | single column {p.single_col_in:.2f} in | double "
            f"{p.double_col_in:.2f} in | abstract <= {p.abstract_max_words} words | keywords "
            f"{p.keywords[0]}-{p.keywords[1]}", f"% guidelines: {p.guidelines}"]
    kw = "\\begin{keyword}\nkeyword one \\sep keyword two \\sep keyword three\n\\end{keyword}" \
        if p.documentclass == "elsarticle" else (
            "\\begin{IEEEkeywords}\nkeyword one, keyword two, keyword three\n\\end{IEEEkeywords}"
            if p.documentclass == "IEEEtran" else "\\noindent\\textbf{Keywords:} keyword one; "
            "keyword two; keyword three")
    abstract = "\\begin{abstract}\nAbstract text.\n\\end{abstract}"
    if p.documentclass == "elsarticle":
        front = ["\\begin{document}", "\\begin{frontmatter}", f"\\title{{{title}}}",
                 _author_block(p, a), abstract, kw, "\\end{frontmatter}"]
    elif p.documentclass == "IEEEtran":
        front = ["\\begin{document}", f"\\title{{{title}}}", _author_block(p, a), "\\maketitle",
                 abstract, kw]
    elif p.documentclass == "acmart":
        front = ["\\begin{document}", f"\\title{{{title}}}", _author_block(p, a), abstract,
                 "\\maketitle"]
    else:
        front = [f"\\title{{{title}}}", _author_block(p, a), "\\date{}", "\\begin{document}",
                 "\\maketitle", abstract, kw]
    body = []
    for s in (canonical(x) for x in p.sections):
        body += [f"\\section{{{sec_titles.get(s, s.replace('_', ' ').title())}}}",
                 f"\\label{{sec:{s}}}", "", "\\FloatBarrier", ""]
    tail = [f"\\bibliographystyle{{{p.bib_style}}}", "\\bibliography{refs}"]
    if p.biographies:
        tail += ["\\begin{IEEEbiographynophoto}{Author Name}", "Biography.",
                 "\\end{IEEEbiographynophoto}"]
    tail.append("\\end{document}")
    tex = "\n".join([*filter(None, head), *front, "", *body, *tail]) + "\n"
    if out:
        Path(out).write_text(tex, encoding="utf-8")
    return tex
