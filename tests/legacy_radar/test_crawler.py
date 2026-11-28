import gzip
import io
import json
import urllib.error
import urllib.request

import pytest

from scholar_radar import crawler


def test_reconstruct_abstract():
    assert crawler.reconstruct_abstract({"world": [1], "hello": [0]}) == "hello world"
    assert crawler.reconstruct_abstract(None) == ""


def test_extract_links_github_and_hf():
    code, data = crawler.extract_links(
        "Code at https://github.com/foo/bar.git, model https://huggingface.co/org/model and "
        "data https://huggingface.co/datasets/org/ds).")
    assert "https://github.com/foo/bar" in code
    assert "https://huggingface.co/org/model" in code
    assert data == ["https://huggingface.co/datasets/org/ds"]


def test_openalex_parse_and_query(fake_get, watchlist_data):
    papers = crawler.fetch_openalex(watchlist_data["organizations"], ["1702"], "2026-11-20", get=fake_get)
    p = papers[0]
    assert p["title"] == "Mamba-based Forecasting of EV Charging Load"
    assert p["doi"] == "10.5555/test.1"
    assert p["arxiv_id"] == "2611.99999"
    assert "Stanford University" in p["labs"]
    assert p["code_links"] == ["https://github.com/ada/mamba-ev"]
    url = fake_get.calls[0][0]
    assert "per_page=100" in url and "authorships.institutions.lineage:" in url
    assert "select=id,title,authorships" in url and "from_publication_date:2026-11-20" in url


def test_openalex_api_key_env(monkeypatch, fake_get, watchlist_data):
    monkeypatch.setenv("OPENALEX_API_KEY", "k123")
    crawler.fetch_openalex(watchlist_data["organizations"], [], "2026-11-20", get=fake_get)
    assert "api_key=k123" in fake_get.calls[0][0] and "cursor=*" in fake_get.calls[0][0]


def test_openalex_pages_without_key_and_keeps_partial(watchlist_data):
    from tests.legacy_radar.conftest import OPENALEX_RESPONSE
    full = {"meta": {}, "results": OPENALEX_RESPONSE["results"] * 100}
    calls = []

    def get(url, **kw):
        calls.append(url)
        if "page=2" in url:
            raise crawler.HttpError("HTTP 401 for api.openalex.org")
        return json.dumps(full).encode()

    papers = crawler.fetch_openalex(watchlist_data["organizations"], [], "2026-11-20", max_pages=3, get=get)
    assert len(papers) == 100
    assert "page=1" in calls[0] and "cursor" not in calls[0]


def test_arxiv_parse_and_rate_limit(monkeypatch, fake_get, watchlist_data):
    sleeps = []
    monkeypatch.setattr(crawler, "_sleep", sleeps.append)
    papers = crawler.fetch_arxiv(["cs.AI", "cs.LG", "cs.CR", "eess.SY"], watchlist_data["organizations"], "2026-11-20", get=fake_get)
    assert sleeps == [crawler.ARXIV_DELAY]
    assert len(fake_get.calls) == 2
    p = papers[0]
    assert p["arxiv_id"] == "2611.12345"
    assert p["title"] == "Temporal Graph Networks for V2X Misbehavior Detection"
    assert p["labs"] == ["Carnegie Mellon University"]
    assert p["code_links"] == ["https://github.com/bob/tgn-v2x"]


def test_semantic_scholar_with_key(monkeypatch, fake_get, watchlist_data):
    monkeypatch.setenv("SEMANTIC_SCHOLAR_API_KEY", "s2key")
    papers = crawler.fetch_semantic_scholar('"state space model"', watchlist_data["organizations"], "2026-11-20", get=fake_get)
    url, headers = fake_get.calls[0]
    assert "paper/search/bulk" in url
    assert headers == {"x-api-key": "s2key"}
    assert papers[0]["dataset_links"] == ["https://huggingface.co/datasets/org/grid-ids"]


def test_crossref_parse(fake_get, watchlist_data):
    p = crawler.fetch_crossref("grid", watchlist_data["organizations"], "2026-11-01", get=fake_get)[0]
    assert p["published"] == "2026-11-20"
    assert p["abstract"] == "We study energy prediction."
    assert p["labs"] == ["Microsoft Research"]


def test_rss_and_atom_feeds(fake_get):
    feeds = [{"lab": "OpenAI", "url": "https://openai.example/rss.xml"},
             {"lab": "NVIDIA", "url": "https://developer.nvidia.com/blog/feed"},
             {"lab": "Anthropic", "url": None}]
    items = crawler.fetch_feeds(feeds, "2026-11-20", get=fake_get)
    assert {i["labs"][0] for i in items} == {"OpenAI", "NVIDIA"}
    rss = next(i for i in items if i["labs"] == ["OpenAI"])
    assert rss["kind"] == "blog" and rss["published"] == "2026-11-25"
    assert rss["code_links"] == ["https://huggingface.co/lab/mm-model"]
    atom = next(i for i in items if i["labs"] == ["NVIDIA"])
    assert atom["url"] == "https://dev.example/blog/graph"
    assert atom["code_links"] == ["https://github.com/nv/graph-lib"]


def test_feed_failure_is_isolated(watchlist_data):
    def get(url, **kw):
        if "bad" in url:
            raise crawler.HttpError("boom")
        from tests.legacy_radar.conftest import RSS_FEED
        return RSS_FEED
    items = crawler.fetch_feeds([{"lab": "A", "url": "https://bad"}, {"lab": "B", "url": "https://good"}], "2026-01-01", get=get)
    assert len(items) == 1


class _Resp(io.BytesIO):
    def __init__(self, body, enc=None):
        super().__init__(body)
        self.headers = {"Content-Encoding": enc} if enc else {}

    def __enter__(self):
        return self

    def __exit__(self, *a):
        return False


def test_http_get_retry_after_429_then_gzip(monkeypatch):
    sleeps, attempts = [], []

    def urlopen(req, timeout=0):
        attempts.append(req.get_header("User-agent"))
        if len(attempts) == 1:
            raise urllib.error.HTTPError(req.full_url, 429, "Too Many", {"Retry-After": "7"}, None)
        return _Resp(gzip.compress(b'{"ok": 1}'), "gzip")

    monkeypatch.setattr(urllib.request, "urlopen", urlopen)
    monkeypatch.setattr(crawler, "_sleep", sleeps.append)
    assert json.loads(crawler.http_get("https://api.example/x")) == {"ok": 1}
    assert sleeps == [7.0]
    assert attempts[0].startswith("scholar-radar/")


def test_http_get_exponential_backoff_then_fail(monkeypatch):
    sleeps = []

    def urlopen(req, timeout=0):
        raise urllib.error.HTTPError(req.full_url, 503, "Unavailable", {}, None)

    monkeypatch.setattr(urllib.request, "urlopen", urlopen)
    monkeypatch.setattr(crawler, "_sleep", sleeps.append)
    with pytest.raises(crawler.HttpError):
        crawler.http_get("https://api.example/x", retries=3)
    assert sleeps == [1.0, 2.0, 4.0]


def test_http_get_404_no_retry(monkeypatch):
    def urlopen(req, timeout=0):
        raise urllib.error.HTTPError(req.full_url, 404, "Not found", {}, None)

    monkeypatch.setattr(urllib.request, "urlopen", urlopen)
    with pytest.raises(crawler.HttpError, match="404"):
        crawler.http_get("https://api.example/x")


def test_merge_records_dedupes_across_sources():
    a = crawler.make_paper(title="Same Paper", doi="10.1/x", source="openalex", affiliations=["MIT"])
    b = crawler.make_paper(title="Same  paper!", arxiv_id="2611.1", source="arxiv",
                           abstract="longer abstract https://github.com/a/b")
    merged = crawler.merge_records([a, b])
    assert len(merged) == 1
    m = merged[0]
    assert m["source"] == "arxiv+openalex"
    assert m["code_links"] == ["https://github.com/a/b"]
    assert m["arxiv_id"] == "2611.1"


def test_seen_store_filters_and_caps(tmp_path):
    store = crawler.SeenStore(tmp_path / "seen.jsonl", cap=3)
    papers = [crawler.make_paper(title=f"Paper {i}", doi=f"10.1/{i}") for i in range(5)]
    assert len(store.filter_new(papers)) == 5
    store.add(papers[:2], "2026-11-26")
    store.save()
    again = crawler.SeenStore(tmp_path / "seen.jsonl", cap=3)
    assert len(again) == 2
    assert [p["title"] for p in again.filter_new(papers)] == ["Paper 2", "Paper 3", "Paper 4"]
    # same title under a different id is still recognised
    dup = crawler.make_paper(title="Paper 0", arxiv_id="9999.0")
    assert again.filter_new([dup]) == []
    again.add(papers, "2026-11-27")
    assert len(again) == 3


def test_crawl_auto_survives_source_failure(watchlist_data, profile):
    from tests.legacy_radar.conftest import fake_get_factory
    good = fake_get_factory()

    def get(url, **kw):
        if "crossref" in url:
            raise crawler.HttpError("down")
        return good(url, **kw)

    papers, stats = crawler.crawl("auto", watchlist_data, profile, "2026-11-01", get=get)
    assert stats["crossref"]["error"]
    assert stats["openalex"]["count"] == 1 and stats["arxiv"]["count"] >= 1
    assert papers


def test_crawl_file_source(watchlist_data, profile):
    from tests.legacy_radar.conftest import SAMPLE
    papers, stats = crawler.crawl("file", watchlist_data, profile, "2026-01-01", path=str(SAMPLE))
    assert stats["file"]["count"] == 12 and len(papers) == 12
    assert any(p["labs"] for p in papers)
