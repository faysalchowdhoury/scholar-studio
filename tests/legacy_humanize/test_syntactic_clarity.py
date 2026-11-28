from scholar_humanize import clarity, syntactic
from scholar_humanize.common import Sentence, flesch_kincaid_grade, syllables


def S(text, line=1):
    return Sentence(text, line)


def test_repeated_opener():
    sents = [S("The model works.", 1), S("The data are clean.", 2), S("The code runs.", 3)]
    rep = syntactic.analyze(sents)
    assert [f.rule for f in rep.findings] == ["repeated-opener"]
    assert rep.metrics["opener_diversity"] == round(1 / 3, 3)


def test_repeated_opener_pattern():
    sents = [S("This model works.", 1), S("These data are clean.", 2), S("Its code runs.", 3),
             S("We stop.", 4)]
    assert syntactic.analyze(sents).findings == []
    sents = [S("The model works.", 1), S("This model fails.", 2), S("The code runs.", 3)]
    rep = syntactic.analyze(sents)
    assert [f.rule for f in rep.findings] == []  # 'The'/'This' are distinct patterns
    sents = [S("However, it works.", 1), S("Furthermore, it fails.", 2), S("Thus, it runs.", 3)]
    assert [f.rule for f in syntactic.analyze(sents).findings] == ["repeated-opener-pattern"]


def test_nominalization_and_passive():
    s = S("The implementation of the optimization required the establishment of documentation "
          "and the assessment of performance.")
    p = S("The samples were collected and were analyzed after the data was cleaned.")
    rep = clarity.analyze([s, p])
    rules = {f.rule for f in rep.findings}
    assert {"nominalization", "stacked-passive"} <= rules
    assert rep.metrics["passive_per_sentence"] >= 1


def test_clause_depth():
    s = S("Although results vary, which is expected, because seeds differ, when data shift, "
          "accuracy drops.")
    assert clarity.clause_depth(s.text) > 3
    assert "clause-depth" in {f.rule for f in clarity.analyze([s]).findings}


def test_readability():
    assert syllables("cat") == 1 and syllables("analysis") >= 3
    simple = flesch_kincaid_grade("The cat sat. The dog ran.")
    hard = flesch_kincaid_grade("Heterogeneous multidimensional characterization necessitates "
                                "considerable methodological sophistication.")
    assert simple < 4 < hard
