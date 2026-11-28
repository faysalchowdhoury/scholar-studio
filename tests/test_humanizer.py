import stylometric_humanizer as h
from scholar_humanize.fact_check import compare
from studio_common import read_jsonl

AI = ("It is worth noting that we delve into an intricate tapestry of results --- a pivotal "
      "finding --- which underscores the gains of 4.2\\% reported by \\citet{smith2020}.")


def test_cliches_dashes_articles_and_capitalisation():
    res = h.humanize_text(AI, "tex", log=False)
    low = res.text.lower()
    for w in ("delve", "intricate", "tapestry", "pivotal", "underscore", "worth noting"):
        assert w not in low
    assert "---" not in res.text
    assert res.text.startswith("We examine a complex mix")  # 'an intricate' -> 'a complex'
    assert "4.2\\%" in res.text and "\\citet{smith2020}" in res.text
    assert not compare(AI, res.text)


def test_subject_verb_agreement_of_role_phrase():
    out = h.humanize_text("These sensors play a crucial role in safety.", "txt", log=False).text
    assert out == "These sensors are central to safety."


def test_math_and_braces_are_protected():
    src = "We set $\\alpha = \\text{pivotal}$ and \\emph{delve} stays because it is braced."
    out = h.humanize_text(src, "tex", log=False).text
    assert "$\\alpha = \\text{pivotal}$" in out and "\\emph{delve}" in out


def test_repetition_window_swaps_synonym():
    src = ("The model shows a clear gain. The ablation shows the same trend. "
           "The baseline is weaker overall.")
    res = h.humanize_text(src, "txt", log=False)
    assert res.text.count("shows") == 1
    assert any(e.rule == "repetition" for e in res.edits)


def test_statistically_significant_is_left_alone():
    src = ("The gain is significant. The second gain is statistically significant at p < 0.05. "
           "Nothing else changed.")
    out = h.humanize_text(src, "txt", log=False).text
    assert "statistically significant" in out


def test_ai_draft_is_blocked_and_demo_passes(demo):
    ai = (demo.parents[0] / "sample_ai_draft.tex").read_text(encoding="utf-8")
    assert not h.humanize_text(ai, "tex", log=False).passed
    good = (demo / "main.tex").read_text(encoding="utf-8")
    res = h.humanize_text(good, "tex", log=False)
    assert res.passed and res.score >= 90


def test_distribution_buckets():
    d = h.distribution([5, 12, 20, 28, 40])
    assert d == {"<=10": 0.2, "11-16": 0.2, "17-24": 0.2, "25-32": 0.2, "33+": 0.2}


def test_repairs_are_logged_as_pairs(pairs_file):
    h.humanize_text(AI, "tex", log=True)
    rows = read_jsonl(pairs_file)
    assert rows and rows[0]["category"] == "stylometric"
    assert "delve" in rows[0]["rejected"] and "delve" not in rows[0]["chosen"]
