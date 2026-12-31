import json

import layout_ref_miner as miner
import manuscript_linter as ml

FIG = "\\begin{figure}[htbp]\\caption{c}\\label{fig:%s}\\end{figure}\n"


def _rules(tex):
    return {(i.rule, i.severity) for i in ml.lint_tex_text(tex).gate.issues}


def test_float_gaps_counts_words_between_floats():
    xml = (b"<article><body><p>intro words</p><fig><caption>ignored text</caption></fig>"
           b"<p>one two <xref>three</xref> four</p><table-wrap/><fig/></body></article>")
    assert miner.float_gaps(xml) == [4, 0]


def test_stacked_and_thin_bridge():
    stacked = FIG % "a" + "\\FloatBarrier\n" + FIG % "b"
    thin = FIG % "a" + "Figure~\\ref{fig:b} follows.\n" + FIG % "b"
    full = FIG % "a" + "word " * 70 + "\n" + FIG % "b"
    assert ("stacked-floats", "HIGH") in _rules(stacked)
    assert ("thin-bridge", "MEDIUM") in _rules(thin)
    assert not {r for r, _ in _rules(full)} & {"stacked-floats", "thin-bridge"}


def test_reference_count_uses_journal_norm(tmp_path, monkeypatch):
    path = tmp_path / "norms.json"
    path.write_text(json.dumps({"journals": {"0001-4575": {"references": {"p25": 3, "median": 5}}}}))
    monkeypatch.setattr(miner, "NORMS", path)

    def check(tex):
        gate = ml.GateResult("g")
        ml._reference_count(tex, "0001-4575", gate)
        return [i.rule for i in gate.issues]

    assert check("\\citep{a,b}") == ["reference-count"]
    assert check("\\citep{a,b} \\citet[p.~2]{c}") == []


def test_mine_keeps_previous_values_offline(tmp_path):
    path = tmp_path / "norms.json"
    path.write_text(json.dumps({"pooled": {"references": {"p25": 30}}}))
    assert miner.mine(["0001-4575"], out=path)["pooled"]["references"]["p25"] == 30
