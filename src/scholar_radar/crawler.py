"""Multi-source crawler: OpenAlex, arXiv, Semantic Scholar, Crossref, lab RSS/Atom feeds, local JSONL.

Stdlib only (urllib + xml.etree). Every network source is optional: failures are logged and the
remaining sources continue, so a daily run never fails because one API is down.
"""

from __future__ import annotations

import datetime as dt
import gzip
import hashlib
import html
import json
import logging
import os
import re
import time
import urllib.error
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
import zlib
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from . import USER_AGENT
from .watchlist import match_orgs

log = logging.getLogger(__name__)

_sleep = time.sleep  # patched in tests
ARXIV_DELAY = 3.2
SEEN_CAP = 10_000

OPENALEX_SELECT = ("id,title,authorships,primary_location,publication_date,abstract_inverted_index,"
                   "doi,open_access,cited_by_count")


# --------------------------------------------------------------------------- HTTP
class HttpError(RuntimeError):
    pass


def _decode_body(raw: bytes, encoding: str | None) -> bytes:
    enc = (encoding or "").lower()
    if enc == "gzip" or raw[:2] == b"\x1f\x8b":
        return gzip.decompress(raw)
    if enc == "deflate":
        try:
            return zlib.decompress(raw)
        except zlib.error:
            return zlib.decompress(raw, -zlib.MAX_WBITS)
    return raw


def _retry_after(value: str | None, attempt: int) -> float:
    if value:
        try:
            return min(float(value), 60.0)
        except ValueError:
            pass
    return min(2.0 ** attempt, 30.0)


def http_get(url: str, headers: dict | None = None, retries: int = 3, timeout: float = 20.0) -> bytes:
    """GET with polite User-Agent, 429 Retry-After handling and exponential backoff on 5xx/network errors."""
    hdrs = {"User-Agent": USER_AGENT, "Accept-Encoding": "gzip, deflate"}
    hdrs.update(headers or {})
    last_exc: Exception | None = None
    for attempt in range(retries + 1):
        req = urllib.request.Request(url, headers=hdrs)
        try:
            with urllib.request.urlopen(req, timeout=timeout) as resp:
                return _decode_body(resp.read(), resp.headers.get("Content-Encoding"))
        except urllib.error.HTTPError as exc:
            last_exc = exc
            if exc.code == 429 or exc.code >= 500:
                if attempt < retries:
                    wait = _retry_after(exc.headers.get("Retry-After") if exc.headers else None, attempt)
                    log.info("HTTP %s from %s; retrying in %.1fs", exc.code, _host(url), wait)
                    _sleep(wait)
                    continue
            raise HttpError(f"HTTP {exc.code} for {_host(url)}") from exc
        except (urllib.error.URLError, TimeoutError, ConnectionError) as exc:
            last_exc = exc
            if attempt < retries:
                _sleep(min(2.0 ** attempt, 30.0))
                continue
    raise HttpError(f"Request failed for {_host(url)}: {last_exc}")


def http_post_json(url: str, payload: dict, headers: dict | None = None, timeout: float = 120.0) -> dict:
    hdrs = {"User-Agent": USER_AGENT, "Content-Type": "application/json"}
    hdrs.update(headers or {})
    req = urllib.request.Request(url, data=json.dumps(payload).encode("utf-8"), headers=hdrs, method="POST")
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return json.loads(_decode_body(resp.read(), resp.headers.get("Content-Encoding")).decode("utf-8"))


def _host(url: str) -> str:
    return urllib.parse.urlsplit(url).netloc


# --------------------------------------------------------------------------- helpers
GITHUB_RE = re.compile(r"https?://(?:www\.)?github\.com/([A-Za-z0-9_.-]+)/([A-Za-z0-9_.-]+)", re.I)
HF_RE = re.compile(r"https?://(?:www\.)?huggingface\.co/((?:datasets|spaces)/)?([A-Za-z0-9_.-]+)/([A-Za-z0-9_.-]+)", re.I)
TAG_RE = re.compile(r"<[^>]+>")
WS_RE = re.compile(r"\s+")


def clean_text(text: str | None) -> str:
    if not text:
        return ""
    text = TAG_RE.sub(" ", html.unescape(text))
    return WS_RE.sub(" ", text).strip()


def extract_links(*texts: str) -> tuple[list[str], list[str]]:
    """Return (code_links, dataset_links) found in free text (GitHub repos, HF models/datasets/spaces)."""
    code: list[str] = []
    data: list[str] = []
    blob = " ".join(t for t in texts if t)
    for owner, repo in GITHUB_RE.findall(blob):
        repo = repo.rstrip(".,);]")
        if repo.endswith(".git"):
            repo = repo[:-4]
        url = f"https://github.com/{owner}/{repo}"
        if owner.lower() not in {"orgs", "topics", "features", "about"} and url not in code:
            code.append(url)
    for prefix, owner, name in HF_RE.findall(blob):
        name = name.rstrip(".,);]")
        url = f"https://huggingface.co/{prefix}{owner}/{name}"
        if prefix.startswith("datasets"):
            if url not in data:
                data.append(url)
        elif url not in code:
            code.append(url)
    return code, data


def reconstruct_abstract(inv: dict | None) -> str:
    if not inv:
        return ""
    positions: list[tuple[int, str]] = []
    for word, idxs in inv.items():
        for i in idxs:
            positions.append((i, word))
    return " ".join(w for _, w in sorted(positions))


def norm_title(title: str) -> str:
    return re.sub(r"[^a-z0-9]+", " ", (title or "").lower()).strip()


def paper_key(p: dict) -> str:
    """Stable dedup key: DOI > arXiv id (no version) > title hash."""
    doi = (p.get("doi") or "").lower().replace("https://doi.org/", "").strip()
    if doi:
        return f"doi:{doi}"
    arx = (p.get("arxiv_id") or "").strip()
    if arx:
        return "arxiv:" + re.sub(r"v\d+$", "", arx)
    if p.get("kind") == "blog" and p.get("url"):
        return "url:" + p["url"].split("?")[0].rstrip("/")
    return "title:" + hashlib.sha1(norm_title(p.get("title", "")).encode()).hexdigest()[:16]


def make_paper(**kw) -> dict:
    p = {
        "id": "", "title": "", "authors": [], "affiliations": [], "abstract": "", "url": "", "doi": "",
        "arxiv_id": "", "published": "", "venue": "", "source": "", "kind": "paper",
        "code_links": [], "dataset_links": [], "cited_by_count": 0, "labs": [],
    }
    p.update({k: v for k, v in kw.items() if v is not None})
    p["title"] = clean_text(p["title"])
    p["abstract"] = clean_text(p["abstract"])
    code, data = extract_links(p["abstract"], p.get("url", ""), " ".join(p.get("extra_links", [])))
    p.pop("extra_links", None)
    p["code_links"] = list(dict.fromkeys(p["code_links"] + code))
    p["dataset_links"] = list(dict.fromkeys(p["dataset_links"] + data))
    p["id"] = p["id"] or paper_key(p)
    return p


# --------------------------------------------------------------------------- OpenAlex
def fetch_openalex(orgs: list[dict], subfields: list[str], since: str, max_pages: int = 2,
                   get=None) -> list[dict]:
    get = get or http_get
    ids = [o["openalex_id"] for o in orgs if o.get("openalex_id")]
    filters = [f"from_publication_date:{since}", "type:article|preprint|review"]
    if ids:
        filters.append("authorships.institutions.lineage:" + "|".join(ids[:100]))
    if subfields:
        filters.append("primary_topic.subfield.id:" + "|".join(subfields))
    params = {"filter": ",".join(filters), "per_page": "100", "select": OPENALEX_SELECT,
              "sort": "publication_date:desc"}
    if os.environ.get("OPENALEX_API_KEY"):
        params["api_key"] = os.environ["OPENALEX_API_KEY"]
    if os.environ.get("OPENALEX_MAILTO"):
        params["mailto"] = os.environ["OPENALEX_MAILTO"]
    # Cursor paging requires an API key; without one, plain page=N paging covers the first 10k results.
    use_cursor = "api_key" in params
    out: list[dict] = []
    cursor = "*"
    for page in range(1, max_pages + 1):
        if use_cursor:
            params["cursor"] = cursor
        else:
            params["page"] = str(page)
        url = "https://api.openalex.org/works?" + urllib.parse.urlencode(params, safe=":|,*")
        try:
            data = json.loads(get(url).decode("utf-8"))
        except HttpError:
            if out:  # keep what earlier pages returned
                log.warning("OpenAlex page %d failed; keeping %d works from earlier pages", page, len(out))
                break
            raise
        results = data.get("results", [])
        out.extend(parse_openalex_work(w, orgs) for w in results)
        cursor = (data.get("meta") or {}).get("next_cursor")
        if len(results) < int(params["per_page"]) or (use_cursor and not cursor):
            break
    return out


def parse_openalex_work(w: dict, orgs: list[dict]) -> dict:
    authors, affs = [], []
    lineage_ids: set[str] = set()
    for a in w.get("authorships") or []:
        name = (a.get("author") or {}).get("display_name")
        if name:
            authors.append(name)
        for inst in a.get("institutions") or []:
            if inst.get("display_name"):
                affs.append(inst["display_name"])
            for lid in inst.get("lineage") or [inst.get("id") or ""]:
                lineage_ids.add(str(lid).rsplit("/", 1)[-1])
    loc = w.get("primary_location") or {}
    src = loc.get("source") or {}
    doi = (w.get("doi") or "").replace("https://doi.org/", "")
    landing = loc.get("landing_page_url") or (f"https://doi.org/{doi}" if doi else w.get("id", ""))
    arxiv_id = ""
    m = re.search(r"arxiv\.org/(?:abs|pdf)/([0-9]{4}\.[0-9]{4,5})", landing or "")
    if m:
        arxiv_id = m.group(1)
    labs = [o["name"] for o in orgs if o.get("openalex_id") in lineage_ids]
    for name in match_orgs(affs, orgs):
        if name not in labs:
            labs.append(name)
    oa = w.get("open_access") or {}
    return make_paper(
        title=w.get("title") or "", authors=authors, affiliations=list(dict.fromkeys(affs)),
        abstract=reconstruct_abstract(w.get("abstract_inverted_index")), url=landing, doi=doi,
        arxiv_id=arxiv_id, published=w.get("publication_date") or "", venue=src.get("display_name") or "",
        source="openalex", cited_by_count=w.get("cited_by_count") or 0, labs=labs,
        extra_links=[oa.get("oa_url") or ""],
    )


# --------------------------------------------------------------------------- arXiv
ATOM = "{http://www.w3.org/2005/Atom}"
ARXIV_NS = "{http://arxiv.org/schemas/atom}"


def fetch_arxiv(categories: list[str], orgs: list[dict], since: str, max_results: int = 100,
                get=None) -> list[dict]:
    """Scan recent submissions. Categories are split into two batches with a 3.2 s pause between calls."""
    get = get or http_get
    batches = [categories[: (len(categories) + 1) // 2], categories[(len(categories) + 1) // 2:]]
    out: list[dict] = []
    for i, batch in enumerate(b for b in batches if b):
        if i:
            _sleep(ARXIV_DELAY)
        query = " OR ".join(f"cat:{c}" for c in batch)
        params = {"search_query": query, "sortBy": "submittedDate", "sortOrder": "descending",
                  "start": "0", "max_results": str(max_results)}
        url = "http://export.arxiv.org/api/query?" + urllib.parse.urlencode(params)
        out.extend(p for p in parse_arxiv_feed(get(url), orgs) if p["published"] >= since)
    return out


def parse_arxiv_feed(xml_bytes: bytes, orgs: list[dict]) -> list[dict]:
    root = ET.fromstring(xml_bytes)
    out = []
    for e in root.findall(f"{ATOM}entry"):
        raw_id = (e.findtext(f"{ATOM}id") or "").strip()
        arxiv_id = re.sub(r"v\d+$", "", raw_id.rsplit("/abs/", 1)[-1])
        authors, affs = [], []
        for a in e.findall(f"{ATOM}author"):
            authors.append((a.findtext(f"{ATOM}name") or "").strip())
            for af in a.findall(f"{ARXIV_NS}affiliation"):
                if af.text:
                    affs.append(af.text.strip())
        cats = [c.get("term") for c in e.findall(f"{ATOM}category") if c.get("term")]
        doi = (e.findtext(f"{ARXIV_NS}doi") or "").strip()
        comment = e.findtext(f"{ARXIV_NS}comment") or ""
        out.append(make_paper(
            title=e.findtext(f"{ATOM}title") or "", authors=authors, affiliations=affs,
            abstract=e.findtext(f"{ATOM}summary") or "", url=f"https://arxiv.org/abs/{arxiv_id}",
            doi=doi, arxiv_id=arxiv_id, published=(e.findtext(f"{ATOM}published") or "")[:10],
            venue="arXiv " + (cats[0] if cats else ""), source="arxiv", labs=match_orgs(affs, orgs),
            extra_links=[comment],
        ))
    return out


# --------------------------------------------------------------------------- Semantic Scholar
S2_FIELDS = "title,abstract,authors,externalIds,url,publicationDate,venue,citationCount,openAccessPdf"


def fetch_semantic_scholar(query: str, orgs: list[dict], since: str, limit: int = 100, get=None) -> list[dict]:
    get = get or http_get
    params = {"query": query, "fields": S2_FIELDS, "publicationDateOrYear": f"{since}:",
              "sort": "publicationDate:desc"}
    url = "https://api.semanticscholar.org/graph/v1/paper/search/bulk?" + urllib.parse.urlencode(params)
    headers = {}
    if os.environ.get("SEMANTIC_SCHOLAR_API_KEY"):
        headers["x-api-key"] = os.environ["SEMANTIC_SCHOLAR_API_KEY"]
    data = json.loads(get(url, headers=headers).decode("utf-8"))
    return [parse_s2_paper(p, orgs) for p in (data.get("data") or [])[:limit]]


def parse_s2_paper(p: dict, orgs: list[dict]) -> dict:
    ext = p.get("externalIds") or {}
    authors = [a.get("name", "") for a in p.get("authors") or [] if a.get("name")]
    affs = [aff for a in p.get("authors") or [] for aff in (a.get("affiliations") or [])]
    pdf = (p.get("openAccessPdf") or {}).get("url") or ""
    return make_paper(
        title=p.get("title") or "", authors=authors, affiliations=affs, abstract=p.get("abstract") or "",
        url=p.get("url") or "", doi=ext.get("DOI") or "", arxiv_id=ext.get("ArXiv") or "",
        published=p.get("publicationDate") or "", venue=p.get("venue") or "", source="semantic_scholar",
        cited_by_count=p.get("citationCount") or 0, labs=match_orgs(affs, orgs), extra_links=[pdf],
    )


# --------------------------------------------------------------------------- Crossref
def fetch_crossref(query: str, orgs: list[dict], since: str, rows: int = 50, get=None) -> list[dict]:
    get = get or http_get
    params = {"query.bibliographic": query, "filter": f"from-pub-date:{since},type:journal-article",
              "rows": str(rows), "sort": "published", "order": "desc",
              "select": "DOI,title,author,container-title,published,abstract,URL"}
    if os.environ.get("CROSSREF_MAILTO"):
        params["mailto"] = os.environ["CROSSREF_MAILTO"]
    url = "https://api.crossref.org/works?" + urllib.parse.urlencode(params)
    data = json.loads(get(url).decode("utf-8"))
    return [parse_crossref_item(it, orgs) for it in (data.get("message") or {}).get("items", [])]


def parse_crossref_item(it: dict, orgs: list[dict]) -> dict:
    authors, affs = [], []
    for a in it.get("author") or []:
        name = " ".join(x for x in (a.get("given"), a.get("family")) if x)
        if name:
            authors.append(name)
        affs.extend(af.get("name", "") for af in a.get("affiliation") or [] if af.get("name"))
    parts = ((it.get("published") or {}).get("date-parts") or [[None]])[0]
    published = "-".join(f"{int(x):02d}" if i else str(x) for i, x in enumerate(parts) if x is not None)
    if len(published) == 7:
        published += "-01"
    elif len(published) == 4:
        published += "-01-01"
    return make_paper(
        title=(it.get("title") or [""])[0], authors=authors, affiliations=affs,
        abstract=it.get("abstract") or "", url=it.get("URL") or "", doi=it.get("DOI") or "",
        published=published, venue=(it.get("container-title") or [""])[0], source="crossref",
        labs=match_orgs(affs, orgs),
    )


# --------------------------------------------------------------------------- RSS / Atom
def _parse_date(text: str) -> str:
    text = (text or "").strip()
    if not text:
        return ""
    try:
        from email.utils import parsedate_to_datetime

        return parsedate_to_datetime(text).date().isoformat()
    except (TypeError, ValueError, IndexError):
        pass
    m = re.match(r"(\d{4}-\d{2}-\d{2})", text)
    return m.group(1) if m else ""


def parse_feed(xml_bytes: bytes, lab: str) -> list[dict]:
    """Parse RSS 2.0 or Atom 1.0 into blog/release records."""
    root = ET.fromstring(xml_bytes)
    out = []
    items = root.findall("./channel/item")
    if items:
        for it in items:
            desc = it.findtext("description") or ""
            content = it.findtext("{http://purl.org/rss/1.0/modules/content/}encoded") or ""
            author = it.findtext("{http://purl.org/dc/elements/1.1/}creator") or it.findtext("author") or ""
            out.append(make_paper(
                title=it.findtext("title") or "", authors=[author.strip()] if author.strip() else [],
                affiliations=[lab], abstract=desc[:4000], url=(it.findtext("link") or "").strip(),
                published=_parse_date(it.findtext("pubDate") or it.findtext("{http://purl.org/dc/elements/1.1/}date") or ""),
                venue=f"{lab} blog", source="rss", kind="blog", labs=[lab], extra_links=[content[:20000]],
            ))
        return out
    for e in root.findall(f"{ATOM}entry"):
        link = ""
        for ln in e.findall(f"{ATOM}link"):
            if ln.get("rel", "alternate") == "alternate":
                link = ln.get("href", "")
                break
        summary = e.findtext(f"{ATOM}summary") or e.findtext(f"{ATOM}content") or ""
        authors = [(a.findtext(f"{ATOM}name") or "").strip() for a in e.findall(f"{ATOM}author")]
        out.append(make_paper(
            title=e.findtext(f"{ATOM}title") or "", authors=[a for a in authors if a], affiliations=[lab],
            abstract=summary[:4000], url=link,
            published=_parse_date(e.findtext(f"{ATOM}published") or e.findtext(f"{ATOM}updated") or ""),
            venue=f"{lab} blog", source="rss", kind="blog", labs=[lab],
            extra_links=[(e.findtext(f"{ATOM}content") or "")[:20000]],
        ))
    return out


def fetch_feeds(feeds: list[dict], since: str, get=None) -> list[dict]:
    get = get or http_get
    out: list[dict] = []
    for f in feeds:
        if not f.get("url"):
            continue
        try:
            items = parse_feed(get(f["url"], retries=1, timeout=15), f["lab"])
            out.extend(p for p in items if not p["published"] or p["published"] >= since)
        except Exception as exc:  # noqa: BLE001 - one broken feed must not stop the others
            log.warning("Feed %s failed: %s", f["url"], exc)
    return out


# --------------------------------------------------------------------------- local file
def load_jsonl_papers(path: str | Path, orgs: list[dict]) -> list[dict]:
    out = []
    for line in Path(path).read_text(encoding="utf-8").splitlines():
        if not line.strip():
            continue
        rec = json.loads(line)
        rec.setdefault("source", "file")
        p = make_paper(**rec)
        if not p["labs"]:
            p["labs"] = match_orgs(p["affiliations"], orgs)
        out.append(p)
    return out


# --------------------------------------------------------------------------- dedupe / merge
def merge_records(papers: list[dict]) -> list[dict]:
    """Collapse the same work seen via several sources (by key and by normalized title)."""
    by_key: dict[str, dict] = {}
    title_index: dict[str, str] = {}
    for p in papers:
        k = paper_key(p)
        tk = norm_title(p["title"])
        if k not in by_key and tk and tk in title_index:
            k = title_index[tk]
        if k in by_key:
            base = by_key[k]
            for field in ("abstract", "doi", "arxiv_id", "venue", "url", "published"):
                if not base.get(field) and p.get(field):
                    base[field] = p[field]
            if len(p.get("abstract", "")) > len(base.get("abstract", "")):
                base["abstract"] = p["abstract"]
            for field in ("affiliations", "labs", "code_links", "dataset_links", "authors"):
                base[field] = list(dict.fromkeys(base.get(field, []) + p.get(field, [])))
            base["cited_by_count"] = max(base.get("cited_by_count", 0), p.get("cited_by_count", 0))
            srcs = set(base["source"].split("+")) | {p["source"]}
            base["source"] = "+".join(sorted(srcs))
        else:
            by_key[k] = dict(p)
            by_key[k]["id"] = k
            if tk:
                title_index[tk] = k
    return [p for p in by_key.values() if p["title"]]


class SeenStore:
    """Rolling store of already-delivered work IDs (capped)."""

    def __init__(self, path: Path, cap: int = SEEN_CAP):
        self.path = Path(path)
        self.cap = cap
        self.entries: list[dict] = []
        if self.path.exists():
            for line in self.path.read_text(encoding="utf-8").splitlines():
                if line.strip():
                    try:
                        self.entries.append(json.loads(line))
                    except json.JSONDecodeError:
                        continue
        self._reindex()

    def _reindex(self) -> None:
        self.ids = {e["id"] for e in self.entries} | {e["alt"] for e in self.entries if e.get("alt")}

    @staticmethod
    def alt_key(p: dict) -> str:
        return "title:" + hashlib.sha1(norm_title(p["title"]).encode()).hexdigest()[:16]

    def __contains__(self, key: str) -> bool:
        return key in self.ids

    def __len__(self) -> int:
        return len(self.entries)

    def filter_new(self, papers: list[dict]) -> list[dict]:
        return [p for p in papers if p["id"] not in self.ids and self.alt_key(p) not in self.ids]

    def add(self, papers: list[dict], date: str) -> None:
        for p in papers:
            alt = self.alt_key(p)
            if p["id"] in self.ids or alt in self.ids:
                continue
            entry = {"id": p["id"], "seen": date}
            if alt != p["id"]:
                entry["alt"] = alt
            self.entries.append(entry)
            self.ids.update({p["id"], alt})
        if len(self.entries) > self.cap:
            self.entries = self.entries[-self.cap:]
            self._reindex()

    def save(self) -> None:
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self.path.write_text("".join(json.dumps(e) + "\n" for e in self.entries), encoding="utf-8")


# --------------------------------------------------------------------------- orchestration
def profile_query(profile: dict) -> str:
    """Semantic Scholar bulk / Crossref query built from profile topics and architectures."""
    terms = ['"temporal graph"', '"state space model"', '"foundation model"', "V2X",
             '"electric vehicle charging"', '"smart grid"', '"intrusion detection"', '"misbehavior detection"']
    for t in profile.get("topics", [])[:6]:
        terms.append(f'"{t}"' if " " in t else t)
    return " | ".join(dict.fromkeys(terms))


def crossref_query(profile: dict) -> str:
    words = ["electric vehicle charging", "graph neural network", "V2X security", "smart grid", "transformer"]
    return " ".join(words + profile.get("topics", [])[:3])


def crawl(source: str, watchlist: dict, profile: dict, since: str, path: str | None = None,
          get=None) -> tuple[list[dict], dict]:
    """Run one or all sources. Returns (merged papers, per-source stats {name: {count, error, seconds}})."""
    orgs = watchlist["organizations"]
    stats: dict[str, dict] = {}
    if source == "file":
        if not path:
            raise ValueError("--source file requires --path")
        t = time.time()
        papers = load_jsonl_papers(path, orgs)
        stats["file"] = {"count": len(papers), "error": None, "seconds": round(time.time() - t, 2)}
        return merge_records(papers), stats

    jobs = {
        "openalex": lambda: fetch_openalex(orgs, watchlist.get("openalex_subfields", []), since, get=get),
        "arxiv": lambda: fetch_arxiv(watchlist.get("arxiv_categories", []), orgs, since, get=get),
        "semantic_scholar": lambda: fetch_semantic_scholar(profile_query(profile), orgs, since, get=get),
        "crossref": lambda: fetch_crossref(crossref_query(profile), orgs, since, get=get),
        "rss": lambda: fetch_feeds(watchlist.get("feeds", []), since, get=get),
    }
    selected = list(jobs) if source == "auto" else [source]
    unknown = [s for s in selected if s not in jobs]
    if unknown:
        raise ValueError(f"Unknown source: {unknown}")

    def run(name: str):
        t = time.time()
        try:
            res = jobs[name]()
            return name, res, None, time.time() - t
        except Exception as exc:  # noqa: BLE001 - automatic fallback to remaining sources
            log.warning("Source %s failed: %s", name, exc)
            return name, [], str(exc)[:300], time.time() - t

    all_papers: list[dict] = []
    with ThreadPoolExecutor(max_workers=len(selected)) as pool:
        for name, res, err, secs in pool.map(run, selected):
            stats[name] = {"count": len(res), "error": err, "seconds": round(secs, 2)}
            all_papers.extend(res)
    return merge_records(all_papers), stats


def since_date(days: int, today: dt.date | None = None) -> str:
    return ((today or dt.date.today()) - dt.timedelta(days=days)).isoformat()
