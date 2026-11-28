from scholar_radar import gap_analyzer, novelty_guard
from scholar_radar.crawler import make_paper


def test_keyphrases_and_clusters(sample_papers):
    tf = gap_analyzer.TfIdf([gap_analyzer.doc_text(p) for p in sample_papers])
    phrases = gap_analyzer.top_keyphrases(tf, 15)
    assert phrases and all(isinstance(s, float) for _, s in phrases)
    words = " ".join(p for p, _ in phrases)
    assert "charging" in words or "graph" in words
    clusters = gap_analyzer.cooccurrence_clusters(sample_papers, [p for p, _ in phrases])
    assert isinstance(clusters, list)


def test_detectors():
    text = "A temporal graph network detects Sybil and false data injection attacks; future work remains open problem."
    assert "temporal graph network" in gap_analyzer.detect(text, gap_analyzer.ARCHITECTURES)
    threats = gap_analyzer.detect(text, gap_analyzer.THREAT_MODELS)
    assert "false data injection" in threats and "spoofing / sybil" in threats
    assert gap_analyzer.limitation_hooks("We do X. However, scalability to large fleets remains an open problem today.")
    assert gap_analyzer.find_datasets("Results on the VeReMi dataset and the LargeST benchmark.") == ["VeReMi", "LargeST"]


def test_scoring_prefers_aligned_lab_code_papers(sample_papers, profile, watchlist_data):
    scored = gap_analyzer.score_papers(sample_papers, profile, watchlist_data["organizations"])
    for p in scored:
        for v in p["scores"].values():
            assert 0.0 <= v <= 1.0
    ids = [p["title"] for p in scored]
    pinn = ids.index("Physics-Informed Neural Networks for Battery State of Charge Estimation")
    ssm = ids.index("Selective State-Space Encoders for City-Scale EV Charging Demand Forecasting")
    assert ssm < pinn  # PINNs are deprioritised by the profile
    code_paper = next(p for p in scored if p["code_links"])
    assert code_paper["scores"]["reproducibility"] >= 0.6


def test_gaps_skip_pinn_and_prefer_focus_architectures(sample_papers, profile, watchlist_data):
    analysis = gap_analyzer.analyze(sample_papers, profile, watchlist_data["organizations"])
    gaps = analysis["gaps"]
    assert gaps
    assert all("physics" not in g["architecture"] for g in gaps)
    assert gaps[0]["architecture"] in profile["focus_architectures"]
    assert analysis["n_papers"] == 12


def test_analyze_empty(profile, watchlist_data):
    a = gap_analyzer.analyze([], profile, watchlist_data["organizations"])
    assert a["n_papers"] == 0 and a["gaps"]  # profile-driven gaps still exist


def _plan():
    return {"title": "Attack-aware state space forecasting of EV charging load",
            "abstract": "state space model forecasting electric vehicle charging load under false data injection",
            "keywords": ["state space model", "EV charging", "false data injection"],
            "architectures": ["state space model"], "threat_models": ["false data injection"],
            "domain": "EV charging-load forecasting & grid resilience", "key_difference": "trust head"}


def test_novelty_guard_live_mocked():
    from tests.legacy_radar.conftest import fake_get_factory
    get = fake_get_factory()
    res = novelty_guard.check_novelty(_plan(), get=get)
    assert res["mode"] == "live"
    assert any("api.openalex.org/works?search=" in u for u, _ in get.calls)
    assert any("paper/search?" in u for u, _ in get.calls)
    assert 1 <= len(res["closest"]) <= 3
    sims = [r["similarity"] for r in res["closest"]]
    assert sims == sorted(sims, reverse=True)
    for r in res["closest"]:
        assert abs(r["novelty_distance"] - (1 - r["similarity"])) < 1e-6
        assert r["our_difference"]


def test_novelty_guard_offline_fallback():
    pool = [make_paper(title=f"Paper {i} on state space model EV charging", abstract=f"We study state space model charging {i}. Limitations remain for scalability across fleets of vehicles.")
            for i in range(5)] + [make_paper(title="Unrelated protein folding", abstract="Protein structure.")]

    def failing_get(url, **kw):
        raise RuntimeError("offline")

    res = novelty_guard.check_novelty(_plan(), offline_pool=pool, get=failing_get)
    assert res["mode"] == "offline"
    assert len(res["closest"]) == 3
    assert all("Unrelated" not in r["title"] for r in res["closest"])
    assert res["verdict"]
