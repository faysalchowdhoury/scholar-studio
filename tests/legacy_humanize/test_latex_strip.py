from scholar_humanize.common import split_sentences, words
from scholar_humanize.latex_strip import extract_sentences, section_map, strip_markup

TEX = r"""\documentclass{article}
\usepackage{amsmath}
\begin{document}
\section{Introduction}
We cite prior work \cite{a,b} and \citep[p.~3]{c}. Inline $x^2 + y$ math vanishes.
% a comment that should disappear
\begin{equation}
  E = mc^2 \label{eq:1}
\end{equation}
See Figure~\ref{fig:x} for details. The \textbf{bold} word stays.
\section{Results}
Results follow $$a=b$$ here. Short one.
\end{document}
"""


def test_line_count_preserved():
    out = strip_markup(TEX, "tex")
    assert out.count("\n") == TEX.count("\n")


def test_math_cites_refs_removed():
    out = strip_markup(TEX, "tex")
    for token in ("\\cite", "mc^2", "x^2", "fig:x", "eq:1", "a=b", "amsmath", "comment"):
        assert token not in out
    assert "bold word stays" in out


def test_sentence_lines_map_to_original():
    sents = extract_sentences(TEX, "tex")
    by_text = {s.text: s.line for s in sents}
    assert by_text["We cite prior work and ."] == 5
    assert any(s.startswith("See Figure") and line == 10 for s, line in by_text.items())
    assert by_text["Short one."] == 12


def test_sections_detected():
    sents = extract_sentences(TEX, "tex")
    assert {s.section for s in sents} == {"Introduction", "Results"}
    assert section_map("# Methods\ntext\n", "md")[1] == "Methods"


def test_markdown_strip():
    md = "# Title\n\nWe use **bold** text [@smith2020; @doe2021] and `code`.\n\n```py\nx=1\n```\n" \
         "Math $a+b$ here. Link [paper](http://x.org) ok.\n"
    out = strip_markup(md, "md")
    assert out.count("\n") == md.count("\n")
    assert "@smith2020" not in out and "x=1" not in out and "a+b" not in out
    assert "bold text" in out and "paper ok" in out


def test_split_sentences_abbreviations():
    text = "As shown by Smith et al. in 2020, results hold. See Fig. 2 for e.g. details. Done."
    sents = [s for s, _ in split_sentences(text)]
    assert len(sents) == 3


def test_words_keep_alphanumerics():
    assert words("commit 3f9a2c1 used 5-fold CV at 18.5%") == [
        "commit", "3f9a2c1", "used", "5-fold", "CV", "at", "18.5"]
