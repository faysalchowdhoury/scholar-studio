import json
import random

import pytest

import background_daemon as bd
import continuous_trainer as ct
import global_journal_harvester as gh
import manuscript_linter as ml
import rag_store
import section_architecture as sa
import section_stress as ss
import structural_dpo_collector as dpo
from studio_cli import main
from studio_common import read_jsonl

# ----------------------------------------------------------------------------- taxonomy


@pytest.mark.parametrize("title,buckets", [
    ("Abstract", ["abstract"]),
    ("1. Introduction", ["introduction"]),
    ("II. Related Work", ["related_work"]),
    ("Materials and methods", ["methodology"]),
    ("Proposed Framework", ["methodology"]),
    ("4 Experimental Setup", ["experimental_setup"]),
    ("Experiments", ["experimental_setup", "results"]),
    ("Experimental Results", ["results"]),
    ("Results and Discussion", ["results", "discussion"]),
    ("Threats to Validity", ["discussion"]),
    ("Conclusions and Future Work", ["conclusion"]),
    ("Acknowledgments", []),
    ("Data availability", []),
])
def test_classify_heading(title, buckets):
    assert sa.classify_heading(title) == buckets


def _paper(order, seed=0):
    return ss.manuscript(ss._study(random.Random(seed)), order)


IEEE = sa.FAMILY_BLUEPRINTS["ieee_elsevier"]["order"]
NATURE = sa.FAMILY_BLUEPRINTS["nature"]["order"]


def test_structure_gate_count_and_order():
    good = sa.split_tex(_paper(IEEE))
    assert sa.bucket_sequence(good) == IEEE
    gate = ml.lint_structure(good, "ieee")
    assert gate.passed, gate.summary()
    assert ml.lint_structure(sa.split_tex(_paper(NATURE)), "nature").passed
    # Nature order submitted to an IEEE venue
    wrong = ml.lint_structure(sa.split_tex(_paper(NATURE)), "ieee")
    rules = {i.rule for i in wrong.blocking}
    assert {"section-order", "section-count", "section-missing"} <= rules
    # too few sections
    short = ml.lint_structure(sa.split_tex(_paper(["abstract", "introduction", "results"])),
                              "ieee")
    assert "section-count" in {i.rule for i in short.blocking}


@pytest.mark.parametrize("section", list(ss.BUILDERS))
def test_each_section_check(section):
    case, s = ss.make_case(section, random.Random(7))
    ctx = {"abstract": ss.abstract(s)} if section == "conclusion" else {}
    good = ml.lint_section(section, case.good, "tex", ctx)
    bad = ml.lint_section(section, case.bad, "tex", ctx)
    assert good.passed, good.summary()
    assert case.rule in {i.rule for i in bad.blocking}


def test_specific_section_faults():
    rw = ("\\paragraph{A} x.\n\\paragraph{B} y. However, a gap remains.\n"
          "\\begin{table}[htbp]\\caption{c}\\label{tab:r}\\begin{tabular}{|l|c|}\\hline a & b "
          "\\\\\\hline\\end{tabular}\\end{table}\n")
    rules = {i.rule for i in ml.lint_section("related_work", rw).issues}
    assert "related-work-table-style" in rules
    assert ml.copy_overlap("the cat sat on the mat today", "the cat sat on the mat today") == 1.0
    vague = ("We showed that agreement scoring works across many deployment settings and data "
             "sources with a consistent gain. In the future, we will further improve the method.")
    assert "conclusion-vague-future" in {i.rule for i in ml.lint_section("conclusion",
                                                                          vague, "md").issues}
    with pytest.raises(KeyError):
        ml.lint_section("appendix", "x")


def test_methods_results_mismatch_is_advisory():
    tex = ("\\section{Methodology}\nWe apply ANOVA and a $t$-test, and report RMSE and "
           "$F_1$. % MAPE is only in this comment\n"
           "\\section{Results}\nThe $t$-test is significant and latency drops, as "
           "Table~\\ref{tab:r} shows.\n"
           "\\section{Conclusion}\nDone.\n"
           "\\begin{table}[htbp]\\caption{Scores}\\label{tab:r}\\begin{tabular}{lc}RMSE & 1 "
           "\\\\\\end{tabular}\\end{table}\n")
    gate = ml.lint_structure(sa.split_tex(tex), "ieee", full_text=tex)
    found = {i.rule: i for i in gate.issues if i.rule.endswith(("-result", "-method"))}
    missing = found["methods-without-result"]
    assert missing.message.endswith(": ANOVA, F1 score")  # RMSE counts via the cited table
    assert found["result-without-method"].message.endswith(": latency")
    assert {i.severity for i in found.values()} == {"MEDIUM"}
    assert ml.check_methods_results({"results": "RMSE fell."}, "md", []) == []


def test_markdown_and_docx_manuscripts(tmp_path):
    s = ss._study(random.Random(3))
    md = ["# Abstract", ml.tex_to_plain(ss.abstract(s))]
    for sec in IEEE[1:]:
        md += [f"# {sa.TITLES[sec]}", ml.tex_to_plain(ss.BUILDERS[sec](s, True))]
    p = tmp_path / "paper.md"
    p.write_text("\n\n".join(md), encoding="utf-8")
    segs = sa.split_manuscript(p)
    assert sa.bucket_sequence(segs) == IEEE
    gate = ml.lint_sections_path(p, "ieee")
    assert not any(i.rule.startswith("section-order") for i in gate.issues)
    assert gate.passed, gate.summary()

    from docx import Document

    doc = Document()
    doc.add_heading("Introduction", level=1)
    doc.add_paragraph("Reliable detection is critical for operators. However, current tools "
                      "cannot separate faults from events.")
    doc.add_paragraph("The contributions of this paper are:")
    doc.add_paragraph("a neighbour agreement score;", style="List Bullet")
    doc.add_paragraph("a label-free calibration step.", style="List Bullet")
    doc.add_heading("Results", level=1)
    doc.add_paragraph("The detector improves on the baseline (Figure 2).")
    dp = tmp_path / "paper.docx"
    doc.save(str(dp))
    segs = sa.split_manuscript(dp)
    assert sa.bucket_sequence(segs) == ["introduction", "results"]
    intro = ml.lint_sections_path(dp, "ieee", only="introduction")
    assert intro.passed, intro.summary()
    res = {i.rule for i in ml.lint_sections_path(dp, "ieee", only="results").issues}
    assert {"results-ablation", "results-float-undiscussed"} <= res


# ------------------------------------------------------------------------- harvesting

def _jats(s: dict) -> bytes:
    def sec(title, body):
        return f"<sec><title>{title}</title>{body}</sec>"

    p = lambda t: f"<p>{ml.tex_to_plain(t)}</p>"  # noqa: E731
    intro = ss.introduction(s, True)
    lead, items = intro.split("\\begin{itemize}")
    lis = "".join(f"<list-item><p>{x.strip()}</p></list-item>"
                  for x in items.split("\\end{itemize}")[0].split("\\item") if x.strip())
    body = (sec("Introduction", p(lead) + f"<list>{lis}</list>") +
            sec("Related work", p(ss.related_work(s, True))) +
            sec("Methodology", p(ss.methodology(s, True))) +
            sec("Experimental setup", p(ss.experimental_setup(s, True))) +
            sec("Results", p(ss.results(s, True))) +
            sec("Discussion", p(ss.discussion(s, True))) +
            sec("Conclusion", p(ss.conclusion(s, True))))
    return (f"<article><front><article-meta><abstract><p>{ml.tex_to_plain(ss.abstract(s))}</p>"
            f"</abstract></article-meta></front><body>{body}</body><back><ref-list><ref/>"
            "</ref-list></back></article>").encode()


def fake_get(url, headers=None, **_):
    if "sources?" in url:
        return json.dumps({"results": [{"display_name": "Journal of Tests", "issn_l": "1234-5678",
                                        "host_organization_name": "IEEE",
                                        "id": "https://openalex.org/S1", "works_count": 9,
                                        "type": "journal"}]}).encode()
    if "/works?" in url:
        return json.dumps({"results": [
            {"id": f"W{i}", "doi": f"https://doi.org/10.1/{i}", "title": f"P{i}",
             "publication_year": 2025, "cited_by_count": 9 - i,
             "ids": {"pmcid": f"PMC{i}"}} for i in range(6)]}).encode()
    if "fullTextXML" in url:
        return _jats(ss._study(random.Random(int(url.split("PMC")[1][0]))))
    if "doaj" in url or "crossref" in url or "semanticscholar" in url:
        return json.dumps({"results": [], "message": {"items": []}, "data": []}).encode()
    raise OSError(url)


def test_parse_jats_sections():
    ft = gh.parse_jats(_jats(ss._study(random.Random(1))))
    texts = ft.section_texts()
    assert list(texts) == IEEE
    assert texts["introduction"].count("\n- ") >= 2
    assert [b for b, _ in ft.bucket_words()] == IEEE
    assert set(ft.paragraph_sections) <= set(IEEE) | {""}


def test_parse_s2orc_both_layouts(tmp_path):
    text = "Abstract text here. Introduction Body one. Results Body two."
    rec = {"content": {"text": text, "annotations": {
        "abstract": json.dumps([{"start": 0, "end": 19}]),
        "sectionheader": json.dumps([{"start": 20, "end": 32}, {"start": 43, "end": 50}]),
        "paragraph": json.dumps([{"start": 33, "end": 42}, {"start": 51, "end": 60}])}}}
    ft = gh.parse_s2orc(rec)
    assert ft.abstract == "Abstract text here."
    assert [(t, b, x) for t, b, x in ft.section_list] == [
        ("Introduction", ["introduction"], "Body one."), ("Results", ["results"], "Body two.")]
    legacy = {"abstract": [{"text": "A."}], "body_text": [
        {"section": "Methods", "text": "M1"}, {"section": "Methods", "text": "M2"},
        {"section": "Discussion", "text": "D"}], "venue": "Journal of Tests"}
    ft2 = gh.parse_s2orc(legacy)
    assert [b for _, b, _ in ft2.section_list] == [["methodology"], ["discussion"]]
    path = tmp_path / "s2orc.jsonl"
    path.write_text(json.dumps(rec) + "\n" + json.dumps(legacy) + "\n", encoding="utf-8")
    assert len(list(gh.iter_s2orc(path, limit=1))) == 1


def test_compute_blueprint_families():
    nature = [[("abstract", 150), ("introduction", 800), ("results", 2500),
               ("discussion", 1000), ("methodology", 1500)]] * 6
    bp = sa.compute_blueprint(nature)
    assert bp["source"] == "measured" and bp["order"] == NATURE
    assert bp["order_family"] == "nature" and bp["core_section_count"]["median"] == 5
    assert abs(sum(bp["word_share"].values()) - 1) < 1e-3
    assert sa.compute_blueprint([])["source"] == "prior:ieee_elsevier"


def test_harvest_sections_blueprint_cache_and_pairs(sandbox, pairs_file, monkeypatch):
    out = sandbox / "presets"
    path, bp, cached = gh.harvest_sections("1234-5678", n=6, get=fake_get, out_dir=out)
    assert not cached and path.name == "1234-5678.json"
    assert bp["source"] == "measured" and bp["order"] == IEEE
    assert bp["order_family"] == "ieee_elsevier" and bp["core_section_count"]["median"] == 8
    rows = read_jsonl(pairs_file)
    secs = {r["section"] for r in rows if r["category"] == "section_structure"}
    assert {"abstract", "introduction"} <= secs
    assert all(r["section_count"] == 8 for r in rows if r["source"] == "harvest_sections")
    # second call is served from the cache
    _, bp2, cached2 = gh.harvest_sections("1234-5678", get=fake_get, out_dir=out)
    assert cached2 and bp2 == bp
    monkeypatch.setattr(sa, "JOURNAL_PRESETS", out)
    assert sa.load_blueprint("1234-5678")["order"] == IEEE
    with pytest.raises(KeyError):
        sa.load_blueprint("9999-9999")


# ------------------------------------------------------------------------ self-training

def test_pairs_carry_section_tags(pairs_file):
    rec = dpo.log_pair("bad intro", "good intro", "section_structure", "t",
                       section="introduction", section_count=8)
    assert rec["section"] == "introduction" and rec["section_count"] == 8
    assert rec["prompt"] == dpo.SECTION_PROMPTS["introduction"]
    inferred = dpo.log_pair("x", "\\section{Discussion}\nThe limitations are clear.",
                            "stylometric", "t")
    assert inferred["section"] == "discussion" and inferred["section_source"] == "inferred"
    assert dpo.log_pair("a", "b", "caption_conciseness", "t")["section"] == "results"
    with pytest.raises(ValueError):
        dpo.log_pair("a", "b", "stylometric", "t", section="appendix")
    # old records without tags are backfilled
    with pairs_file.open("a", encoding="utf-8") as fh:
        fh.write(json.dumps({"id": "old", "category": "table_margin", "chosen": "c",
                             "rejected": "r", "prompt": "p", "meta": {}}) + "\n")
    assert dpo.retag_file() == 1
    assert all(r["section"] in sa.SECTIONS for r in read_jsonl(pairs_file))
    assert dpo.stats()["by_section"]["introduction"] == 1


def test_trainer_section_audit_replay_and_gate(sandbox, pairs_file):
    rng = random.Random(11)
    got = ss.run_section_stress(rng)
    assert all(v == 1 for v in got.values()), got
    rows = read_jsonl(pairs_file)
    assert {r["section"] for r in rows} == set(sa.SECTIONS)
    kept, report = ct.audit(rows)
    assert report["dropped"] == 0 and len(kept) == len(rows)
    rec = ct.to_dpo_record(rows[0])
    assert rec["prompt"].startswith(f"[section: {rows[0]['section']}")
    old = [{"id": str(i), "section": s} for i, s in enumerate(["a"] * 10 + ["b"] * 2)]
    picked = ct.stratified_replay(old, 4, random.Random(0))
    assert {r["section"] for r in picked} == {"a", "b"}
    held = [{"prompt": "p", "chosen": "good", "rejected": "bad", "section": "results"}] * 6
    acc = ct.section_accuracy(held, lambda p, c: 1.0 if c == "good" else 0.0)
    assert acc == {"results": 1.0}
    ok, why = ct.regression_gate({"pref_acc": 0.8, "style": 90, "section_acc": {"results": 0.5}},
                                 {"pref_acc": 0.8, "style": 90, "section_acc": {"results": 0.9}})
    assert not ok and "results" in why
    prep = ct.prepare()
    assert sum(prep["new_by_section"].values()) == prep["new"]
    assert ct.update_rag() == len(rows)
    assert rag_store.stats()["exemplars_section_conclusion"] >= 1


def test_daemon_runs_section_cycle(sandbox, pairs_file):
    cfg = {**bd.DEFAULT_CONFIG, "stress_per_cycle": 1, "render_dir": str(sandbox / "s"),
           "harvest_every": 10**6, "train_every_cycles": 10**6}
    rec = bd.cycle(cfg, {}, random.Random(4), force_idle=True)
    assert set(rec["section_stress"]) == set(ss.BUILDERS) | {"order"}
    assert sum(rec["section_stress"].values()) >= 8


def test_cli_lint_section(tmp_path, capsys):
    good = tmp_path / "good.tex"
    good.write_text(_paper(IEEE), encoding="utf-8")
    assert main(["lint-section", str(good), "--venue", "ieee"]) == 0
    assert main(["lint-section", str(good), "--venue", "nature"]) == 1
    assert main(["lint-section", str(good), "--section", "results"]) == 0
    one = tmp_path / "intro.md"
    one.write_text("Detection is critical. However, tools fail.\n", encoding="utf-8")
    assert main(["lint-section", str(one), "--text", "--section", "introduction"]) == 1
    assert "intro-contributions" in capsys.readouterr().out
    assert main(["lint-section", str(one), "--text"]) == 2
