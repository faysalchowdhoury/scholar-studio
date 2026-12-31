import shutil

import pytest
from conftest import HAS_LATEX

import build_verifier as bv
import submission_package_builder as spb
from studio_common import GateResult

LOG = r"""
./main.tex:12: Undefined control sequence.
Overfull \hbox (14.2pt too wide) in paragraph at lines 40--42
Overfull \hbox (3.0pt too wide) in alignment
LaTeX Warning: Reference `fig:x' on page 2 undefined on input line 51.
LaTeX Warning: Citation `smith2020' on page 2 undefined on input line 52.
LaTeX Warning: Float too large for page by 12.0pt on input line 60.
LaTeX Warning: There were undefined references.
"""


def test_parse_log_catches_every_blocker():
    rules = [i.rule for i in bv.parse_log(LOG)]
    for r in ("latex-error", "overfull-hbox", "undefined-ref", "undefined-cite",
              "float-too-large"):
        assert r in rules
    assert rules.count("overfull-hbox") == 2


def test_front_matter_and_limits(demo):
    tex = (demo / "main.tex").read_text(encoding="utf-8")
    fm = bv.front_matter(tex)
    assert len(fm["keywords"]) == 4 and fm["title"].startswith("Fast")
    assert not bv.check_limits(tex, "elsevier")
    long = tex.replace("reproducibility", "a; b; c; d; e; f; g; h; i")
    assert any(i.rule == "keyword-count" for i in bv.check_limits(long, "elsevier"))


@pytest.mark.skipif(not HAS_LATEX, reason="pdflatex not installed")
def test_demo_builds_with_zero_blockers(demo, tmp_path):
    work = tmp_path / "demo"
    shutil.copytree(demo, work)
    gate = bv.verify(work / "main.tex", "elsevier", png_dir=tmp_path / "png")
    assert gate.passed, gate.summary()
    assert gate.metrics["pages"] >= 2 and list((tmp_path / "png").glob("*.png"))


def test_highlight_rules():
    g = GateResult("x")
    out = spb.check_highlights(["Our V2X detector uses a GNN for anomaly detection",
                                "x" * 90, "A clear and short highlight"], g)
    rules = [i.rule for i in g.issues]
    assert rules.count("highlight-abbreviation") == 1 and "highlight-length" in rules
    assert len(out) == 3


def test_declarations_never_invent(demo):
    g = GateResult("x")
    decl = spb.declarations({"authors": [{"name": "A", "credit": ["Coding"]}]}, g)
    rules = {i.rule for i in g.issues}
    assert {"credit-role", "funding", "competing-interests", "ai-disclosure"} <= rules
    assert "[TODO:" in decl["Funding"]


def test_grammar_only_disclosure_is_opt_in():
    g = GateResult("x")
    text = spb.ai_disclosure({"ai_disclosure": "grammar-only"}, g)
    assert text == spb.GRAMMAR_ONLY_DISCLOSURE and not g.issues
    assert "[TODO:" in spb.ai_disclosure({}, g)


def test_language_editing_disclosure_says_ai_and_names_no_product():
    g = GateResult("x")
    text = spb.ai_disclosure({"ai_disclosure": "language-editing"}, g)
    assert "AI-assisted" in text and "Claude" not in text and not g.issues


def test_package_builds(demo, tmp_path):
    import json

    work = tmp_path / "demo"
    shutil.copytree(demo, work)
    sub = json.loads((work / "submission.json").read_text(encoding="utf-8"))
    (work / "main.pdf").unlink(missing_ok=True)  # compiled PDF is git-ignored; test both paths
    out, gate = spb.build(work / "submission.json", tmp_path / "pkg0")
    assert "missing-file" in {i.rule for i in gate.blocking}
    sub.pop("pdf")
    (work / "submission.json").write_text(json.dumps(sub), encoding="utf-8")
    out, gate = spb.build(work / "submission.json", tmp_path / "pkg")
    assert gate.passed, gate.summary()
    names = {p.name for p in out.iterdir()}
    assert {"declarations.md", "highlights.txt", "graphical_abstract.png", "cover_letter.md",
            "manifest.json"} <= names
    import matplotlib.image as mpimg

    h, w = mpimg.imread(str(out / "graphical_abstract.png")).shape[:2]
    assert w >= 1328 and h >= 531 and abs(w / h - 1328 / 531) < 0.01
    assert out.with_suffix(".zip").exists()
    assert "github.com/faysalchowdhoury/scholar-studio" in (out / "declarations.md").read_text(
        encoding="utf-8")
