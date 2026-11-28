import json

from scholar_humanize import detector_critic as dc
from scholar_humanize.replay_buffer import AIBloatExpander

HUMAN = ("Replication matters. Our team repeated the original protocol in three separate "
         "cohorts and found a much smaller effect than the published estimate.")


def test_cpu_scorer_separates_bloat():
    cpu = dc.CpuScorer()
    bloated = AIBloatExpander().expand(HUMAN)
    assert cpu.score(bloated) > cpu.score(HUMAN) + 0.2
    comp = cpu.components(bloated)
    assert set(comp) == set(dc.CpuScorer.WEIGHTS)
    assert all(0 <= v <= 1 for v in comp.values())


def test_jury_judge_human_rewrite():
    jury = dc.DetectorJury()
    bloated = AIBloatExpander().expand(HUMAN)
    v = jury.judge(HUMAN, original=bloated)
    assert v.passed and v.penalty == 0 and v.reward > 0.6
    assert not jury.judge(bloated).passed


def test_guardrail_penalises_bypass_artifacts():
    degraded = "replication replication matters the team repeated protocol cohorts effect estimate"
    g = dc.guardrail(degraded)
    assert g.penalty >= 0.4
    assert any("doubled" in r for r in g.reasons)
    assert any("lowercase" in r for r in g.reasons)
    thesaurus = ("Replication matters. Our consortium recapitulated the antecedent methodological "
                 "specification in heterogeneous independent subpopulations.")
    g2 = dc.guardrail(thesaurus, original=HUMAN)
    assert any("thesaurus" in r or "word length" in r for r in g2.reasons)


def test_guardrail_fact_parity_is_fatal():
    original = r"Accuracy was 91.2\% \cite{a}."
    g = dc.guardrail(r"Accuracy was 92.1\% \cite{a}.", original=original)
    assert g.penalty == 1.0 and "fact parity" in g.reasons[-1]


def test_deep_tier_skips_gracefully():
    jury = dc.DetectorJury(deep=True)
    assert [m.name for m in jury.members][0] == "cpu-stylometric"
    # Without torch / detectorscope installed the deep members are skipped, not fatal.
    for name in jury.skipped:
        assert name in {"binoculars", "detectorscope"}


def test_mine_ai_ngrams():
    exp = AIBloatExpander()
    human = [f"Sample {i} shows a clear trend in cohort {i}. Effects were small." for i in range(8)]
    ai = [exp.expand(h) for h in human]
    mined = dict(dc.mine_ai_ngrams(ai, human, min_count=3, min_ratio=3))
    assert mined and all(isinstance(v, float) for v in mined.values())


def test_benchmark_payload_parsing():
    phrases, ai, human = dc._parse_benchmark(json.dumps(["a tapestry of", "x"]).encode(), "u.json")
    assert phrases == ["a tapestry of", "x"]
    csv_payload = b"text,label\nIt is worth noting that,1\nWe measured it,0\n"
    phrases, ai, human = dc._parse_benchmark(csv_payload, "u.csv")
    assert ai == ["It is worth noting that"] and human == ["We measured it"]


def test_benchmark_sync_offline_is_noop():
    phrases, reached = dc.sync_benchmark_signatures(timeout=0.1)
    assert phrases == [] and reached == []


def test_update_blocklist(tmp_path):
    path = tmp_path / "dynamic_blocklist.json"
    out = dc.update_blocklist(path, [("novel signature phrase", 2.5)], "test", step=3)
    phrases = {p["phrase"]: p for p in out["phrases"]}
    assert "it is important to note" in phrases  # seeded
    assert phrases["novel signature phrase"]["first_seen_step"] == 3
    out = dc.update_blocklist(path, [("novel signature phrase", 3.0)], "test", step=4)
    phrases = {p["phrase"]: p for p in out["phrases"]}
    assert phrases["novel signature phrase"]["hits"] == 2
    assert phrases["novel signature phrase"]["score"] == 3.0
