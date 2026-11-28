import pytest
from conftest import HAS_LATEX, ROOT

import modern_table_styler as mts
from scholar_viz.table_engine import load_results

SPEC = {"columns": ["accuracy", "f1", "latency_ms", "params_m"],
        "groups": [{"label": "Quality", "columns": ["accuracy", "f1"]}],
        "directions": {"accuracy": "up", "f1": "up", "latency_ms": "down", "params_m": "down"},
        "bars": ["accuracy"], "caption": "Accuracy and cost of four illustrative variants.",
        "label": "tab:t", "width": "single"}
ROWS = load_results(ROOT / "examples" / "sample_results.csv")


def test_latex_structure():
    res = mts.to_latex(ROWS, SPEC, log=False)
    t = res.latex
    for token in ("\\toprule", "\\midrule", "\\bottomrule", "threeparttable", "tabularx",
                  "\\rowcolor{rowshade}", "\\multicolumn{2}{c}", "\\cmidrule(lr){2-3}",
                  "\\textbf{84.1", "\\underline{83.5", "\\rule{", "[htbp]", "\\FloatBarrier"):
        assert token in t, token
    assert "\\begin{table}" in t and "landscape" not in t and "sideways" not in t
    assert "81.2" in t and "81.20" not in t  # source precision kept


def test_double_width_uses_table_star_and_textwidth():
    res = mts.to_latex(ROWS, {**SPEC, "width": "double"}, log=False)
    assert "\\begin{table*}" in res.latex and "{\\textwidth}" in res.latex


def test_font_steps_down_for_narrow_columns():
    wide = mts.to_latex(ROWS, {**SPEC, "width": "double"}, log=False)
    narrow = mts.to_latex(ROWS, SPEC, log=False)
    order = [s for s, *_ in mts.SIZE_STEPS]
    assert order.index(narrow.size) >= order.index(wide.size)


def test_overflow_logs_table_margin_pair(pairs_file):
    from studio_common import read_jsonl

    cols = [f"m{i}" for i in range(12)]
    rows = [{"method": f"Very long method name {k}", **{c: 12.345 for c in cols}} for k in range(3)]
    res = mts.to_latex(rows, {"columns": cols, "width": "single", "caption": "x"}, log=True)
    assert res.natural_width_in > 3.5
    assert read_jsonl(pairs_file)[-1]["category"] == "table_margin"


def test_docx_is_fixed_and_within_width(tmp_path):
    from docx import Document
    from docx.oxml.ns import qn

    p = mts.to_docx(ROWS, SPEC, tmp_path / "t.docx")
    t = Document(str(p)).tables[0]
    assert mts.docx_table_width_in(t) <= 3.5 + 1e-6
    assert t._tbl.tblPr.find(qn("w:tblLayout")).get(qn("w:type")) == "fixed"


@pytest.mark.skipif(not HAS_LATEX, reason="pdflatex not installed")
def test_compiled_table_fits_column():
    from diagram_critic import critique_table_tex

    res = mts.to_latex(ROWS, SPEC, log=False)
    gate = critique_table_tex(res.latex, 3.5)
    assert gate.passed, gate.summary()
    assert gate.metrics["ink_width_in"] <= 3.52
