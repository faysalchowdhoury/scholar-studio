import json
import re

from scholar_radar import gap_analyzer, plan_generator, site_builder
from scholar_radar.cli import run_pipeline
from tests.legacy_radar.conftest import SAMPLE


def _analysis(sample_papers, profile, watchlist_data):
    return gap_analyzer.analyze(sample_papers, profile, watchlist_data["organizations"])


def test_plan_prose_rules(sample_papers, profile, watchlist_data):
    plan = plan_generator.synthesize_plan(_analysis(sample_papers, profile, watchlist_data), profile, "2026-11-26")
    assert plan_generator.cliche_violations(plan["abstract"]) == []
    assert "—" not in plan["abstract"]
    assert plan_generator.burstiness(plan["abstract"]) >= 6
    assert "physics-informed" not in plan["architecture"]
    assert plan["datasets"] and all(u.startswith("https://") for _, u, _ in plan["datasets"])
    assert plan["baselines"] and all(u.startswith("https://github.com/") for _, u in plan["baselines"])


def test_cliche_detector():
    assert plan_generator.cliche_violations("We delve into the landscape.") == ["delve", "landscape"]


def test_bibtex_entries_valid():
    papers = [
        {"title": "A & B: 50% Better_Models", "authors": ["Ada Lovelace", "Alan Turing"], "published": "2026-01-02",
         "doi": "10.1/x", "venue": "IEEE TSG", "kind": "paper", "url": "https://doi.org/10.1/x"},
        {"title": "Preprint Thing", "authors": ["Ada Lovelace"], "published": "2026-02-01", "arxiv_id": "2602.1",
         "venue": "arXiv cs.LG", "kind": "paper", "url": "https://arxiv.org/abs/2602.1"},
        {"title": "Lab blog post", "authors": [], "published": "2026-03-01", "venue": "OpenAI blog", "kind": "blog",
         "url": "https://openai.com/x"},
    ]
    bib = plan_generator.bibtex_dict(papers)
    entries = list(bib.values())
    assert entries[0].startswith("@article{lovelace2026models,") or entries[0].startswith("@article{lovelace2026")
    assert "journal = {IEEE TSG}" in entries[0]
    assert r"\&" in entries[0] and r"50\%" in entries[0] and r"Better\_Models" in entries[0]
    assert entries[1].startswith("@misc{") and "eprint = {2602.1}" in entries[1] and "archivePrefix = {arXiv}" in entries[1]
    assert entries[2].startswith("@misc{anon2026") or entries[2].startswith("@misc{")
    assert len(set(bib)) == 3
    for e in entries:
        assert e.count("{") == e.count("}")
        assert re.match(r"@(article|misc)\{[a-z0-9]+,\n", e)


def test_full_run_offline(tmp_path):
    state, docs = tmp_path / "state", tmp_path / "docs"
    res = run_pipeline("file", state, docs, path=str(SAMPLE), date="2026-11-26", use_llm=False)
    brief = (state / "LATEST_BRIEF.md").read_text(encoding="utf-8")
    for heading in ["## 1. Working Title & Target Venues", "## 2. Structured Abstract Draft",
                    "## 3. Problem Statement & Notation", "## 4. Proposed System Architecture",
                    "## 5. Novelty Differentiation Table", "## 6. Datasets, Baselines, Metrics & Ablation Matrix",
                    "## 7. Today's Top Crawled Papers & Lab Releases", "## 9. Copy-Paste LaTeX Publication Outline",
                    "## 10. BibTeX"]:
        assert heading in brief
    assert "\\documentclass" in brief and "```bibtex" in brief
    assert (state / "daily_briefs" / "2026-11-26.md").read_text(encoding="utf-8") == brief

    plan = json.loads((state / "latest_plan.json").read_text(encoding="utf-8"))
    assert plan["schema"] == "scholar-radar/plan@1"
    assert {"scholar-viz", "scholar-humanize"} <= set(plan["handoff"])
    assert plan["handoff"]["scholar-viz"]["figures"] and plan["bibtex"]
    assert plan["novelty"]["mode"] == "offline" and len(plan["novelty"]["closest"]) == 3

    stats = json.loads((state / "latest_stats.json").read_text(encoding="utf-8"))
    assert stats["papers_tracked"] == 12 and stats["ideas_generated"] == 1 and stats["last_run_date"] == "2026-11-26"
    assert res["emailed"] is False

    data = json.loads((docs / "data.json").read_text(encoding="utf-8"))
    assert data["stats"]["papers_tracked"] == 12 and len(data["ideas"]) == 1 and data["latest_brief_md"]
    html = (docs / "index.html").read_text(encoding="utf-8")
    assert "fetch(\"data.json\"" in html and "<script src" not in html  # zero external deps

    # second run on the same input: nothing new, archive grows, seen store unchanged
    run_pipeline("file", state, docs, path=str(SAMPLE), date="2026-11-27", use_llm=False)
    stats2 = json.loads((state / "latest_stats.json").read_text(encoding="utf-8"))
    assert stats2["new_papers_today"] == 0 and stats2["papers_tracked"] == 12 and stats2["ideas_generated"] == 2
    metrics = (state / "live_metrics.jsonl").read_text(encoding="utf-8").strip().splitlines()
    assert len(metrics) == 2


def test_llm_polish_rejected_when_cliched(monkeypatch, sample_papers, profile, watchlist_data):
    plan = plan_generator.synthesize_plan(_analysis(sample_papers, profile, watchlist_data), profile, "2026-11-26")
    original = plan["abstract"]
    monkeypatch.setattr(plan_generator, "_llm_polish", lambda p: ("We delve into a pivotal landscape. " * 40, "anthropic"))
    out = plan_generator.maybe_polish(plan)
    assert out["abstract"] == original and out["llm"]["used"] is False
    good = " ".join(["We test the model on two open datasets and report errors per horizon."] * 12)
    monkeypatch.setattr(plan_generator, "_llm_polish", lambda p: (good, "openai"))
    out = plan_generator.maybe_polish(plan_generator.synthesize_plan(_analysis(sample_papers, profile, watchlist_data), profile, "2026-11-26"))
    assert out["llm"] == {"used": True, "provider": "openai"} and out["abstract"] == good


def test_no_llm_without_keys(sample_papers, profile, watchlist_data):
    plan = plan_generator.synthesize_plan(_analysis(sample_papers, profile, watchlist_data), profile, "2026-11-26")
    assert plan_generator._llm_polish(plan) == (None, None)


def test_site_builder_empty_state(tmp_path):
    data = site_builder.build_site(tmp_path / "state", tmp_path / "docs")
    assert data["ideas"] == [] and (tmp_path / "docs" / "index.html").exists()
