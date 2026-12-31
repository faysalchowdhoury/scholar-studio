#!/usr/bin/env python3
"""Word count, limits, and compliance scan for Nature Portfolio manuscripts
(npj journals, Nature-branded journals, Nature Communications, Communications Medicine,
Scientific Reports).

Usage:
  python nature_count.py manuscript.docx --text-limit 5000 --abstract-limit 150 \
      [--display-limit 10] [--ref-limit 70] [--title-max-words 15] [--legend-max 350] \
      [--methods-limit 3000] [--structured-abstract] [--pls-limit 120] [--json]

Main text = Introduction + Results + Discussion (+ Conclusions), the Nature definition.
Abstract, Methods, references, figure legends, and end statements are not counted.
Reads .docx with tracked changes ACCEPTED (insertions counted, deletions ignored),
or .md/.txt. Also checks: title length, references or subheadings in the abstract,
plain language summary length (Communications Medicine), each figure legend's length,
Methods placement and length, numbered vs author-date references, Word footnotes
(Nature journals don't use footnotes), and the required end statements.
Section detection relies on standard headings; check the "sections found" line.
"""
import argparse
import json
import re
import sys
import zipfile
from pathlib import Path

W = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"

HEADINGS = [
    ("keywords", r"key\s*words?"),
    ("statement", r"(research\s+)?highlights|relevance\s+statement|plain\s+language\s+summary"),
    ("abstract", r"(structured\s+)?abstract"),
    ("introduction", r"(introduction|background|theoretical\s+background|literature\s+review|theory(\s+and\s+hypotheses)?|prior\s+research)"),
    ("methods", r"((online\s+)?methods?|statistics\s+and\s+reproducibility|data|data\s+and\s+methods?|data,\s+measures,?\s+and\s+methods?|measures|analytic\s+(strategy|approach)|research\s+design\s+and\s+methods|materials\s+and\s+methods|design\s+and\s+methods|the\s+present\s+study)"),
    ("results", r"(results?|findings)"),
    ("discussion", r"(discussion|discussion\s+and\s+(implications|conclusions?)|general\s+discussion|conclusion\s+and\s+discussion)"),
    ("implications", r"(implications|policy\s+implications|practice\s+implications|implications\s+for\s+(policy|practice|research)(\s+and\s+(policy|practice|research))?)"),
    ("limitations", r"(strengths\s+and\s+)?limitations?"),
    ("conclusions", r"conclusions?"),
    ("backmatter", r"(funding|conflicts?\s+of\s+interest|competing\s+(financial\s+)?interests?|data\s+availability(\s+statement)?|"
                   r"code\s+availability(\s+statement)?|acknowledge?ments?|author\s+notes|author\s+contributions?(\s+statement)?|"
                   r"article\s+information|declarations?|ethics(\s+statement)?|additional\s+information|reporting\s+summary|"
                   r"inclusion\s+(and|&)\s+ethics)"),
    ("notes", r"(notes|endnotes|footnotes)"),
    ("references", r"(references|bibliography|literature\s+cited|works\s+cited)"),
    ("appendix", r"(appendix(\s+[a-z0-9]+)?(\s*[.:].*)?|appendices)"),
    ("legends", r"(figure\s+legends?|figures?|figure\s+captions?|table\s+titles\s+and\s+figure\s+captions|figure\s+titles?(\s+and\s+legends)?)"),
    ("tables", r"tables?(\s*/\s*figures)?"),
    ("supplement", r"(supplement(ary|al)?(\s+(material|materials|online\s+content|appendix))?(\s*\d+)?|online\s+supplement|online\s+appendix)"),
]
MAIN = ["introduction", "results", "discussion", "implications", "limitations", "conclusions"]
END_STATEMENTS = [("Data availability", r"data\s+availability"), ("Competing interests", r"competing\s+(financial\s+)?interests?|conflicts?\s+of\s+interest"),
                  ("Author contributions", r"author\s+contributions?")]
ABS_SUB = ["background and objectives", "research design and methods", "results", "discussion and implications",
           "objectives", "objective", "methods", "discussion", "background", "conclusions", "conclusion"]
TABLE_WORDS = [0]
LEGENDS = []  # one list of paragraphs per figure legend
PARTS = ("text", "abstract", "notes", "refs", "appendix", "tables")


def words(t):
    return len(t.split())


def norm(t):
    return re.sub(r"\s+", " ", t.replace("\u00a0", " ")).strip()


def classify(line):
    t = norm(line).strip("#*_ ").rstrip(":").strip()
    if not t or len(t) > 90:
        return None, t
    for name, pat in HEADINGS:
        if re.fullmatch(pat, t, flags=re.IGNORECASE):
            return name, t
    return None, t


def para_text(p):
    out = []
    for el in p.iter():
        if el.tag == W + "t":
            # skip text inside moved-from or deleted containers
            anc = el.getparent()
            bad = False
            while anc is not None and anc is not p:
                if anc.tag in (W + "del", W + "moveFrom"):
                    bad = True
                    break
                anc = anc.getparent()
            if not bad and el.text:
                out.append(el.text)
        elif el.tag in (W + "tab",):
            out.append(" ")
    return "".join(out)


def read_docx(path):
    from lxml import etree
    with zipfile.ZipFile(path) as z:
        root = etree.fromstring(z.read("word/document.xml"))
    body = root.find(W + "body")
    items = []  # ("p", text) or ("tbl", n_words)

    def walk(node):
        for ch in node:
            if ch.tag == W + "p":
                items.append(("p", para_text(ch)))
            elif ch.tag == W + "tbl":
                items.append(("tbl", sum(words(para_text(p)) for p in ch.iter(W + "p"))))
            elif ch.tag == W + "sdt":
                c = ch.find(W + "sdtContent")
                if c is not None:
                    walk(c)
    walk(body)
    return items


def read_text(path):
    items, in_tbl = [], False
    for line in Path(path).read_text(encoding="utf-8", errors="replace").splitlines():
        if line.strip().startswith("|"):
            if not in_tbl:
                items.append(("tbl", 0))
            in_tbl = True
            continue
        in_tbl = False
        items.append(("p", line))
    return items


def by_len(section):
    return len(section[1])


def split(items):
    title, sections, cur = None, [["front", []]], "front"
    abs_seen, n_tbl_main = set(), 0
    for kind, val in items:
        if kind == "tbl":
            if cur not in ("supplement",):
                n_tbl_main += 1
                TABLE_WORDS[0] += val
            if cur == "references":
                cur = "displays"
                sections.append(["displays", []])
            continue
        text = norm(val)
        if not text:
            continue
        name, clean = classify(text)
        low = clean.lower()
        if title is None and name is None and cur == "front":
            title = clean
            continue
        # inline "Keywords: a; b; c" line: record it, then the next lines belong to no section
        # until a real heading appears (keeps them out of the abstract count)
        if re.match(r"^key\s*words?\s*:", low):
            sections.append(["keywords", [re.sub(r"^key\s*words?\s*:\s*", "", text, flags=re.I)]])
            cur = "between"
            sections.append(["between", []])
            continue
        if re.match(r"^((research )?highlights|relevance statement)\s*:", low):
            sections.append(["statement", [re.sub(r"^[^:]+:\s*", "", text)]])
            cur = "statement"
            continue
        # abstract subheadings stay inside the abstract the first time they appear
        if cur == "abstract" and low in ABS_SUB and low not in abs_seen and name not in ("keywords", "statement", "introduction"):
            abs_seen.add(low)
            continue
        if cur == "abstract" and re.match(r"^[A-Za-z][A-Za-z ,()]{0,45}:\s", text):
            sections[-1][1].append(re.sub(r"^[^:]+:\s*", "", text))
            continue
        # captions or supplement items end the reference list
        if cur == "references" and re.match(r"^(e?table|e?figure|fig\.|supplementary (table|figure))\s*\d", low):
            cur = "displays"
            sections.append(["displays", []])
        if re.match(r"^(fig\.?|figure)\s*\d+\s*[.:|\u2014\u2013-]", low) and cur not in ("supplement",):
            LEGENDS.append([text])
            if cur not in ("legends", "displays"):
                cur = "displays"
                sections.append(["displays", []])
            sections[-1][1].append(text)
            continue
        if cur in ("legends", "displays") and LEGENDS and not name and not re.match(r"^(e?table)\s*\d", low):
            LEGENDS[-1].append(text)
        if name:
            cur = name
            sections.append([name, []])
            continue
        if cur == "keywords":
            # a Keywords heading holds one line of keywords; anything after it is unsectioned
            if by_len(sections[-1]) >= 1:
                cur = "between"
                sections.append(["between", []])
        sections[-1][1].append(text)
    # No Introduction heading (common in drafts): treat long paragraphs before Methods
    # that sit outside the abstract and keywords as the Introduction.
    names = [n for n, _ in sections]
    if "introduction" not in names and "methods" in names:
        mi = names.index("methods")
        for i in range(mi):
            n, lines = sections[i]
            if n in ("front", "between"):
                move = [l for l in lines if words(l) >= 40]
                if move:
                    sections[i] = [n, [l for l in lines if words(l) < 40]]
                    sections.insert(i + 1, ["introduction", move])
                    break
    return title, sections, n_tbl_main


def word_notes(path):
    """Words in Word's own footnotes and endnotes (not separators)."""
    if Path(path).suffix.lower() != ".docx":
        return 0, 0
    from lxml import etree
    n_notes, n_words = 0, 0
    with zipfile.ZipFile(path) as z:
        for part in ("word/footnotes.xml", "word/endnotes.xml"):
            if part not in z.namelist():
                continue
            root = etree.fromstring(z.read(part))
            for f in root:
                if f.get(W + "type") in ("separator", "continuationSeparator", "continuationNotice"):
                    continue
                n_notes += 1
                n_words += words(" ".join(para_text(p) for p in f.iter(W + "p")))
    return n_notes, n_words


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("path")
    ap.add_argument("--text-limit", type=int, help="main text (Introduction to Discussion)")
    ap.add_argument("--abstract-limit", type=int)
    ap.add_argument("--structured-abstract", action="store_true", help="Communications Medicine: Background/Methods/Results/Conclusions")
    ap.add_argument("--pls-limit", type=int, help="plain language summary (Communications Medicine: about 120)")
    ap.add_argument("--display-limit", type=int)
    ap.add_argument("--ref-limit", type=int)
    ap.add_argument("--title-max-words", type=int)
    ap.add_argument("--legend-max", type=int, help="words per figure legend (Scientific Reports, npj: 350)")
    ap.add_argument("--methods-limit", type=int, help="Methods words (Scientific Reports recommends 1,500; Nature Mental Health 3,000)")
    ap.add_argument("--code", action="store_true", help="custom code is central to the claims: require a Code availability statement")
    ap.add_argument("--authors", default="", help="semicolon-separated surnames to flag (double-anonymized submission)")
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args()

    p = Path(a.path)
    if not p.exists():
        sys.exit(f"File not found: {p}")
    if p.suffix.lower() == ".docx":
        items = read_docx(p)
    elif p.suffix.lower() in (".md", ".txt"):
        items = read_text(p)
    else:
        sys.exit("Use .docx, .md, or .txt (extract PDFs with pdftotext first).")

    title, sections, n_tbl = split(items)
    by = {}
    for n, lines in sections:
        by.setdefault(n, []).extend(lines)
    sw = {n: sum(words(l) for l in ls) for n, ls in by.items()}
    main_w = sum(sw.get(s, 0) for s in MAIN)
    abs_lines = by.get("abstract", [])
    abs_w = sw.get("abstract", 0)
    pls = [l for n, ls in sections if n == "statement" for l in ls]
    pls_w = sum(words(l) for l in pls)
    meth_w = sw.get("methods", 0)
    raw_refs = [l for l in by.get("references", []) if l.strip()]
    numbered = [l for l in raw_refs if re.match(r"^\s*\[?\d{1,3}[.)\]]?\s+\S", l)]
    yearish = [l for l in raw_refs if re.search(r"(\((19|20)\d\d[a-z]?\)|\b(19|20)\d\d[a-z]?\.)", l)]
    ref_lines = numbered if numbered else raw_refs
    n_refs = len(ref_lines)

    all_text = "\n".join(norm(v) for k, v in items if k == "p")
    pre_supp = re.split(r"\nSupplementary (Information|Material)", all_text)[0]
    cap_tables = set(re.findall(r"^Table\s+(\d+)\b", pre_supp, flags=re.M | re.I))
    figs = set(re.findall(r"^(?:Figure|Fig\.?)\s*(\d+)\b", pre_supp, flags=re.M | re.I))
    n_t = max(len(cap_tables), n_tbl)
    n_f = len(figs)

    def st(c, lim):
        return "-" if lim is None else ("OK" if c <= lim else f"OVER by {c - lim}")

    rows = [("Main text (Intro to Discussion)", main_w, a.text_limit), ("Abstract", abs_w, a.abstract_limit),
            ("Display items (tables + figures)", n_t + n_f, a.display_limit), ("References", n_refs, a.ref_limit),
            ("Methods", meth_w, a.methods_limit), ("Title (words)", words(title or ""), a.title_max_words)]
    if a.pls_limit or pls:
        rows.append(("Plain language summary", pls_w, a.pls_limit))

    warn = []
    miss = [s for s in ["results", "discussion", "methods"] if s not in by]
    if miss:
        warn.append("Sections not detected: " + ", ".join(miss) + " (check headings; Nature journals use Results, Discussion, Methods)")
    if "abstract" not in by:
        warn.append("No Abstract heading found.")
    if title and re.search(r"[:;?!]", title):
        warn.append("The title has punctuation (colon, semicolon, or question mark); npj journals and Nature Communications ask for titles without punctuation.")
    abs_txt = " ".join(abs_lines)
    if re.search(r"\[\d+(?:[,\u2013-]\d+)*\]|\(\w[^()]*,? (19|20)\d\d\)", abs_txt):
        warn.append("The abstract appears to cite references; Nature Portfolio abstracts are unreferenced.")
    if not a.structured_abstract and re.search(r"\b(Background|Objectives?|Methods|Results|Conclusions?)\s*:", abs_txt):
        warn.append("The abstract has subheadings; npj, Nature-branded journals, Nature Communications, and Scientific Reports want one unstructured paragraph.")
    if a.structured_abstract:
        have = [h for h in ("Background", "Methods", "Results", "Conclusions") if re.search(r"\b" + h + r"\b", " ".join(abs_lines) + " " + all_text[:4000])]
        if len(have) < 4:
            warn.append("Communications Medicine wants abstract headings Background, Methods, Results, Conclusions; found: " + (", ".join(have) or "none") + ".")
        if not pls:
            warn.append("No 'Plain language summary' found (Communications Medicine requires one right after the abstract).")
    if a.legend_max:
        for lg in LEGENDS:
            n = sum(words(x) for x in lg)
            if n > a.legend_max:
                warn.append(f"Figure legend \"{lg[0][:40]}...\" is {n} words; limit {a.legend_max}.")
    # Methods should follow the Discussion
    order = [n for n, _ in sections]
    if "methods" in order and "discussion" in order and order.index("methods") < order.index("discussion"):
        warn.append("Methods comes before the Discussion. Nature Portfolio research papers put Methods after the Discussion (Scientific Reports allows reordering).")
    if raw_refs and not numbered and yearish:
        warn.append(f"References look author-date ({len(yearish)} entries). Nature Portfolio uses numbered references in order of citation.")
    wn_count, wn_words = word_notes(p)
    if wn_count:
        warn.append(f"{wn_count} Word footnote/endnote(s) found. Nature Portfolio journals don't use footnotes; move the content into the text or Methods.")
    need = END_STATEMENTS + ([("Code availability", r"code\s+availability")] if a.code else [])
    for lab, pat in need:
        if not re.search(r"(^|\n)\s*(" + pat + r")\b", all_text, flags=re.I | re.M):
            warn.append(f"No '{lab}' statement found.")
    for name in [n.strip() for n in a.authors.split(";") if n.strip()]:
        c = len(re.findall(r"\b" + re.escape(name) + r"\b", all_text))
        if c:
            warn.append(f"Author name '{name}' appears {c} time(s) (matters only if you chose double-anonymized review).")
    if sw.get("front", 0) > 0:
        warn.append(f"{sw['front']} words before the first heading treated as title page (not counted).")

    res = {"title": title, "rows": [{"item": r[0], "count": r[1], "limit": r[2], "status": st(r[1], r[2])} for r in rows],
           "tables": n_t, "figures": n_f, "legend_words": [sum(words(x) for x in lg) for lg in LEGENDS],
           "by_section": {s: sw[s] for s in MAIN if s in sw}, "methods": meth_w,
           "sections_found": [n for n, _ in sections if n not in ("front",)], "warnings": warn}
    if a.json:
        print(json.dumps(res, indent=2))
        return
    print(f"Title: {title}\n")
    print(f"{'Item':40} {'Count':>7} {'Limit':>7}  Status")
    print("-" * 70)
    for r in res["rows"]:
        print(f"{r['item']:40} {r['count']:>7} {('-' if r['limit'] is None else r['limit']):>7}  {r['status']}")
    print(f"  (tables: {n_t}, figures: {n_f}; figure legends: {', '.join(map(str, res['legend_words'])) or 'none found'} words)\n")
    print("Main text by section:")
    for s_, w in res["by_section"].items():
        print(f"  {s_:13} {w:>6}  ({100 * w / main_w if main_w else 0:4.1f}%)")
    seen = []
    for n in res["sections_found"]:
        if not seen or seen[-1] != n:
            seen.append(n)
    print("\nSections found: " + " > ".join(seen))
    if warn:
        print("\nWarnings:")
        for w in warn:
            print("  - " + w)


if __name__ == "__main__":
    main()
