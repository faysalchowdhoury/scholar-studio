import manuscript_linter as ml
from studio_common import read_jsonl


def _rules(gate):
    return {i.rule for i in gate.issues if i.severity == "HIGH"}


def test_demo_passes(demo):
    assert ml.lint_path(demo / "main.tex").gate.passed


def test_bad_manuscript_findings(demo):
    rules = _rules(ml.lint_path(demo / "bad_main.tex").gate)
    assert {"bare-callout", "caption-length", "placement", "float-barrier", "graphic-overflow",
            "orphan-float", "table-width-bound", "placeins"} <= rules


def test_undiscussed_float():
    tex = ("\\documentclass{article}\\usepackage{placeins}\\begin{document}\n"
           "Figure~\\ref{fig:a} is here.\n\n\\begin{figure}[htbp]\\centering\n"
           "\\includegraphics[width=\\columnwidth]{a}\n\\caption{Hourly sensor fault counts "
           "across the eighteen month deployment in the northern corridor network.}"
           "\\label{fig:a}\n\\end{figure}\n\\FloatBarrier\n\\end{document}\n")
    assert "undiscussed-float" in _rules(ml.lint_tex_text(tex).gate)


def test_fix_is_mechanical_and_logs(demo, tmp_path, pairs_file):
    src = (demo / "bad_main.tex").read_text(encoding="utf-8")
    fixed, notes = ml.fix_tex_text(src, log=True)
    assert notes
    rules = _rules(ml.lint_tex_text(fixed).gate)
    for r in ("placement", "float-barrier", "table-width-bound", "placeins", "caption-length",
              "graphic-overflow"):
        assert r not in rules
    assert "% scholar-studio: caption commentary moved here" in fixed
    assert "colours indicate the different groups" in fixed  # moved, never deleted
    cats = {r["category"] for r in read_jsonl(pairs_file)}
    assert {"table_margin", "caption_conciseness"} <= cats


def test_split_caption_keeps_two_sentences():
    kept, excess = ml.split_caption("One short sentence. A second one here. A third.", "figure")
    assert kept == "One short sentence. A second one here." and excess == "A third."


def test_docx_gate_and_fix(tmp_path):
    from docx import Document
    from docx.shared import Inches

    doc = Document()
    doc.add_paragraph("The results are summarised (Table 1).")
    t = doc.add_table(rows=2, cols=4)
    for c in t.columns:
        for cell in c.cells:
            cell.width = Inches(2.2)
    from docx.oxml.ns import qn

    for gc in t._tbl.tblGrid.findall(qn("w:gridCol")):
        gc.set(qn("w:w"), str(int(2.2 * 1440)))
    doc.add_paragraph("Table 1. Results.")
    p = tmp_path / "m.docx"
    doc.save(str(p))
    rules = _rules(ml.lint_docx(p).gate)
    assert {"table-autofit", "table-width", "bare-callout"} <= rules
    ml.fix_docx(p)
    rules = _rules(ml.lint_docx(p).gate)
    assert "table-autofit" not in rules and "table-width" not in rules
