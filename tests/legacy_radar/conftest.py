import json
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
SAMPLE = ROOT / "examples" / "sample_papers.jsonl"

OPENALEX_RESPONSE = {
    "meta": {"count": 1, "next_cursor": None},
    "results": [{
        "id": "https://openalex.org/W1",
        "title": "Mamba-based Forecasting of EV Charging Load",
        "authorships": [{"author": {"display_name": "Ada Example"},
                         "institutions": [{"id": "https://openalex.org/I97018004", "display_name": "Stanford University",
                                           "lineage": ["https://openalex.org/I97018004"]}]}],
        "primary_location": {"landing_page_url": "https://arxiv.org/abs/2611.99999", "source": {"display_name": "arXiv"}},
        "publication_date": "2026-11-25",
        "abstract_inverted_index": {"We": [0], "forecast": [1], "EV": [2], "charging": [3], "load": [4],
                                    "code": [5], "https://github.com/ada/mamba-ev": [6]},
        "doi": "https://doi.org/10.5555/test.1",
        "open_access": {"oa_url": None},
        "cited_by_count": 3,
    }],
}

ARXIV_FEED = b"""<?xml version="1.0" encoding="UTF-8"?>
<feed xmlns="http://www.w3.org/2005/Atom" xmlns:arxiv="http://arxiv.org/schemas/atom">
  <entry>
    <id>http://arxiv.org/abs/2611.12345v2</id>
    <published>2026-11-26T10:00:00Z</published>
    <title>Temporal Graph Networks for V2X
      Misbehavior Detection</title>
    <summary>We detect Sybil attacks with a temporal graph network. Code: https://github.com/bob/tgn-v2x.</summary>
    <author><name>Bob Example</name><arxiv:affiliation>Carnegie Mellon University</arxiv:affiliation></author>
    <category term="cs.CR"/>
  </entry>
</feed>"""

S2_RESPONSE = {"total": 1, "data": [{
    "title": "State Space Models for Smart Grid Intrusion Detection",
    "abstract": "We apply a state space model to intrusion detection in the smart grid. Data: https://huggingface.co/datasets/org/grid-ids",
    "authors": [{"name": "Cara Example"}], "externalIds": {"DOI": "10.5555/test.2"},
    "url": "https://www.semanticscholar.org/paper/abc", "publicationDate": "2026-11-24", "venue": "IEEE TSG",
    "citationCount": 0, "openAccessPdf": None}]}

CROSSREF_RESPONSE = {"status": "ok", "message": {"items": [{
    "DOI": "10.5555/test.3", "title": ["Foundation Models for Vehicle Energy Prediction"],
    "author": [{"given": "Dan", "family": "Example", "affiliation": [{"name": "Microsoft Research, Redmond"}]}],
    "container-title": ["IEEE Transactions on Intelligent Transportation Systems"],
    "published": {"date-parts": [[2026, 11, 20]]}, "abstract": "<jats:p>We study energy prediction.</jats:p>",
    "URL": "https://doi.org/10.5555/test.3"}]}}

RSS_FEED = b"""<?xml version="1.0"?><rss version="2.0"><channel><title>Lab</title>
<item><title>Introducing a new multimodal model</title><link>https://lab.example/blog/mm</link>
<description>&lt;p&gt;Weights at https://huggingface.co/lab/mm-model&lt;/p&gt;</description>
<pubDate>Wed, 25 Nov 2026 12:00:00 GMT</pubDate></item></channel></rss>"""

ATOM_FEED = b"""<?xml version="1.0" encoding="UTF-8"?><feed xmlns="http://www.w3.org/2005/Atom">
<entry><title>Accelerating graph learning</title><link rel="alternate" href="https://dev.example/blog/graph"/>
<published>2026-11-26T08:00:00Z</published><summary>See https://github.com/nv/graph-lib for code.</summary>
<author><name>Eve</name></author></entry></feed>"""


def fake_get_factory(calls=None):
    """Route fake HTTP responses by host/path; record calls."""
    calls = calls if calls is not None else []

    def get(url, headers=None, retries=3, timeout=20.0):
        calls.append((url, headers or {}))
        if "api.openalex.org/works" in url and "search=" in url:
            return json.dumps(OPENALEX_RESPONSE).encode()
        if "api.openalex.org/works" in url:
            return json.dumps(OPENALEX_RESPONSE).encode()
        if "export.arxiv.org" in url:
            return ARXIV_FEED
        if "semanticscholar.org" in url:
            return json.dumps(S2_RESPONSE).encode()
        if "api.crossref.org" in url:
            return json.dumps(CROSSREF_RESPONSE).encode()
        if "nvidia" in url:
            return ATOM_FEED
        if url.startswith("https://"):
            return RSS_FEED
        raise AssertionError(f"unexpected url {url}")

    get.calls = calls
    return get


@pytest.fixture
def fake_get():
    return fake_get_factory()


@pytest.fixture(autouse=True)
def no_real_network(monkeypatch):
    """Fail loudly if any test touches the real network."""
    import urllib.request

    def boom(*a, **k):
        raise AssertionError("real network access attempted in tests")

    monkeypatch.setattr(urllib.request, "urlopen", boom)
    for var in ("GMAIL_USER", "GMAIL_APP_PASSWORD", "RECIPIENT_EMAIL", "OPENAI_API_KEY", "ANTHROPIC_API_KEY",
                "OPENALEX_API_KEY", "SEMANTIC_SCHOLAR_API_KEY", "RESEND_API_KEY", "RESEND_FROM",
                "BREVO_API_KEY", "BREVO_SENDER"):
        monkeypatch.delenv(var, raising=False)
    from scholar_radar import crawler
    monkeypatch.setattr(crawler, "_sleep", lambda s: None)


@pytest.fixture
def watchlist_data():
    from scholar_radar.watchlist import default_watchlist
    return default_watchlist()


@pytest.fixture
def profile():
    from scholar_radar.watchlist import DEFAULT_PROFILE
    return json.loads(json.dumps(DEFAULT_PROFILE))


@pytest.fixture
def sample_papers(watchlist_data):
    from scholar_radar.crawler import load_jsonl_papers, merge_records
    return merge_records(load_jsonl_papers(SAMPLE, watchlist_data["organizations"]))
