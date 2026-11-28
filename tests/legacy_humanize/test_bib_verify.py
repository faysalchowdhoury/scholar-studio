import io
import json
import urllib.error

from scholar_humanize import bib_verify

ARXIV_XML = b"""<?xml version="1.0" encoding="UTF-8"?>
<feed xmlns="http://www.w3.org/2005/Atom"><entry><id>http://arxiv.org/abs/1706.03762v7</id>
<published>2017-06-12T17:57:34Z</published><title>Attention Is All You
  Need</title></entry></feed>"""


class FakeResp(io.BytesIO):
    def __enter__(self):
        return self

    def __exit__(self, *a):
        return False


def fake_urlopen(req, timeout=0):
    url = req.full_url
    if "nature14539" in url:
        return FakeResp(json.dumps({"message": {"title": ["Deep learning"],
                                                "issued": {"date-parts": [[2015, 5]]}}}).encode())
    if "10.9999" in url:
        raise urllib.error.HTTPError(url, 404, "nf", {}, None)
    if "1706.03762" in url or "1704.01212" in url:
        return FakeResp(ARXIV_XML)
    raise OSError("unexpected " + url)


def test_parse_bibtex(examples):
    entries = bib_verify.parse_bibtex((examples / "sample_refs.bib").read_text())
    keys = {e.key: e for e in entries}
    assert set(keys) == {"gilmer2017neural", "lecun2015deep", "vaswani2017attention"}
    assert keys["lecun2015deep"].fields["doi"] == "10.1038/nature14539"
    assert keys["vaswani2017attention"].fields["title"] == "Attention Is All You Need"


def test_verify_with_stubbed_network(monkeypatch, examples):
    monkeypatch.setattr(bib_verify.urllib.request, "urlopen", fake_urlopen)
    results = {r.key: r for r in bib_verify.verify_bib(examples / "sample_refs.bib",
                                                       examples / "sample_humanized.tex")}
    assert results["lecun2015deep"].status == "OK"
    assert results["vaswani2017attention"].status == "OK"
    # gilmer resolves to the stubbed "Attention" record, so the title must mismatch.
    assert results["gilmer2017neural"].status == "MISMATCH"


def test_missing_doi_and_missing_key(monkeypatch, tmp_path):
    monkeypatch.setattr(bib_verify.urllib.request, "urlopen", fake_urlopen)
    bib = tmp_path / "r.bib"
    bib.write_text("@article{fake2023, title={A Made Up Paper}, year={2023}, doi={10.9999/x}}")
    tex = tmp_path / "m.tex"
    tex.write_text(r"See \cite{fake2023,ghost2024}.")
    statuses = {r.key: r.status for r in bib_verify.verify_bib(bib, tex)}
    assert statuses == {"fake2023": "NOT_FOUND", "ghost2024": "MISSING_KEY"}


def test_unreachable_is_not_failing(tmp_path):
    bib = tmp_path / "r.bib"
    bib.write_text("@article{x, title={Deep learning}, year={2015}, doi={10.1038/nature14539}}")
    [res] = bib_verify.verify_bib(bib)  # conftest blocks the network
    assert res.status == "UNREACHABLE" and res.status not in bib_verify.FAILING


def test_title_similarity():
    assert bib_verify.title_similarity("Deep Learning", "Deep learning.") == 1.0
    assert bib_verify.title_similarity("Deep Learning", "Quantum chemistry") == 0.0
