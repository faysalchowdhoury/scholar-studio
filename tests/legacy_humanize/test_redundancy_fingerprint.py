import json

from scholar_humanize import redundancy
from scholar_humanize.common import Sentence
from scholar_humanize.fingerprint import build_fingerprint, write_fingerprint


def test_cross_section_boilerplate():
    claim = "Graph neural networks play a central role in molecular property prediction tasks."
    sents = [Sentence(claim, 2, 0, "Abstract"),
             Sentence("We trained on a small dataset of polymers.", 5, 1, "Methods"),
             Sentence(claim, 9, 2, "Conclusion")]
    rep = redundancy.analyze(sents)
    assert [f.rule for f in rep.findings] == ["cross-section-boilerplate"]
    assert rep.findings[0].line == 9


def test_near_duplicate_same_paragraph():
    sents = [Sentence("The catalyst lost activity after forty hours on stream.", 1, 0, "Results"),
             Sentence("After forty hours on stream the catalyst lost its activity.", 2, 0,
                      "Results")]
    assert [f.rule for f in redundancy.analyze(sents).findings] == ["near-duplicate-claim"]


def test_distinct_sentences_not_flagged():
    sents = [Sentence("The catalyst lost activity after forty hours.", 1),
             Sentence("Survey responses cluster strongly by geographic region.", 2)]
    assert redundancy.analyze(sents).findings == []


def test_fingerprint(tmp_path, examples):
    corpus = tmp_path / "papers"
    corpus.mkdir()
    (corpus / "a.tex").write_text((examples / "sample_humanized.tex").read_text())
    (corpus / "b.md").write_text("# Intro\n\nShort one. A much longer sentence follows here, "
                                 "with a comma; and a semicolon too.\n")
    out = tmp_path / "fp.json"
    fp = write_fingerprint(corpus, out)
    assert fp["files"] == 2 and fp["sentences"] > 10
    for key in ("mean_sentence_len", "burstiness_cov", "semicolons_per_100w",
                "commas_per_100w", "mattr", "opener_diversity"):
        assert key in fp
    assert json.loads(out.read_text())["files"] == 2


def test_fingerprint_empty(tmp_path):
    import pytest

    with pytest.raises(FileNotFoundError):
        build_fingerprint(tmp_path)
