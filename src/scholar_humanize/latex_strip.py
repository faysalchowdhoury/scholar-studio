"""LaTeX- and Markdown-aware prose extraction.

Every removal replaces the matched span with the same number of newlines it
contained, so line numbers in the stripped text map 1:1 onto the original file.
"""

from __future__ import annotations

import re
from pathlib import Path

from .common import Sentence, split_sentences

# Environments whose bodies are never prose.
NON_PROSE_ENVS = (
    "equation", "equation*", "align", "align*", "gather", "gather*", "multline", "multline*",
    "eqnarray", "eqnarray*", "displaymath", "math", "figure", "figure*", "table", "table*",
    "tabular", "tabular*", "tabularx", "longtable", "verbatim", "lstlisting", "minted",
    "algorithm", "algorithmic", "tikzpicture", "thebibliography", "comment",
)

SECTION_NAMES = {
    "abstract": "Abstract", "introduction": "Introduction", "background": "Introduction",
    "related work": "Related Work", "method": "Methods", "methods": "Methods",
    "materials and methods": "Methods", "methodology": "Methods", "experiments": "Results",
    "results": "Results", "evaluation": "Results", "discussion": "Discussion",
    "conclusion": "Conclusion", "conclusions": "Conclusion", "limitations": "Discussion",
}


def _blank(match: re.Match) -> str:
    return "\n" * match.group(0).count("\n")


def _keep_arg(match: re.Match) -> str:
    return match.group(1)


def detect_format(path: str | Path) -> str:
    suffix = Path(path).suffix.lower()
    if suffix in {".tex", ".latex", ".ltx"}:
        return "tex"
    if suffix in {".md", ".markdown", ".rmd", ".qmd"}:
        return "md"
    return "txt"


def strip_latex(text: str) -> str:
    # Comments (unescaped %), keeping the newline.
    text = re.sub(r"(?<!\\)%[^\n]*", "", text)
    # Preamble: everything before \begin{document}.
    text = re.sub(r"\A.*?(?=\\begin\{document\})", _blank, text, flags=re.S)
    text = re.sub(r"\\end\{document\}.*\Z", _blank, text, flags=re.S)
    # Non-prose commands whose arguments must not leak into the text.
    text = re.sub(
        r"\\(?:documentclass|usepackage|bibliography|bibliographystyle|includegraphics|input|"
        r"include|newcommand|renewcommand|setlength|vspace|hspace|author|date|affiliation|"
        r"keywords|title|thanks|caption|maketitle)(?![a-zA-Z])\*?(?:\[[^\]]*\])?"
        r"(?:\{[^{}]*\})*",
        _blank, text)
    for env in NON_PROSE_ENVS:
        e = re.escape(env)
        text = re.sub(rf"\\begin\{{{e}\}}.*?\\end\{{{e}\}}", _blank, text, flags=re.S)
    text = re.sub(r"\$\$.*?\$\$", _blank, text, flags=re.S)
    text = re.sub(r"\\\[.*?\\\]", _blank, text, flags=re.S)
    text = re.sub(r"\\\(.*?\\\)", _blank, text, flags=re.S)
    text = re.sub(r"(?<!\\)\$(?:\\\$|[^$])+?(?<!\\)\$", _blank, text, flags=re.S)
    # Citations, references, labels, URLs: removed entirely.
    text = re.sub(
        r"~?\\(?:[a-zA-Z]*cite[a-zA-Z]*\*?|ref|eqref|autoref|cref|Cref|pageref|label|url|"
        r"footnotemark|nocite)(?:\[[^\]]*\]){0,2}\{[^}]*\}",
        "",
        text,
    )
    text = re.sub(r"\\footnote\{([^{}]*)\}", "", text)
    # Headings become blank lines (they are not sentences).
    text = re.sub(r"\\(?:part|chapter|section|subsection|subsubsection|paragraph)\*?\{[^}]*\}",
                  "", text)
    text = re.sub(r"\\(?:begin|end)\{[^}]*\}(?:\[[^\]]*\])?(?:\{[^}]*\})?", "", text)
    # Formatting macros: keep the argument.
    for _ in range(3):
        text = re.sub(
            r"\\(?:textbf|textit|emph|underline|textsc|texttt|textrm|textsf|mbox|text|"
            r"mathrm|hl|textcolor\{[^}]*\})\{([^{}]*)\}",
            _keep_arg,
            text,
        )
    text = text.replace("---", "\u2014").replace("--", "\u2013").replace("~", " ")
    text = re.sub(r"``|''", '"', text)
    text = re.sub(r"\\[a-zA-Z@]+\*?(?:\[[^\]]*\])?", "", text)  # remaining macros
    text = re.sub(r"\\(.)", r"\1", text)  # escaped chars such as \% \&
    text = text.replace("{", "").replace("}", "")
    return text


_BIBTEX_START = re.compile(r"^[ \t]*@[A-Za-z]+[ \t]*\{", re.M)
_CAPTION_BLOCK = re.compile(
    r"^[ \t]*(?:\*\*|__)?(?:Figure|Fig\.|Table|Tab\.)[ \t]*[A-Z]?\d+[a-z]?(?:\*\*|__)?"
    r"[ \t]*(?:\*\*|__)?[.:|][^\n]*(?:\n(?![ \t]*\n)[^\n]*)*",
    re.M)
_PANDOC_CAPTION = re.compile(r"^[ \t]*(?:Table)?:[ \t][^\n]*$", re.M)


def strip_bibtex(text: str) -> str:
    """Blank out ``@type{key, ...}`` BibTeX entries (balanced braces), keeping newlines."""
    out, pos = [], 0
    for m in _BIBTEX_START.finditer(text):
        if m.start() < pos:
            continue
        depth, i = 0, m.end() - 1
        while i < len(text):
            if text[i] == "{":
                depth += 1
            elif text[i] == "}":
                depth -= 1
                if depth == 0:
                    break
            i += 1
        end = min(len(text), i + 1)
        out.append(text[pos:m.start()])
        out.append("\n" * text[m.start():end].count("\n"))
        pos = end
    out.append(text[pos:])
    return "".join(out)


def strip_captions(text: str) -> str:
    """Blank out stand-alone figure/table captions ("Figure 2: ...", "Table: ...")."""
    text = _CAPTION_BLOCK.sub(_blank, text)
    return _PANDOC_CAPTION.sub(_blank, text)


def strip_markdown(text: str) -> str:
    text = re.sub(r"^---\n.*?\n---\n", _blank, text, flags=re.S)  # YAML front matter
    text = strip_bibtex(text)
    text = strip_captions(text)
    text = re.sub(r"```.*?```", _blank, text, flags=re.S)
    text = re.sub(r"~~~.*?~~~", _blank, text, flags=re.S)
    text = re.sub(r"<!--.*?-->", _blank, text, flags=re.S)
    text = re.sub(r"\$\$.*?\$\$", _blank, text, flags=re.S)
    text = re.sub(r"(?<![\\$])\$(?!\s)[^$\n]+?(?<!\s)\$", "", text)
    text = re.sub(r"^\s*\|.*\|\s*$", "", text, flags=re.M)  # pipe tables
    text = re.sub(r"^#{1,6}\s.*$", "", text, flags=re.M)  # headings
    text = re.sub(r"!\[[^\]]*\]\([^)]*\)", "", text)
    text = re.sub(r"\[(-?@[^\]]+)\]", "", text)  # pandoc [@key; @key2]
    text = re.sub(r"(?<![\w@])@[A-Za-z][\w:.-]*", "", text)  # bare @key
    text = re.sub(r"\[([^\]]+)\]\([^)]*\)", r"\1", text)
    text = re.sub(r"`[^`\n]*`", "", text)
    text = re.sub(r"\{#[^}]*\}", "", text)  # {#fig:label}
    text = re.sub(r"(\*\*|__)(.+?)\1", r"\2", text)
    text = re.sub(r"(?<![\w*])[*_](?!\s)(.+?)(?<!\s)[*_](?![\w*])", r"\1", text)
    text = re.sub(r"^\s*(?:[-*+]|\d+\.)\s+", "", text, flags=re.M)
    text = re.sub(r"^\s*>\s?", "", text, flags=re.M)
    text = re.sub(r"<[^>\n]+>", "", text)
    return text


def strip_markup(text: str, fmt: str = "tex") -> str:
    text = text.replace("\r\n", "\n")
    if fmt == "tex":
        out = strip_latex(text)
    elif fmt == "md":
        out = strip_markdown(text)
    else:
        out = strip_captions(strip_bibtex(text))
    assert out.count("\n") == text.count("\n"), "line count must be preserved"
    return out


def section_map(text: str, fmt: str) -> list[str]:
    """Return the section name active at each (0-based) line of ``text``."""
    lines = text.replace("\r\n", "\n").split("\n")
    current = "Body"
    out: list[str] = []
    for line in lines:
        name = None
        if fmt == "tex":
            if re.search(r"\\begin\{abstract\}", line):
                name = "Abstract"
            m = re.search(r"\\(?:section|chapter)\*?\{([^}]*)\}", line)
            if m:
                name = m.group(1)
        elif fmt == "md":
            m = re.match(r"^#{1,3}\s+(.*)$", line)
            if m:
                name = m.group(1)
        else:
            m = re.match(r"^\s*(?:\d+\.?\s+)?([A-Z][A-Za-z ]{2,30})\s*$", line)
            if m and m.group(1).strip().lower() in SECTION_NAMES:
                name = m.group(1)
        if name:
            key = re.sub(r"^[\d.\s]+", "", name).strip().lower()
            current = SECTION_NAMES.get(key, name.strip())
        out.append(current)
    return out


def extract_sentences(text: str, fmt: str = "tex") -> list[Sentence]:
    stripped = strip_markup(text, fmt)
    sections = section_map(text, fmt)
    line_starts = [0]
    for idx, ch in enumerate(stripped):
        if ch == "\n":
            line_starts.append(idx + 1)

    def line_of(offset: int) -> int:
        lo, hi = 0, len(line_starts) - 1
        while lo < hi:
            mid = (lo + hi + 1) // 2
            if line_starts[mid] <= offset:
                lo = mid
            else:
                hi = mid - 1
        return lo + 1

    para_breaks = [m.start() for m in re.finditer(r"\n[ \t]*\n", stripped)]
    sentences: list[Sentence] = []
    for sent, offset in split_sentences(stripped):
        clean = " ".join(sent.split())
        if not re.search(r"[A-Za-z]{2,}", clean):
            continue
        line = line_of(offset)
        para = sum(1 for b in para_breaks if b < offset)
        section = sections[line - 1] if line - 1 < len(sections) else "Body"
        sentences.append(Sentence(clean, line, para, section))
    return sentences


def load_sentences(path: str | Path, fmt: str | None = None) -> list[Sentence]:
    p = Path(path)
    return extract_sentences(p.read_text(encoding="utf-8", errors="replace"),
                             fmt or detect_format(p))


def prose_text(path: str | Path) -> str:
    p = Path(path)
    return strip_markup(p.read_text(encoding="utf-8", errors="replace"), detect_format(p))
