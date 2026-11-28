from scholar_humanize.cli import main
from scholar_humanize.fact_check import compare, extract_facts

ORIG = (r"We follow \citep{smith2020,doe2021} and \citet{lee2019}. Accuracy was 91.2\% "
        r"(95\% CI [89.0, 93.1]) on Table 3, see Figure~\ref{fig:a} and $x_1 = 2$. "
        r"Code at commit a1b2c3d. \label{sec:res} Pandoc style [@kim2018].")


def test_extract_facts():
    f = extract_facts(ORIG)
    assert f["citations"] == {"smith2020": 1, "doe2021": 1, "lee2019": 1, "kim2018": 1}
    assert f["refs"]["fig:a"] == 1 and f["labels"]["sec:res"] == 1
    assert f["hashes"]["a1b2c3d"] == 1
    assert f["floats"]["table 3"] == 1
    assert "$x_1 = 2$" in f["math"]
    assert {"91.2", "89.0", "93.1", "95"} <= set(f["numbers"])
    assert "2020" not in f["numbers"]  # citation keys are not numbers


def test_parity_pass_with_rephrasing():
    edited = (r"Following \citep{smith2020,doe2021} and \citet{lee2019}, accuracy reached 91.2\% "
              r"(95\% CI [89.0, 93.1]) in Table 3. Figure~\ref{fig:a} and $x_1 = 2$ show it. "
              r"\label{sec:res} The code is at commit a1b2c3d [@kim2018].")
    assert compare(ORIG, edited) == {}


def test_parity_detects_changes():
    edited = ORIG.replace("91.2", "91.3").replace("lee2019", "lee2018").replace("$x_1 = 2$", "")
    diff = compare(ORIG, edited)
    assert diff["numbers"]["missing"] == ["91.2"] and diff["numbers"]["added"] == ["91.3"]
    assert "lee2019" in diff["citations"]["missing"]
    assert "math" in diff


def test_cli_exit_codes(tmp_path, examples, capsys):
    assert main(["verify-facts", str(examples / "sample_ai_draft.tex"),
                 str(examples / "sample_humanized.tex")]) == 0
    bad = tmp_path / "bad.tex"
    bad.write_text((examples / "sample_humanized.tex").read_text().replace("0.001", "0.01"))
    assert main(["verify-facts", str(examples / "sample_ai_draft.tex"), str(bad)]) == 1
    assert "0.001" in capsys.readouterr().out
