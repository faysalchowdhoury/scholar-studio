import gzip
import io
import json
import tarfile
import urllib.parse

import pytest

from scholar_humanize import calibrator, critic
from scholar_humanize.cli import main

# 12 prose sentences of varied length, plus math, a table, a caption and a bibliography.
PROSE = [
    "We study sentence rhythm.",
    "Short sentences anchor a paragraph and make the main claim easy to find for readers.",
    "Longer sentences carry the method, the setting and the evidence that a reader needs "
    "before the next result arrives in the text.",
    "Our corpus spans many fields.",
    "Each article was parsed with the same pipeline so that the counts stay comparable "
    "across journals and publishers.",
    "We removed equations, tables and captions before counting.",
    "References were dropped as well.",
    "The resulting distribution is stable across random seeds in our tests.",
    "Mean length sits near nineteen words in this sample, which matches earlier surveys "
    "of published scientific prose in several disciplines.",
    "Variation matters more than the mean.",
    "A paragraph with one short anchor and one long explanation reads naturally.",
    "We release the profile with the code.",
]


def tex_doc(extra=""):
    body = "\n".join(PROSE)
    return (
        "\\documentclass{article}\n\\begin{document}\n\\section{Intro}\n" + body + "\n"
        "\\begin{equation} E = mc^2, and more words here that are not prose. \\end{equation}\n"
        "\\begin{table}\\caption{A caption that should never be counted at all.}"
        "\\begin{tabular}{cc} a & b \\end{tabular}\\end{table}\n" + extra +
        "\\begin{thebibliography}{9}\\bibitem{x} A. Author. A title. 2020.\\end{thebibliography}\n"
        "\\end{document}\n")


def arxiv_tarball() -> bytes:
    buf = io.BytesIO()
    with tarfile.open(fileobj=buf, mode="w:gz") as tar:
        for name, text in (("main.tex", tex_doc()), ("style.sty", "\\def\\x{1}")):
            data = text.encode()
            info = tarfile.TarInfo(name)
            info.size = len(data)
            tar.addfile(info, io.BytesIO(data))
    return buf.getvalue()


def jats_xml() -> bytes:
    paras = "".join(f"<p>{s} <xref ref-type='bibr' rid='b1'>[1]</xref></p>" for s in PROSE)
    return (
        "<article><front><article-meta><title-group><article-title>T</article-title>"
        "</title-group></article-meta></front><body><sec><title>Introduction</title>"
        f"{paras}<fig><caption><p>Figure caption that must not count at all.</p></caption></fig>"
        "<table-wrap><table><tr><td>1</td></tr></table></table-wrap>"
        "<disp-formula><tex-math>a, and b</tex-math></disp-formula></sec></body>"
        "<back><ref-list><ref id='b1'><p>Ref entry text.</p></ref></ref-list></back></article>"
    ).encode()


WORKS = {"results": [
    {"id": "https://openalex.org/W1", "doi": "https://doi.org/10.1/x",
     "primary_location": {"source": {"display_name": "Journal of Physics"}},
     "locations": [{"landing_page_url": "https://arxiv.org/abs/2101.00001v2"}]},
    {"id": "https://openalex.org/W2", "ids": {"pmcid": "https://www.ncbi.nlm.nih.gov/pmc/articles/PMC123"},
     "primary_location": {"source": {"display_name": "PLOS Biology"}}, "locations": []},
    {"id": "https://openalex.org/W3", "primary_location": {"source": {"display_name": "X"}},
     "locations": [{"landing_page_url": "https://publisher.example/a"}]},
]}


def fake_get(calls):
    def get(url, timeout):
        calls.append(url)
        if url.startswith(calibrator.OPENALEX_URL):
            return json.dumps(WORKS).encode()
        if "e-print/2101.00001" in url:
            return arxiv_tarball()
        if "PMC123/fullTextXML" in url:
            return jats_xml()
        raise OSError(f"unexpected url {url}")
    return get


def test_openalex_url_is_global_random_sample():
    url = calibrator.openalex_sample_url(100, 42)
    q = urllib.parse.parse_qs(urllib.parse.urlsplit(url).query)
    assert q["filter"] == ["is_oa:true,type:article"]
    assert q["sample"] == ["100"] and q["seed"] == ["42"] and q["per-page"] == ["100"]
    assert "issn" not in url and "journal" not in url


def test_locators():
    w1, w2, w3 = WORKS["results"]
    assert calibrator.arxiv_id(w1) == "2101.00001"
    assert calibrator.arxiv_id({"doi": "https://doi.org/10.48550/arXiv.2304.12345"}) == \
        "2304.12345"
    assert calibrator.pmcid(w2) == "PMC123"
    assert calibrator.arxiv_id(w3) is None and calibrator.pmcid(w3) is None


def test_extractors_drop_math_tables_captions_and_refs():
    srcs = calibrator.tex_sources(arxiv_tarball())
    assert len(srcs) == 1
    assert calibrator.tex_lengths(srcs) == [len(s.split()) for s in PROSE]
    gz = calibrator.tex_sources(gzip.compress(tex_doc().encode()))
    assert calibrator.tex_lengths(gz) == [len(s.split()) for s in PROSE]
    text = calibrator.jats_prose(jats_xml())
    assert "Figure caption" not in text and "Ref entry" not in text and "[1]" not in text
    assert "a, and b" not in text
    assert calibrator.plain_lengths(text) == [len(s.split()) for s in PROSE]


def test_clean_pdf_text():
    raw = ("Intro text goes here and it is prose.\nx = 3.2 + 4 / 7 (1)\n\n"
           "Figure 2: A caption line.\n\nMore prose fol-\nlows here.\nReferences\n[1] A. B. 2020.")
    out = calibrator.clean_pdf_text(raw)
    assert "caption" not in out and "[1]" not in out and "3.2" not in out
    assert "follows here." in out


def test_calibrate_openalex_sample_mocked(tmp_path):
    calls = []
    out = tmp_path / "all_journals.json"
    prof = calibrator.run_calibration(output=out, size=100, seed=42, delay=0,
                                      min_documents=2, get=fake_get(calls), log=lambda m: None)
    assert calls[0].startswith(calibrator.OPENALEX_URL) and "seed=42" in calls[0]
    saved = json.loads(out.read_text())
    assert saved == {k: v for k, v in prof.items() if k != "written_to"}
    assert saved["name"] == "all_journals" and saved["n_documents"] == 2
    assert saved["source"] == "arxiv+europepmc" and saved["n_journals"] == 2
    assert saved["skipped"] == 1
    assert sum(saved["distribution"].values()) == pytest.approx(1.0, abs=1e-6)
    expected = critic.length_distribution([len(s.split()) for s in PROSE])
    assert saved["distribution"] == pytest.approx(expected, abs=1e-3)
    # the critic now reads the calibrated targets
    assert critic.load_profile(out).distribution == pytest.approx(expected, abs=1e-3)


def test_calibrate_local_corpus_merged_and_alone(tmp_path):
    corpus = tmp_path / "papers"
    (corpus / "nature").mkdir(parents=True)
    (corpus / "ieee").mkdir()
    (corpus / "nature" / "a.tex").write_text(tex_doc())
    (corpus / "ieee" / "b.tex").write_text(tex_doc("Extra prose sentence for paper b.\n"))
    (corpus / "ieee" / "notes.txt").write_text("ignored")
    out = tmp_path / "p.json"
    merged = calibrator.run_calibration(output=out, corpus_dir=corpus, delay=0, min_documents=4,
                                        get=fake_get([]), log=lambda m: None)
    assert merged["n_documents"] == 4 and "local" in merged["source"]
    alone = calibrator.run_calibration(output=out, corpus_dir=corpus, use_openalex=False,
                                       min_documents=2, log=lambda m: None)
    assert alone["source"] == "local" and alone["sample"] is None
    assert {d["id"] for d in alone["documents"]} == {"ieee/b.tex", "nature/a.tex"}


def test_calibrate_refuses_to_overwrite_with_too_few_docs(tmp_path):
    out = tmp_path / "p.json"
    out.write_text("{}")
    with pytest.raises(ValueError, match="left unchanged"):
        calibrator.run_calibration(output=out, corpus_dir=tmp_path, use_openalex=False,
                                   log=lambda m: None)
    assert out.read_text() == "{}"


def test_calibrate_offline_falls_back_to_corpus(tmp_path):
    (tmp_path / "c").mkdir()
    for i in range(2):
        (tmp_path / "c" / f"{i}.tex").write_text(tex_doc())
    logs = []
    prof = calibrator.run_calibration(output=tmp_path / "p.json", corpus_dir=tmp_path / "c",
                                      delay=0, min_documents=2, log=logs.append)
    assert prof["source"] == "local" and any("OpenAlex unavailable" in m for m in logs)


def test_cli_calibrate(tmp_path, monkeypatch, capsys):
    monkeypatch.setattr(calibrator, "_http_get", fake_get([]))
    out = tmp_path / "all.json"
    assert main(["calibrate", "-o", str(out), "--delay", "0", "--min-documents", "2"]) == 0
    assert "Calibrated 2 documents" in capsys.readouterr().out
    assert main(["cadence", str(out.parent / "missing.tex")]) == 2
    assert main(["calibrate", "-o", str(out), "--no-openalex", "--corpus-dir",
                 str(tmp_path)]) == 2
