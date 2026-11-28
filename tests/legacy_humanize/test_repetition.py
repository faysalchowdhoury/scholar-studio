import json

from scholar_humanize import repetition
from scholar_humanize.common import Sentence


def S(text, line=1):
    return Sentence(text, line)


def rules(findings):
    return {f.rule for f in findings}


def test_ttr_mattr_rep():
    toks = "a b c a b c a b c d".split()
    assert repetition.ttr(toks) == 0.4
    assert 0 < repetition.mattr(toks, window=4) <= 1
    assert repetition.rep_n(toks, 2) > 0.5
    assert repetition.rep_n(list("abcdef"), 3) == 0


def test_ai_tells():
    sents = [
        S("We delve into a comprehensive framework.", 1),
        S("The model is fast; it is also small; it is cheap to run.", 2),
        S("This is not merely a tweak but a rethinking.", 3),
        S("It may possibly suggest that the effect could exist.", 4),
        S("Results improved — a lot — over the baseline.", 5),
        S("The approach is efficient, scalable, and interpretable.", 6),
    ]
    got = rules(repetition.lint_ai_tells(sents))
    assert {"ai-vocab-tier1", "ai-vocab-tier2", "semicolon-chain", "not-x-but-y",
            "stacked-hedging", "em-dash", "tricolon"} <= got
    tier1 = [f for f in repetition.lint_ai_tells(sents) if f.rule == "ai-vocab-tier1"]
    assert tier1[0].line == 1 and "delve" in tier1[0].message


def test_clean_text_has_no_tells():
    sents = [S("We measured the yield twice."), S("Both runs agreed within error.")]
    assert repetition.lint_ai_tells(sents) == []


def test_dynamic_blocklist(tmp_path):
    (tmp_path / "dynamic_blocklist.json").write_text(json.dumps(
        {"phrases": [{"phrase": "paradigm shift"}]}))
    bl = repetition.load_dynamic_blocklist(tmp_path)
    found = repetition.lint_ai_tells([S("This is a paradigm shift for chemistry.")], bl)
    assert rules(found) == {"ai-vocab-learned"}


def test_stem_repetition():
    sents = [S("Calibration of the sensor took hours.", 1),
             S("The calibrated sensor drifted overnight.", 2),
             S("Recalibrating the sensor fixed it.", 3)]
    found = repetition.lint_stem_repetition(sents)
    assert any("sensor" in f.message for f in found)
