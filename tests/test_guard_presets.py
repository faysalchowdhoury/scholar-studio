import json
import shutil

import pytest

import evidence_integrity_guard as eg
import journal_presets as jp


def test_demo_numbers_and_citations_pass(demo):
    gate = eg.guard(demo / "main.tex", demo / "results_frozen.json", demo / "refs.bib")
    assert gate.passed, gate.summary()
    assert gate.metrics["claims"] > 20 and gate.metrics["unverified"] == 0


def test_bad_numbers_and_missing_cite(demo):
    gate = eg.guard(demo / "bad_main.tex", demo / "results_frozen.json", demo / "refs.bib")
    rules = [i.rule for i in gate.blocking]
    assert "missing-bib-entry" in rules and "unverified-number" in rules


def test_percent_fraction_and_precision():
    frozen = {"acc": 0.9423, "lat": 12.4}
    assert eg.matches("94.2", True, frozen)
    assert eg.matches("0.94", False, frozen)
    assert eg.matches("12.4", False, frozen)
    assert not eg.matches("12.5", False, frozen)
    assert not eg.matches("94.3", True, frozen)


def test_lock_detects_changes(tmp_path):
    p = tmp_path / "results_frozen.json"
    p.write_text(json.dumps({"a": 1.5}))
    eg.freeze(p)
    assert not eg.check_lock(p)
    p.write_text(json.dumps({"a": 1.6}))
    assert eg.check_lock(p)[0].rule == "results-changed"


def test_humanized_edit_must_keep_facts(demo, tmp_path):
    edited = tmp_path / "main.tex"
    shutil.copy(demo / "main.tex", edited)
    (tmp_path / "tables").mkdir()
    shutil.copy(demo / "tables" / "main.tex", tmp_path / "tables" / "main.tex")
    edited.write_text(edited.read_text(encoding="utf-8").replace("84.1", "85.1"),
                      encoding="utf-8")
    gate = eg.guard(edited, demo / "results_frozen.json", original=demo / "main.tex")
    assert {"fact-drift", "unverified-number"} <= {i.rule for i in gate.blocking}


def test_presets_and_skeleton():
    assert set(jp.PRESETS_BY_KEY) == {"elsevier", "ieee", "nature", "acm", "springer", "wiley",
                                      "asce"}
    ieee = jp.get_preset("ieee")
    assert ieee.single_col_in == 3.5 and ieee.double_col_in == 7.16 and ieee.two_column
    for key in jp.PRESETS_BY_KEY:
        tex = jp.render_skeleton(key, "A Title")
        assert tex.index("\\title{A Title}") < tex.index("\\author")
        assert "landscape" not in tex and "\\FloatBarrier" in tex
    els = jp.render_skeleton("elsevier", "T", jp.load_authors())
    assert "Faysal A. Chowdhoury" in els and "\\affiliation[1]" in els


def test_dynamic_preset(tmp_path, monkeypatch):
    prof = {"issn": "1234-5678", "journal": "J Test", "publisher": "Elsevier BV",
            "caption_limits": {"figure": [12, 40], "table": [6, 18]},
            "section_structure": ["introduction", "methods", "results", "conclusion"],
            "citation_style": "numeric-bracket",
            "abstract_words": {"n": 30, "p90": 220}, "keywords": {"n": 30, "p10": 4, "p90": 6}}
    (tmp_path / "1234-5678.json").write_text(json.dumps(prof))
    monkeypatch.setattr(jp, "JOURNAL_PRESETS", tmp_path)
    p = jp.get_preset("1234-5678")
    assert p.documentclass == "elsarticle" and p.caption_words["figure"] == (12, 40)
    assert p.abstract_max_words == 220 and p.keywords == (4, 6)
    with pytest.raises(KeyError):
        jp.get_preset("9999-9999")
