import json
import random
import subprocess

import background_daemon as bd
import continuous_trainer as ct
import global_journal_harvester as gh
import structural_dpo_collector as dpo
import visual_trend_harvester as vt
from studio_common import read_jsonl

PARA = ("Traffic sensors fail in ways that are hard to see from a single stream. We therefore "
        "compare each detector with its neighbours over a window of five minutes. When two "
        "neighbours disagree with a third, the odd one out is flagged, and an operator reviews "
        "the alert within the hour. This simple rule removed most false alarms in the pilot, "
        "although it struggles at intersections where flows split.")
JATS = f"""<article><front/><body>
<sec><title>Introduction</title><p>{PARA} [1]</p></sec>
<sec><title>Materials and methods</title><p>{PARA} [2,3]</p>
<fig id="f1"><caption><p>(a) Flow and (b) occupancy at the twelve study sites over one week of
loop detector records.</p></caption></fig>
<table-wrap><caption><p>Detector accuracy by site type.</p></caption><table><thead><tr><th>a</th>
<th colspan="2">b</th></tr><tr><th>c</th><th>d</th><th>e</th></tr></thead></table>
<table-wrap-foot><p>note</p></table-wrap-foot></table-wrap></sec>
<sec><title>Results</title><p>{PARA}</p></sec><sec><title>Conclusions</title><p>{PARA}</p></sec>
</body><back><ref-list><ref/><ref/><ref/></ref-list></back></article>""".encode()


def fake_get(url, headers=None, **_):
    if "sources?" in url:
        return json.dumps({"results": [{"display_name": "Journal of Tests", "issn_l": "1234-5678",
                                        "host_organization_name": "Elsevier BV",
                                        "id": "https://openalex.org/S1", "works_count": 99,
                                        "type": "journal"}]}).encode()
    if "/works?" in url:
        works = [{"id": f"W{i}", "doi": f"https://doi.org/10.1/{i}", "title": f"Paper {i}",
                  "publication_year": 2025, "cited_by_count": 10 - i,
                  "abstract_inverted_index": {"We": [0], "study": [1], "sensors.": [2]},
                  "ids": {"pmcid": f"https://www.ncbi.nlm.nih.gov/pmc/articles/PMC{i}"},
                  "keywords": [{"display_name": "k1"}, {"display_name": "k2"},
                               {"display_name": "k3"}],
                  "primary_location": {"source": {"display_name": "J"}}} for i in range(3)]
        return json.dumps({"results": works}).encode()
    if "fullTextXML" in url:
        return JATS
    if "doaj" in url or "crossref" in url or "semanticscholar" in url:
        return json.dumps({"results": [], "message": {"items": []}, "data": []}).encode()
    raise OSError(url)


def test_parse_jats_and_citation_style():
    ft = gh.parse_jats(JATS)
    assert ft.sections[:2] == ["Introduction", "Materials and methods"]
    assert ft.tables[0] == {"columns": 3, "header_rows": 2, "footnotes": True}
    assert ft.n_refs == 3
    assert gh.citation_style(["1", "2,3"], [PARA + " [1]"]) == "numeric-bracket"
    assert gh.citation_style([], ["As Smith et al., 2020 and Lee, 2019 showed"]) == "author-year"


def test_profile_journal_writes_preset(tmp_path, pairs_file):
    path, prof = gh.profile_journal("1234-5678", n=3, get=fake_get, out_dir=tmp_path)
    assert path.name == "1234-5678.json" and prof["n_fulltext"] == 3
    assert prof["section_structure"] == ["introduction", "methodology", "results", "conclusion"]
    assert prof["citation_style"] == "numeric-bracket"
    assert prof["table_format"]["grouped_header_share"] == 1.0


def test_curriculum_streams_pairs_without_storing_text(pairs_file, sandbox):
    out = gh.stream_curriculum(1, 3, get=fake_get, seed=1, sleep=0)
    assert out["fulltext"] == 3 and out["paragraph_pairs"] >= 1
    rows = read_jsonl(pairs_file)
    assert {r["category"] for r in rows} == {"stylometric", "caption_conciseness"}
    assert all(r["meta"]["synthetic_rejected"] for r in rows)


def test_visual_trends():
    assert vt.panel_count("(a) Flow and (b) occupancy, (c) speed.") == 3
    a = vt.analyse(gh.parse_jats(JATS))
    assert a["panels"] == [2]
    res = vt.stream_visual_trends(1, 2, get=fake_get, seed=1, sleep=0)
    assert res["works"] == 3


def test_collector_dedupe_and_diff(tmp_path, pairs_file):
    assert dpo.log_pair("a b c", "a c", "stylometric", "t")
    assert dpo.log_pair("a b c", "a c", "stylometric", "t") is None
    assert dpo.log_pair("same", "same", "stylometric", "t") is None
    repo = tmp_path / "r"
    repo.mkdir()
    run = lambda *a: subprocess.run(["git", "-C", str(repo), *a], check=True,  # noqa: E731
                                    capture_output=True)
    run("init", "-q")
    run("config", "user.email", "t@example.com")
    run("config", "user.name", "t")
    f = repo / "p.tex"
    f.write_text("\\caption{This figure clearly shows the very long caption text that goes on.}\n")
    run("add", ".")
    run("commit", "-qm", "1")
    f.write_text("\\caption{Hourly fault counts at the twelve sites over the study week.}\n")
    run("commit", "-qam", "2")
    recs = dpo.collect_git_diff(repo, "HEAD~1..HEAD", path=pairs_file)
    assert recs and recs[0]["category"] == "caption_conciseness"


def test_trainer_prepare_gate_and_dry_run(pairs_file):
    for i in range(40):
        dpo.log_pair(f"It is worth noting that we delve into case {i} --- a pivotal one.",
                     f"We examine case {i}, a key one.", "stylometric", "t")
    prep = ct.prepare()
    assert prep["new"] + prep["heldout"] == 40 and prep["audit"]["dropped"] == 0
    res = ct.train(min_new=5, dry_run=True)
    assert res["status"].startswith("prepared")
    assert ct.train(min_new=10_000)["status"].startswith("waiting")
    ok, _ = ct.regression_gate({"pref_acc": 0.6, "style": 80}, {"pref_acc": 0.7, "style": 80})
    assert not ok
    held = [{"prompt": "p", "chosen": "good", "rejected": "bad"}] * 4
    assert ct.preference_accuracy(held, lambda p, c: 1.0 if c == "good" else 0.0) == 1.0
    assert ct.update_rag() == 40


def test_audit_drops_inverted_pairs():
    kept, rep = ct.audit([{"id": "x", "category": "stylometric", "source": "t",
                           "chosen": "We delve into a pivotal tapestry --- truly.",
                           "rejected": "We study the main effect."}])
    assert not kept and rep["dropped"] == 1


def test_daemon_generators_and_cycle(sandbox, pairs_file, monkeypatch):
    rng = random.Random(3)
    assert bd.stress_callout(rng) == 1
    assert bd.stress_caption(rng) >= 1
    assert bd.stress_table(rng) == 1
    assert bd.stress_style(rng) == 1
    assert bd.stress_diagram(rng, str(sandbox / "scratch")) in (0, 1)
    cats = {r["category"] for r in read_jsonl(pairs_file)}
    assert {"prose_callout", "caption_conciseness", "table_margin", "stylometric"} <= cats
    cfg = {**bd.DEFAULT_CONFIG, "stress_per_cycle": 1, "render_dir": str(sandbox / "s"),
           "harvest_every": 10**6, "train_every_cycles": 10**6}
    rec = bd.cycle(cfg, {}, random.Random(1), force_idle=True)
    assert rec["stress"] and rec["cycle"] == 1
