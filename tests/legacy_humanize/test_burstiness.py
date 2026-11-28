import json

import pytest

from scholar_humanize import burstiness
from scholar_humanize.common import Sentence


def mk(lengths, para=0):
    return [Sentence(" ".join(["word"] * n) + ".", i + 1, para) for i, n in enumerate(lengths)]


def rules(report):
    return [f.rule for f in report.findings]


def test_metrics():
    rep = burstiness.analyze(mk([5, 20, 35]))
    m = rep.metrics
    assert m["min_sentence_len"] == 5 and m["max_sentence_len"] == 35
    assert m["mean_sentence_len"] == 20
    assert m["burstiness_cov"] == pytest.approx(0.612, abs=0.01)


def test_long_sentence_flagged():
    assert "long-sentence" in rules(burstiness.analyze(mk([10, 36, 5])))


def test_plateau_flagged_once_for_run():
    rep = burstiness.analyze(mk([18, 20, 22, 19, 4, 30]))
    plateaus = [f for f in rep.findings if f.rule == "length-plateau"]
    assert len(plateaus) == 1 and "4 consecutive" in plateaus[0].message


def test_missing_anchor():
    assert "missing-anchor" in rules(burstiness.analyze(mk([16, 25, 17, 28, 18, 26, 19, 27])))
    assert "missing-anchor" not in rules(burstiness.analyze(mk([16, 25, 6, 28, 18, 26, 5, 27])))


def test_mean_out_of_range():
    assert "mean-length" in rules(burstiness.analyze(mk([30, 28, 33, 29, 31])))


def test_profiles_and_custom(tmp_path):
    assert burstiness.get_profile("biomedical").max_len == 38
    fp = tmp_path / "fp.json"
    fp.write_text(json.dumps({"mean_sentence_len": 22, "std_sentence_len": 8,
                              "p95_sentence_len": 41, "burstiness_cov": 0.5}))
    prof = burstiness.get_profile("custom", fp)
    assert prof.mean_min == 19.5 and prof.max_len == 41
    with pytest.raises(ValueError):
        burstiness.get_profile("custom")


def test_ascii_histogram():
    out = burstiness.ascii_histogram([3, 12, 17, 40])
    assert "anchor" in out and "too long" in out and "target" in out
