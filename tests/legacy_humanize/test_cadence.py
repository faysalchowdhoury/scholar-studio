import json

import pytest

from scholar_humanize import critic, rewriter
from scholar_humanize.cli import main
from scholar_humanize.common import Sentence
from scholar_humanize.fact_check import compare


def mk(lengths, paras=None):
    paras = paras or [0] * len(lengths)
    return [Sentence(" ".join(["word"] * n) + ".", i + 1, p)
            for i, (n, p) in enumerate(zip(lengths, paras))]


def rules(report):
    return [f.rule for f in report.findings]


def on_target_lengths():
    # 50 sentences: 6 / 15 / 17 / 8 / 4 = 12% / 30% / 34% / 16% / 8%
    return [5] * 6 + [13] * 15 + [20] * 17 + [28] * 8 + [34] * 4


# ------------------------------------------------------------------ profile + buckets

def test_default_profile_is_seeded_all_journals():
    prof = critic.load_profile()
    assert prof.name == "all_journals"
    assert prof.distribution == pytest.approx(
        {"1-8": 0.12, "9-16": 0.30, "17-24": 0.35, "25-32": 0.15, "33+": 0.08})
    assert prof.tolerance == pytest.approx(0.04)


def test_bucket_edges():
    assert [critic.bucket_of(n) for n in (1, 8, 9, 16, 17, 24, 25, 32, 33, 80)] == [
        "1-8", "1-8", "9-16", "9-16", "17-24", "17-24", "25-32", "25-32", "33+", "33+"]


def test_distribution_on_target_passes():
    lengths = on_target_lengths()
    paras = [i // 5 for i in range(len(lengths))]  # avoid monotonous paragraphs
    import random
    random.Random(0).shuffle(lengths)
    rep = critic.analyze(mk(lengths, paras))
    assert "length-distribution" not in rules(rep)
    assert rep.metrics["length_distribution"]["9-16"] == pytest.approx(0.30)


def test_distribution_off_target_flags_each_bad_bucket():
    lengths = [13] * 30 + [20] * 10  # 75% / 25%
    rep = critic.analyze(mk(lengths, list(range(40))))
    bad = [f.message for f in rep.findings if f.rule == "length-distribution"]
    assert len(bad) == 5  # every bucket is outside +/-4 points
    assert any("9-16-word sentences are 75.0%" in m for m in bad)


def test_distribution_skipped_for_short_documents():
    rep = critic.analyze(mk([13] * 10, list(range(10))))
    assert "length-distribution" not in rules(rep)
    assert "length_distribution" in rep.metrics


def test_custom_profile_file(tmp_path):
    p = tmp_path / "prof.json"
    p.write_text(json.dumps({"name": "mine", "distribution": {
        "1-8": 0, "9-16": 1, "17-24": 0, "25-32": 0, "33+": 0}, "target_mean": [12, 14]}))
    rep = critic.analyze(mk([13] * 30, list(range(30))), profile=p)
    assert "length-distribution" not in rules(rep)
    assert "distribution-mean" not in rules(rep)
    assert "length-distribution" in rules(critic.analyze(mk([13] * 30, list(range(30)))))


def test_long_sentence_must_be_single_clause():
    clean = Sentence(" ".join(["word"] * 34) + ".", 1)
    dirty = Sentence(" ".join(["word"] * 16) + ", and it " + " ".join(["word"] * 16) + ".", 2)
    assert "long-multi-clause" not in rules(critic.analyze([clean]))
    assert "long-multi-clause" in rules(critic.analyze([dirty]))


# ------------------------------------------------------------------------ local rhythm

def test_two_long_then_short():
    assert "two-long-then-short" in rules(critic.analyze(mk([26, 27, 15])))
    assert "two-long-then-short" not in rules(critic.analyze(mk([26, 27, 12])))
    assert "two-long-then-short" not in rules(critic.analyze(mk([26, 20, 15])))
    # different paragraphs are not one local sequence
    assert "two-long-then-short" not in rules(critic.analyze(mk([26, 27, 15], [0, 0, 1])))


def test_monotonous_paragraph_same_bucket_and_low_std():
    assert "monotonous-paragraph" in rules(critic.analyze(mk([17, 24, 18, 23])))  # one bucket
    assert "monotonous-paragraph" in rules(critic.analyze(mk([14, 18, 15, 19])))  # std < 4
    assert "monotonous-paragraph" not in rules(critic.analyze(mk([5, 18, 27, 12])))
    assert "monotonous-paragraph" not in rules(critic.analyze(mk([17, 24, 18])))  # < 4 sentences


# ---------------------------------------------------------------------- clause hygiene

def test_mask_shields_braces_and_math():
    text = r"A \emph{x, and y} b $p, and q$ c \(r, but s\) d, and e."
    joins = critic.find_joins(text)
    assert [j.word for j in joins] == ["and"]
    assert text[joins[0].start:].startswith(", and e")


def test_stacked_subclauses_flagged_regardless_of_length():
    s = Sentence("We ran it, and it failed, but we fixed it.", 1)
    assert "stacked-subclauses" in rules(critic.analyze([s]))
    s2 = Sentence("We ran it, which failed, whereas they won.", 1)
    assert "stacked-subclauses" in rules(critic.analyze([s2]))
    single = Sentence("We ran it, and it failed.", 1)
    assert "stacked-subclauses" not in rules(critic.analyze([single]))


def test_oxford_comma_is_not_a_clause_join():
    assert critic.find_joins("We report precision, recall, and F1 on every split.") == []


def test_split_contracts_redundant_pronoun():
    out = rewriter.split_stacked("X does A, and it does C, yet it leaves B.")
    assert out == "X does A, and it does C, not B."


def test_split_at_final_boundary_keeps_cites_and_math():
    src = (r"Our model on $\mathcal{D}_{1}$ \cite{a,b} wins, and it is fast, "
           r"but the baseline uses \num{8} nodes \citep{c}.")
    out = rewriter.split_stacked(src)
    assert out == (r"Our model on $\mathcal{D}_{1}$ \cite{a,b} wins, and it is fast. "
                   r"However, the baseline uses \num{8} nodes \citep{c}.")
    assert compare(src, out) == {}


def test_which_clause_split():
    out = rewriter.split_stacked("We train on 4 GPUs, and it is cheap, which halves the cost.")
    assert out == "We train on 4 GPUs, and it is cheap. This halves the cost."


def test_split_without_subject_is_left_for_the_writer():
    s = "We ran it, and it failed, and reported nothing."
    assert rewriter.split_stacked(s) is None
    new, applied, unresolved = rewriter.fix_sentence(s)
    assert new == s and not applied and unresolved


def test_compound_predicate_flag_and_split():
    s = (r"The client downloads the signed release archive from the public mirror over HTTPS "
         r"every night and verifies the checksum against the value in \cite{ref1}.")
    assert "compound-predicate" in rules(critic.analyze([Sentence(s, 1)]))
    out = rewriter.split_compound(s)
    assert out == (r"The client downloads the signed release archive from the public mirror over "
                   r"HTTPS every night. It verifies the checksum against the value in \cite{ref1}.")
    short = "The client downloads the archive and verifies the checksum."
    assert "compound-predicate" not in rules(critic.analyze([Sentence(short, 1)]))
    assert rewriter.split_compound(short) is None


def test_compound_predicate_ignores_noun_lists():
    s = ("The benchmark covers the training and test sets of every public molecular dataset that "
         "we could obtain under an open licence in 2024.")
    assert critic.find_compound_predicate(s) is None


# -------------------------------------------------------------- whole-document rewrite

TEX = r"""\documentclass{article}
\begin{document}
\section{Methods}
We trained on 4 GPUs \cite{k1}, and the loss fell to $0.12$, while the baseline stalled at 0.31.
% a comment, and another, but ignored.
\begin{equation}
  y = a, and b, but c \label{eq:1}
\end{equation}
\begin{figure}\caption{Results, and more, but no split.}\end{figure}
See Table~\ref{tab:1}.
\end{document}
"""


def test_rewrite_text_preserves_facts_and_non_prose():
    res = rewriter.rewrite_text(TEX, "tex")
    assert not res.fact_diff
    assert compare(TEX, res.text) == {}
    assert ("We trained on 4 GPUs \\cite{k1}, and the loss fell to $0.12$. "
            "The baseline stalled at 0.31.") in res.text
    for untouched in ("% a comment, and another, but ignored.", "y = a, and b, but c",
                      "Results, and more, but no split."):
        assert untouched in res.text
    assert len(res.edits) == 1 and res.edits[0].line == 4


def test_cli_cadence_and_rewrite(tmp_path, examples, capsys):
    assert main(["cadence", str(examples / "sample_ai_draft.tex"), "--fail-on", "high"]) == 1
    out = capsys.readouterr().out
    assert "Sentence-length distribution vs all_journals" in out and "stacked-subclauses" in out
    dst = tmp_path / "out.tex"
    assert main(["rewrite", str(examples / "sample_ai_draft.tex"), "-o", str(dst)]) == 0
    assert main(["verify-facts", str(examples / "sample_ai_draft.tex"), str(dst)]) == 0
    capsys.readouterr()
    assert main(["cadence", str(dst), "--format", "json"]) == 0
    data = json.loads(capsys.readouterr().out)
    assert "stacked-subclauses" not in [f["rule"] for f in data["findings"]]
