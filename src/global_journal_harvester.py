"""All-journal streaming harvester: OpenAlex, Crossref, Semantic Scholar, DOAJ, Europe PMC, GitHub.

Nothing is stored in bulk. Full texts are fetched one at a time (JATS XML kept in memory; PDFs
written to a ``TemporaryDirectory`` that is deleted after each work), distilled into small
statistics, and discarded.

* ``profile_journal(issn_or_name)``: top-N recent high-impact works of one journal ->
  ``presets/journals/{issn}.json`` (section order, caption word norms, citation style,
  figure/table counts, abstract/title/keyword norms, sentence-length distribution) + RAG update.
* ``stream_curriculum(batches)``: random open-access works across all disciplines ->
  human-cadence paragraphs and concise captions become *chosen* sides of DPO pairs whose
  *rejected* sides are deterministic AI-bloated paraphrases (fact-identical).
* ``harvest_own(github_user)``: the author's own public LaTeX sources on GitHub become
  style exemplars (and pairs) so training favours the author's voice.
* ``harvest_sections(issn_or_name)``: section-by-section crawl. Open-access full texts (Europe
  PMC JATS XML, Semantic Scholar S2ORC records, OpenAlex best-OA PDFs) are split into the eight
  canonical buckets (``abstract`` ... ``conclusion``) and distilled into a cached
  ``section_blueprint`` (core section count, journal ordering, order family, word share per
  section). Real sections that pass the section gate also become *chosen* sides of
  ``section_structure`` DPO pairs whose *rejected* sides drop one required element.

Set ``OPENALEX_MAILTO`` to join the OpenAlex polite pool and ``S2_API_KEY`` for Semantic Scholar.
"""

from __future__ import annotations

import gzip
import io
import json
import logging
import os
import re
import statistics
import tempfile
import time
import urllib.parse
import xml.etree.ElementTree as ET
from collections import Counter
from collections.abc import Callable
from dataclasses import dataclass, field
from datetime import UTC, datetime
from pathlib import Path

import rag_store
from scholar_humanize.replay_buffer import AIBloatExpander
from scholar_radar.crawler import http_get, reconstruct_abstract
from section_architecture import PRESET_FAMILY, classify_heading, compute_blueprint
from structural_dpo_collector import log_pair
from studio_common import DATA, GITHUB_USER, JOURNAL_PRESETS, read_json, write_json

log = logging.getLogger(__name__)
UA = {"User-Agent": "scholar-studio/0.1 (+https://github.com/faysalchowdhoury/scholar-studio)"}
OPENALEX = "https://api.openalex.org"
CROSSREF = "https://api.crossref.org"
S2 = "https://api.semanticscholar.org/graph/v1"
DOAJ = "https://doaj.org/api"
EUROPEPMC = "https://www.ebi.ac.uk/europepmc/webservices/rest"
ISSN_RE = re.compile(r"^\d{4}-?\d{3}[\dXx]$")
CURRICULUM_STATS = DATA / "curriculum_stats.json"

Getter = Callable[..., bytes]

S2_DATASETS = "https://api.semanticscholar.org/datasets/v1"
BLUEPRINT_MAX_AGE_DAYS = 30


def _mailto(url: str) -> str:
    mail = os.environ.get("OPENALEX_MAILTO")
    if mail and "openalex.org" in url:
        url += ("&" if "?" in url else "?") + "mailto=" + urllib.parse.quote(mail)
    return url


def get_json(url: str, get: Getter = http_get, headers: dict | None = None) -> dict:
    hdrs = {**UA, **(headers or {})}
    if "semanticscholar" in url and os.environ.get("S2_API_KEY"):
        hdrs["x-api-key"] = os.environ["S2_API_KEY"]
    return json.loads(get(_mailto(url), headers=hdrs).decode("utf-8"))


# --------------------------------------------------------------------------- resolution

@dataclass
class Journal:
    name: str
    issn: str
    publisher: str = ""
    openalex_id: str = ""
    works_count: int = 0
    is_oa: bool = False
    sources: list[str] = field(default_factory=list)


def normalize_issn(s: str) -> str:
    s = s.strip().upper().replace("-", "")
    return f"{s[:4]}-{s[4:]}" if len(s) == 8 else s


def resolve_journal(query: str, get: Getter = http_get) -> Journal:
    """Resolve an ISSN or journal name via OpenAlex, falling back to Crossref and DOAJ."""
    j: Journal | None = None
    try:
        if ISSN_RE.match(query.strip()):
            data = get_json(f"{OPENALEX}/sources?filter=issn:{normalize_issn(query)}", get)
        else:
            data = get_json(f"{OPENALEX}/sources?search={urllib.parse.quote(query)}&per-page=5",
                            get)
        res = sorted(data.get("results", []), key=lambda r: -(r.get("works_count") or 0))
        res = [r for r in res if r.get("type") in (None, "journal")] or res
        if res:
            r = res[0]
            j = Journal(r.get("display_name", query), r.get("issn_l") or (r.get("issn") or
                                                                         [query])[0],
                        r.get("host_organization_name") or "", r.get("id", ""),
                        r.get("works_count") or 0, bool(r.get("is_oa")), ["openalex"])
    except Exception as exc:  # noqa: BLE001
        log.warning("OpenAlex source lookup failed: %s", exc)
    if j is None and ISSN_RE.match(query.strip()):
        try:
            msg = get_json(f"{CROSSREF}/journals/{normalize_issn(query)}", get)["message"]
            j = Journal(msg.get("title", query), normalize_issn(query), msg.get("publisher", ""),
                        sources=["crossref"])
        except Exception as exc:  # noqa: BLE001
            log.warning("Crossref journal lookup failed: %s", exc)
    if j is None:
        raise LookupError(f"could not resolve journal {query!r}")
    try:  # DOAJ adds licence / OA status when the journal is listed
        d = get_json(f"{DOAJ}/search/journals/issn%3A{normalize_issn(j.issn)}", get)
        if d.get("results"):
            j.is_oa = True
            j.sources.append("doaj")
    except Exception:  # noqa: BLE001
        pass
    return j


# ----------------------------------------------------------------------------- fetching

@dataclass
class Work:
    title: str
    doi: str = ""
    year: int | None = None
    cited_by: int = 0
    abstract: str = ""
    keywords: list[str] = field(default_factory=list)
    pmcid: str = ""
    pdf_url: str = ""
    venue: str = ""
    source: str = ""


def top_works(j: Journal, n: int = 50, since_year: int | None = None,
              get: Getter = http_get) -> list[Work]:
    since_year = since_year or datetime.now(UTC).year - 3
    works: list[Work] = []
    if j.openalex_id:
        sid = j.openalex_id.rsplit("/", 1)[-1]
        url = (f"{OPENALEX}/works?filter=primary_location.source.id:{sid},"
               f"from_publication_date:{since_year}-01-01,type:article"
               f"&sort=cited_by_count:desc&per-page={min(n, 200)}"
               "&select=id,doi,title,publication_year,cited_by_count,abstract_inverted_index,"
               "ids,best_oa_location,keywords")
        try:
            for w in get_json(url, get).get("results", []):
                works.append(_openalex_work(w, j.name))
        except Exception as exc:  # noqa: BLE001
            log.warning("OpenAlex works failed: %s", exc)
    if len(works) < n and j.issn:
        try:
            url = (f"{CROSSREF}/journals/{normalize_issn(j.issn)}/works?sort=is-referenced-by-"
                   f"count&order=desc&rows={n}&filter=from-pub-date:{since_year}")
            for it in get_json(url, get)["message"].get("items", []):
                doi = (it.get("DOI") or "").lower()
                if any(w.doi == doi for w in works):
                    continue
                works.append(Work((it.get("title") or [""])[0], doi,
                                  (it.get("issued", {}).get("date-parts") or [[None]])[0][0],
                                  it.get("is-referenced-by-count", 0),
                                  re.sub(r"<[^>]+>", " ", it.get("abstract", "")).strip(),
                                  venue=j.name, source="crossref"))
        except Exception as exc:  # noqa: BLE001
            log.warning("Crossref works failed: %s", exc)
    if len(works) < n // 2:
        try:
            url = (f"{S2}/paper/search?query={urllib.parse.quote(j.name)}"
                   f"&venue={urllib.parse.quote(j.name)}&year={since_year}-"
                   "&fields=title,abstract,year,citationCount,openAccessPdf,externalIds&limit=50")
            for p in get_json(url, get).get("data", []):
                works.append(Work(p.get("title", ""), (p.get("externalIds") or {}).get("DOI", ""),
                                  p.get("year"), p.get("citationCount") or 0,
                                  p.get("abstract") or "", [],
                                  (p.get("externalIds") or {}).get("PubMedCentral", ""),
                                  (p.get("openAccessPdf") or {}).get("url", ""), j.name, "s2"))
        except Exception as exc:  # noqa: BLE001
            log.warning("Semantic Scholar failed: %s", exc)
    works.sort(key=lambda w: -w.cited_by)
    return works[:n]


def _openalex_work(w: dict, venue: str = "") -> Work:
    ids = w.get("ids") or {}
    pmcid = (ids.get("pmcid") or "").rsplit("/", 1)[-1]
    loc = w.get("best_oa_location") or {}
    return Work(w.get("title") or "", (w.get("doi") or "").replace("https://doi.org/", ""),
                w.get("publication_year"), w.get("cited_by_count") or 0,
                reconstruct_abstract(w.get("abstract_inverted_index")),
                [k.get("display_name", "") for k in (w.get("keywords") or [])], pmcid,
                loc.get("pdf_url") or "", venue, "openalex")


# ------------------------------------------------------------------------- full text

@dataclass
class FullText:
    sections: list[str] = field(default_factory=list)
    paragraphs: list[str] = field(default_factory=list)
    fig_captions: list[str] = field(default_factory=list)
    table_captions: list[str] = field(default_factory=list)
    tables: list[dict] = field(default_factory=list)
    citation_marks: list[str] = field(default_factory=list)
    n_refs: int = 0
    source: str = ""
    abstract: str = ""
    # (heading, buckets, markdown-like text) per top-level section, in document order
    section_list: list[tuple[str, list[str], str]] = field(default_factory=list)
    # paragraph index -> bucket, for section-tagged curriculum pairs
    paragraph_sections: list[str] = field(default_factory=list)

    def bucket_words(self) -> list[tuple[str, int]]:
        """Ordered (bucket, words) pairs including the abstract; input to the blueprint."""
        out = [("abstract", len(self.abstract.split()))] if self.abstract.strip() else []
        for _title, buckets, text in self.section_list:
            n = len(text.split())
            for b in buckets:
                out.append((b, n // max(1, len(buckets))))
        return out

    def section_texts(self) -> dict[str, str]:
        out = {"abstract": self.abstract} if self.abstract.strip() else {}
        for _title, buckets, text in self.section_list:
            for b in buckets:
                out[b] = (out.get(b, "") + "\n\n" + text).strip()
        return out


def _text(el) -> str:
    return " ".join("".join(el.itertext()).split()) if el is not None else ""


_JATS_SEC_TYPE = {"intro": ["introduction"], "introduction": ["introduction"],
                  "methods": ["methodology"], "materials|methods": ["methodology"],
                  "materials": ["methodology"], "results": ["results"],
                  "discussion": ["discussion"], "results|discussion": ["results", "discussion"],
                  "conclusions": ["conclusion"], "conclusion": ["conclusion"]}


def _jats_md(sec, depth: int = 0) -> list[str]:
    """Markdown-like rendering of a JATS <sec>: sub-headings, paragraphs, lists, tables."""
    out = []
    for child in sec:
        tag = child.tag
        if tag == "title" and depth:
            out.append(f"### {_text(child)}")
        elif tag == "p":
            # lists nested inside <p> are rendered as bullets after the paragraph text
            lists = list(child.iter("list"))
            txt = _text(child)
            for lst in lists:
                txt = txt.replace(_text(lst), " ")
            out.append(" ".join(txt.split()))
            for lst in lists:
                out += [f"- {_text(li)}" for li in lst.findall("list-item")]
        elif tag == "list":
            out += [f"- {_text(li)}" for li in child.findall("list-item")]
        elif tag == "sec":
            out += _jats_md(child, depth + 1)
        elif tag == "table-wrap":
            out.append(f"[table] Table: {_text(child.find('caption'))}")
        elif tag == "fig":
            out.append(f"Figure: {_text(child.find('caption'))}")
    return [x for x in out if x.strip()]


def parse_jats(xml: bytes) -> FullText:
    root = ET.fromstring(xml)
    ft = FullText(source="jats")
    ab = root.find(".//front//abstract")
    if ab is not None:
        ft.abstract = " ".join(_text(p) for p in ab.iter("p")) or _text(ab)
    body = root.find(".//body")
    if body is not None:
        ft.sections = [_text(s.find("title")) for s in body.findall("sec") if s.find("title")
                       is not None]
        for s in body.findall("sec"):
            title = _text(s.find("title"))
            buckets = classify_heading(title) or _JATS_SEC_TYPE.get(
                (s.get("sec-type") or "").lower(), [])
            md = "\n\n".join(_jats_md(s))
            ft.section_list.append((title, buckets, md))
            for p in s.iter("p"):
                if len(_text(p).split()) >= 25:
                    ft.paragraphs.append(_text(p))
                    ft.paragraph_sections.append(buckets[0] if buckets else "")
        loose = [_text(p) for p in body.findall("p") if len(_text(p).split()) >= 25]
        ft.paragraphs = loose + ft.paragraphs
        ft.paragraph_sections = [""] * len(loose) + ft.paragraph_sections
        ft.citation_marks = [_text(x) for x in body.iter("xref") if x.get("ref-type") == "bibr"]
    for fig in root.iter("fig"):
        ft.fig_captions.append(_text(fig.find("caption")))
    for tw in root.iter("table-wrap"):
        ft.table_captions.append(_text(tw.find("caption")))
        tbl = tw.find(".//table")
        info = {"columns": 0, "header_rows": 0, "footnotes": tw.find("table-wrap-foot") is not None}
        if tbl is not None:
            first = next(iter(tbl.iter("tr")), None)
            if first is not None:
                info["columns"] = sum(int(c.get("colspan", 1)) for c in first
                                      if c.tag in ("td", "th"))
            thead = tbl.find("thead")
            info["header_rows"] = len(thead.findall("tr")) if thead is not None else 1
        ft.tables.append(info)
    ft.n_refs = len(root.findall(".//ref-list/ref"))
    return ft


_PDF_HEAD = re.compile(r"^(?:(?:\d{1,2}(?:\.\d)?|[IVX]{1,4})\.?\s+)?([A-Z][A-Za-z &\-]{3,40})$")
_PDF_CAP = re.compile(r"^(Fig(?:ure)?\.?|Table)\s*\d+[.:]\s*(.+)", re.I)


def parse_pdf_bytes(data: bytes) -> FullText:
    """Extract structure from a PDF inside a temporary directory that is deleted at once."""
    import pymupdf

    ft = FullText(source="pdf")
    cur: list | None = None
    with tempfile.TemporaryDirectory(prefix="ss_pdf_") as td:
        path = Path(td) / "w.pdf"
        path.write_bytes(data)
        doc = pymupdf.open(str(path))
        try:
            for page in doc:
                for b in page.get_text("blocks"):
                    txt = " ".join(b[4].split())
                    m = _PDF_CAP.match(txt)
                    if m:
                        (ft.table_captions if m.group(1).lower().startswith("tab")
                         else ft.fig_captions).append(m.group(2))
                    elif _PDF_HEAD.match(txt) and len(txt.split()) <= 6:
                        ft.sections.append(txt)
                        buckets = classify_heading(txt)
                        if buckets == ["abstract"]:
                            cur = None
                            continue
                        cur = [txt, buckets, []]
                        ft.section_list.append(cur)  # type: ignore[arg-type]
                    elif re.match(r"^abstract\b", txt, re.I) and not ft.abstract:
                        ft.abstract = re.sub(r"^abstract[.:\s-]*", "", txt, flags=re.I)
                    elif len(txt.split()) >= 40:
                        if not ft.section_list and not ft.abstract and len(txt.split()) <= 300:
                            ft.abstract = txt  # first long block before any heading
                            continue
                        ft.paragraphs.append(txt)
                        ft.paragraph_sections.append(cur[1][0] if cur and cur[1] else "")
                        if cur is not None:
                            cur[2].append(txt)
                        ft.citation_marks += re.findall(r"\[\d+(?:[,–-]\s*\d+)*\]|\([A-Z][a-z]+"
                                                        r"(?: et al\.)?,? \d{4}\)", txt)
        finally:
            doc.close()
    ft.section_list = [(t, b, "\n\n".join(p)) for t, b, p in ft.section_list]
    return ft  # the TemporaryDirectory (and the PDF) is gone here


# --------------------------------------------------------------------------- S2ORC

def _spans(ann, key: str) -> list[tuple[int, int]]:
    raw = (ann or {}).get(key)
    if not raw:
        return []
    items = json.loads(raw) if isinstance(raw, str) else raw
    return sorted((int(x["start"]), int(x["end"])) for x in items)


def parse_s2orc(rec: dict) -> FullText:
    """Parse one Semantic Scholar S2ORC record into section buckets.

    Supports the current Datasets API layout (``content.text`` plus ``content.annotations``
    span lists for ``abstract``, ``sectionheader`` and ``paragraph``) and the legacy S2ORC
    layout (``body_text`` / ``pdf_parse.body_text`` items with ``section`` and ``text``).
    """
    ft = FullText(source="s2orc")
    content = rec.get("content") or {}
    if content.get("text"):
        text, ann = content["text"], content.get("annotations") or {}
        ab = _spans(ann, "abstract")
        if ab:
            ft.abstract = " ".join(text[s:e] for s, e in ab).strip()
        heads = [(s, " ".join(text[s:e].split())) for s, e in _spans(ann, "sectionheader")]
        paras = _spans(ann, "paragraph")
        groups: dict[int, list[str]] = {}
        for s, e in paras:
            idx = max((i for i, (h, _) in enumerate(heads) if h <= s), default=-1)
            groups.setdefault(idx, []).append(" ".join(text[s:e].split()))
        for i, (_, title) in enumerate(heads):
            ft.sections.append(title)
            ft.section_list.append((title, classify_heading(title), "\n\n".join(
                groups.get(i, []))))
    else:
        parse = rec.get("pdf_parse") or rec
        abstract = parse.get("abstract") or rec.get("abstract") or ""
        if isinstance(abstract, list):
            abstract = " ".join(a.get("text", "") for a in abstract)
        ft.abstract = abstract
        order: list[str] = []
        texts: dict[str, list[str]] = {}
        for item in parse.get("body_text") or []:
            title = item.get("section") or ""
            if title not in texts:
                order.append(title)
            texts.setdefault(title, []).append(item.get("text", ""))
        for title in order:
            ft.sections.append(title)
            ft.section_list.append((title, classify_heading(title), "\n\n".join(texts[title])))
    for _title, buckets, text in ft.section_list:
        for p in text.split("\n\n"):
            if len(p.split()) >= 25:
                ft.paragraphs.append(p)
                ft.paragraph_sections.append(buckets[0] if buckets else "")
    ft.citation_marks = re.findall(r"\[\d+(?:[,–-]\s*\d+)*\]", " ".join(ft.paragraphs))
    return ft


def iter_s2orc(source: str | Path, limit: int = 200):
    """Yield S2ORC records from a local ``.jsonl``/``.jsonl.gz`` file or an http(s) shard URL.

    Shard URLs come from ``s2orc_shard_urls()`` (needs ``S2_API_KEY``). Records are streamed and
    the stream is closed after ``limit`` records, so nothing is written to disk.
    """
    src = str(source)
    if src.startswith(("http://", "https://")):
        import urllib.request

        resp = urllib.request.urlopen(urllib.request.Request(src, headers=UA), timeout=60)
        stream = gzip.GzipFile(fileobj=resp) if src.split("?")[0].endswith(".gz") else resp
        fh = io.TextIOWrapper(stream, encoding="utf-8")
    else:
        fh = (gzip.open(src, "rt", encoding="utf-8") if src.endswith(".gz")
              else open(src, encoding="utf-8"))
    try:
        for i, line in enumerate(fh):
            if i >= limit:
                break
            line = line.strip()
            if line:
                try:
                    yield json.loads(line)
                except json.JSONDecodeError:
                    continue
    finally:
        fh.close()


def s2orc_shard_urls(get: Getter = http_get) -> list[str]:
    """Pre-signed S2ORC shard URLs of the latest release (requires ``S2_API_KEY``)."""
    if not os.environ.get("S2_API_KEY"):
        raise LookupError("S2ORC shards need a Semantic Scholar API key (set S2_API_KEY)")
    return get_json(f"{S2_DATASETS}/release/latest/dataset/s2orc", get).get("files", [])


def _venue_match(rec: dict, j: Journal) -> bool:
    venue = str(rec.get("venue") or rec.get("journal") or (rec.get("metadata") or {}).get(
        "venue") or "")
    issn = str(rec.get("issn") or "")
    if not venue and not issn:
        return True  # shard already filtered by the caller
    return (normalize_issn(issn) == normalize_issn(j.issn) if issn else
            j.name.lower() in venue.lower() or venue.lower() in j.name.lower())


def fetch_fulltext(w: Work, get: Getter = http_get, allow_pdf: bool = True) -> FullText | None:
    if w.pmcid:
        pmc = w.pmcid if w.pmcid.upper().startswith("PMC") else f"PMC{w.pmcid}"
        try:
            return parse_jats(get(f"{EUROPEPMC}/{pmc}/fullTextXML", headers=UA))
        except Exception as exc:  # noqa: BLE001
            log.info("Europe PMC failed for %s: %s", pmc, exc)
    if allow_pdf and w.pdf_url:
        try:
            data = get(w.pdf_url, headers=UA)
            if data[:4] == b"%PDF":
                return parse_pdf_bytes(data)
        except Exception as exc:  # noqa: BLE001
            log.info("PDF fetch failed for %s: %s", w.doi, exc)
    return None


# ----------------------------------------------------------------------------- distill

def canonical_section(title: str) -> str | None:
    buckets = [b for b in classify_heading(title) if b != "abstract"]
    return buckets[0] if buckets else None


def citation_style(marks: list[str], paragraphs: list[str]) -> str:
    text = " ".join(marks) + " " + " ".join(paragraphs[:30])
    numeric = len(re.findall(r"\[\d+(?:[,–\-]\s*\d+)*\]", text)) + sum(
        1 for m in marks if re.fullmatch(r"\d+(?:[,–\-]\d+)*", m.strip()))
    author_year = len(re.findall(r"[A-Z][a-z]+(?: et al\.)?,? (?:19|20)\d{2}", text))
    if numeric == 0 and author_year == 0:
        return "unknown"
    if numeric >= author_year:
        # JATS xref text drops the brackets, but the paragraph text keeps them
        bracket = len(re.findall(r"\[\d", " ".join(paragraphs[:30])))
        return "numeric-bracket" if bracket else "numeric-superscript"
    return "author-year"


def _q(values: list[float], q: float) -> float:
    if not values:
        return 0.0
    v = sorted(values)
    return float(v[min(len(v) - 1, int(round(q * (len(v) - 1))))])


def _norm(values: list[float]) -> dict:
    return {"n": len(values), "median": _q(values, 0.5), "p10": _q(values, 0.1),
            "p90": _q(values, 0.9)}


def sentence_lengths(paragraphs: list[str]) -> list[int]:
    from scholar_humanize.common import split_sentences

    out = []
    for p in paragraphs:
        for s, _ in split_sentences(p):
            n = len(s.split())
            if 3 <= n <= 90:
                out.append(n)
    return out


def distill(j: Journal, works: list[Work], texts: list[FullText]) -> dict:
    from stylometric_humanizer import distribution

    positions: dict[str, list[float]] = {}
    counts: Counter = Counter()
    for ft in texts:
        canon = [canonical_section(s) for s in ft.sections]
        seen = [c for c in canon if c]
        for i, c in enumerate(dict.fromkeys(seen)):
            counts[c] += 1
            positions.setdefault(c, []).append(i / max(1, len(seen) - 1))
    structure = sorted(counts, key=lambda c: statistics.median(positions[c]))
    fig_words = [len(c.split()) for ft in texts for c in ft.fig_captions if c]
    tab_words = [len(c.split()) for ft in texts for c in ft.table_captions if c]
    paragraphs = [p for ft in texts for p in ft.paragraphs]
    lengths = sentence_lengths(paragraphs + [w.abstract for w in works if w.abstract])
    marks = [m for ft in texts for m in ft.citation_marks]
    n_ft = max(1, len(texts))
    return {
        "issn": normalize_issn(j.issn), "journal": j.name, "publisher": j.publisher,
        "openalex_id": j.openalex_id, "open_access": j.is_oa, "sources": sorted(set(j.sources)),
        "generated": datetime.now(UTC).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "n_works": len(works), "n_fulltext": len(texts),
        "section_structure": structure,
        "section_frequency": {c: round(counts[c] / n_ft, 3) for c in structure},
        "caption_words": {"figure": _norm(fig_words), "table": _norm(tab_words)},
        "caption_limits": {
            "figure": [int(max(8, _q(fig_words, 0.1))), int(max(15, _q(fig_words, 0.9)))]
            if fig_words else [15, 35],
            "table": [int(max(4, _q(tab_words, 0.1))), int(max(8, _q(tab_words, 0.9)))]
            if tab_words else [8, 20]},
        "figures_per_paper": _norm([len(ft.fig_captions) for ft in texts]),
        "tables_per_paper": _norm([len(ft.table_captions) for ft in texts]),
        "references_per_paper": _norm([ft.n_refs for ft in texts if ft.n_refs]),
        "citation_style": citation_style(marks, paragraphs),
        "abstract_words": _norm([len(w.abstract.split()) for w in works if w.abstract]),
        "title_chars": _norm([len(w.title) for w in works if w.title]),
        "keywords": _norm([len(w.keywords) for w in works if w.keywords]),
        "sentence_length_distribution": {k: round(v, 4) for k, v in
                                         distribution(lengths).items()} if lengths else {},
        "table_format": {
            "median_columns": _q([t["columns"] for ft in texts for t in ft.tables
                                  if t["columns"]], 0.5),
            "grouped_header_share": round(sum(t["header_rows"] > 1 for ft in texts
                                              for t in ft.tables) /
                                          max(1, sum(len(ft.tables) for ft in texts)), 3),
            "footnote_share": round(sum(t["footnotes"] for ft in texts for t in ft.tables) /
                                    max(1, sum(len(ft.tables) for ft in texts)), 3)},
        "top_dois": [w.doi for w in works[:10] if w.doi],
        "section_blueprint": section_blueprint(j, texts),
    }


def section_blueprint(j: Journal, texts: list[FullText]) -> dict:
    from journal_presets import publisher_key

    fallback = PRESET_FAMILY[publisher_key(j.publisher)]
    bp = compute_blueprint([ft.bucket_words() for ft in texts], fallback=fallback)
    bp["sources"] = dict(Counter(ft.source for ft in texts))
    return bp


def profile_journal(query: str, n: int = 50, since_year: int | None = None,
                    get: Getter = http_get, out_dir: Path | None = None,
                    max_fulltext: int = 50, allow_pdf: bool = True,
                    s2orc: str | Path | None = None, s2orc_limit: int = 2000,
                    learn: bool = False, pairs_path: Path | None = None) -> tuple[Path, dict]:
    j = resolve_journal(query, get)
    works = top_works(j, n, since_year, get)
    texts = []
    for w in works[:max_fulltext]:
        ft = fetch_fulltext(w, get, allow_pdf)
        if ft:
            texts.append(ft)
            j.sources.append(ft.source)
    if s2orc:
        for rec in iter_s2orc(s2orc, s2orc_limit):
            if len(texts) >= max_fulltext * 2:
                break
            if _venue_match(rec, j):
                ft = parse_s2orc(rec)
                if ft.section_list:
                    texts.append(ft)
                    j.sources.append("s2orc")
    learned = Counter()
    if learn:
        for i, ft in enumerate(texts):
            learned.update(learn_sections(ft, {"issn": normalize_issn(j.issn), "work": i},
                                          pairs_path))
    prof = distill(j, works, texts)
    if learn:
        prof["section_pairs"] = dict(learned)
    path = write_json((out_dir or JOURNAL_PRESETS) / f"{prof['issn']}.json", prof)
    rag_store.upsert("journal_profiles", [prof["issn"]], [json.dumps(
        {k: prof[k] for k in ("journal", "section_structure", "caption_limits",
                              "citation_style", "section_blueprint")})], [{"journal": prof["journal"],
                                                      "publisher": prof["publisher"]}])
    caps = [(w, c) for w, ft in zip(works, texts) for c in ft.fig_captions[:3]]
    rag_store.upsert("captions", [f"{prof['issn']}:{i}" for i in range(len(caps))],
                     [c for _, c in caps], [{"issn": prof["issn"], "kind": "figure"}
                                            for _ in caps])
    return path, prof


# ------------------------------------------------------------------------- curriculum

def _human_paragraph_ok(p: str) -> bool:
    from stylometric_humanizer import score_text

    if not 40 <= len(p.split()) <= 220:
        return False
    score, comp, _, issues = score_text(p, "txt")
    return comp.get("cliches", 0) >= 20 and comp.get("dashes", 0) >= 10 and score >= 80


def _bloat_caption(c: str) -> str:
    tails = (" These results clearly demonstrate the superior performance of the proposed "
             "approach and highlight its potential for a wide range of real-world applications.",
             " Notably, this comprehensive comparison underscores the robustness of the method "
             "across all evaluated settings, which is consistent with our expectations.",
             " It is worth noting that the observed trends provide valuable insights into the "
             "underlying mechanisms and pave the way for future research.")
    return c.rstrip(".") + "." + tails[len(c) % len(tails)]


def learn_from_fulltext(ft: FullText, meta: dict, pairs_path: Path | None = None,
                        max_paragraphs: int = 3) -> dict:
    """Turn one full text into DPO pairs and running statistics, then forget the text."""
    expander = AIBloatExpander()
    n_p = n_c = 0
    count = len({b for b, _ in ft.bucket_words()}) or None
    for i, p in enumerate(ft.paragraphs):
        if n_p >= max_paragraphs:
            break
        if _human_paragraph_ok(p):
            sec = ft.paragraph_sections[i] if i < len(ft.paragraph_sections) else ""
            if log_pair(expander.expand(p), p, "stylometric", "curriculum",
                        {**meta, "synthetic_rejected": True}, pairs_path,
                        section=sec or None, section_count=count):
                n_p += 1
    for c in ft.fig_captions:
        if 15 <= len(c.split()) <= 35 and n_c < 2:
            if log_pair(_bloat_caption(c), c, "caption_conciseness", "curriculum",
                        {**meta, "synthetic_rejected": True}, pairs_path,
                        section_count=count):
                n_c += 1
    return {"paragraph_pairs": n_p, "caption_pairs": n_c,
            "lengths": sentence_lengths(ft.paragraphs)}


# ------------------------------------------------------------------- section learning

def _drop_sentences(text: str, rx: str) -> str:
    from manuscript_linter import SENT_SPLIT

    out = []
    for para in text.split("\n\n"):
        if para.lstrip().startswith(("#", "- ", "[table]")):
            out.append(para)
            continue
        kept = [s for s in SENT_SPLIT.split(para) if not re.search(rx, s, re.I)]
        if kept:
            out.append(" ".join(kept))
    return "\n\n".join(out)


def degrade_section(section: str, text: str, abstract: str = "") -> str | None:
    """A realistic structurally-faulty version of a real section (the DPO *rejected* side)."""
    from manuscript_linter import CUE

    if section == "abstract":
        return _drop_sentences(text, r"\d")
    if section == "introduction":
        items = re.findall(r"(?m)^\s*(?:[-*•]|\d+[.)])\s+(.+)$", text)
        if len(items) < 2:
            return None
        prose = re.sub(r"(?m)^\s*(?:[-*•]|\d+[.)])\s+.+$\n?", "", text).rstrip()
        joined = "; ".join(i.rstrip(".;") for i in items)
        return f"{prose}\n\nIn this paper we also cover {joined}."
    if section == "related_work":
        paras = [p for p in text.split("\n\n") if not p.lstrip().startswith(("#", "[table]"))]
        return "\n\n".join(paras[:-1]) if len(paras) > 1 else None
    if section == "methodology":
        return _drop_sentences(text, r"\bFig(?:ure)?s?\.?\s*\d|^Figure:")
    if section == "experimental_setup":
        return _drop_sentences(text, CUE["baseline"].pattern)
    if section == "results":
        return _drop_sentences(text, CUE["ablation"].pattern)
    if section == "discussion":
        return _drop_sentences(text, CUE["limitation"].pattern + "|" + CUE["threats"].pattern)
    if section == "conclusion":
        return abstract or None
    return None


def learn_sections(ft: FullText, meta: dict, pairs_path: Path | None = None) -> dict:
    """Real sections that pass the section gate become *chosen* sides of section pairs."""
    from manuscript_linter import lint_section

    texts = ft.section_texts()
    count = len(texts)
    got: Counter = Counter()
    for sec, text in texts.items():
        if len(text.split()) < 40:
            continue
        ctx = {"abstract": texts.get("abstract", "")}
        if not lint_section(sec, text, "md", ctx).passed:
            continue
        bad = degrade_section(sec, text, texts.get("abstract", ""))
        if not bad or bad.strip() == text.strip() or lint_section(sec, bad, "md", ctx).passed:
            continue
        if log_pair(bad, text, "section_structure", "harvest_sections",
                    {**meta, "synthetic_rejected": True}, pairs_path, section=sec,
                    section_count=count):
            got[sec] += 1
    return dict(got)


def harvest_sections(query: str, n: int = 50, max_fulltext: int = 50, allow_pdf: bool = True,
                     s2orc: str | Path | None = None, refresh: bool = False,
                     max_age_days: int = BLUEPRINT_MAX_AGE_DAYS, learn: bool = True,
                     get: Getter = http_get, out_dir: Path | None = None,
                     pairs_path: Path | None = None) -> tuple[Path, dict, bool]:
    """Section blueprint of one journal, cached in ``presets/journals/{issn}.json``.

    Returns (path, blueprint, from_cache). A cached blueprint younger than ``max_age_days`` is
    reused unless ``refresh``; otherwise the journal is re-profiled section by section.
    """
    out = out_dir or JOURNAL_PRESETS
    if ISSN_RE.match(query.strip()) and not refresh:
        path = out / f"{normalize_issn(query)}.json"
        prof = read_json(path)
        if prof and prof.get("section_blueprint"):
            try:
                made = datetime.strptime(prof["generated"], "%Y-%m-%dT%H:%M:%SZ").replace(
                    tzinfo=UTC)
                if (datetime.now(UTC) - made).days < max_age_days:
                    return path, prof["section_blueprint"], True
            except (KeyError, ValueError):
                pass
    path, prof = profile_journal(query, n=n, get=get, out_dir=out, max_fulltext=max_fulltext,
                                 allow_pdf=allow_pdf, s2orc=s2orc, learn=learn,
                                 pairs_path=pairs_path)
    return path, prof["section_blueprint"], False


def _update_stats(lengths: list[int], fig: list[int], works: int) -> dict:
    stats = read_json(CURRICULUM_STATS, {"works": 0, "sentences": 0, "length_hist": {},
                                         "fig_caption_words": {}})
    stats["works"] += works
    stats["sentences"] += len(lengths)
    for n in lengths:
        k = str(min(n, 60))
        stats["length_hist"][k] = stats["length_hist"].get(k, 0) + 1
    for n in fig:
        k = str(min(n, 80))
        stats["fig_caption_words"][k] = stats["fig_caption_words"].get(k, 0) + 1
    stats["updated"] = datetime.now(UTC).strftime("%Y-%m-%dT%H:%M:%SZ")
    write_json(CURRICULUM_STATS, stats)
    return stats


def stream_curriculum(batches: int = 1, batch_size: int = 25, get: Getter = http_get,
                      pairs_path: Path | None = None, seed: int | None = None,
                      allow_pdf: bool = False, sleep: float = 1.0) -> dict:
    """Stream random OA works (all disciplines) in batches; nothing is kept on disk."""
    totals = Counter()
    for b in range(batches):
        s = seed if seed is not None else int(time.time()) + b
        url = (f"{OPENALEX}/works?sample={batch_size}&seed={s}"
               "&filter=is_oa:true,type:article,has_abstract:true"
               "&select=id,doi,title,publication_year,abstract_inverted_index,ids,"
               "best_oa_location,primary_location")
        try:
            results = get_json(url, get).get("results", [])
        except Exception as exc:  # noqa: BLE001
            log.warning("curriculum batch %d failed: %s", b, exc)
            continue
        lengths, figs = [], []
        for w in results:
            venue = ((w.get("primary_location") or {}).get("source") or {}).get("display_name", "")
            work = _openalex_work(w, venue)
            totals["works"] += 1
            if work.abstract:
                lengths += sentence_lengths([work.abstract])
            ft = fetch_fulltext(work, get, allow_pdf)
            if not ft:
                continue
            totals["fulltext"] += 1
            got = learn_from_fulltext(ft, {"doi": work.doi, "venue": venue}, pairs_path)
            totals["paragraph_pairs"] += got["paragraph_pairs"]
            totals["caption_pairs"] += got["caption_pairs"]
            lengths += got["lengths"]
            figs += [len(c.split()) for c in ft.fig_captions if c]
            del ft  # nothing from the full text survives the step
        _update_stats(lengths, figs, len(results))
        totals["batches"] += 1
        if sleep and b < batches - 1:
            time.sleep(sleep)
    return dict(totals)


# -------------------------------------------------------------------------- own works

def harvest_own(github_user: str = GITHUB_USER, max_files: int = 40, get: Getter = http_get,
                pairs_path: Path | None = None) -> dict:
    """Learn from the author's own public .tex sources on GitHub (style exemplars + pairs)."""
    from scholar_humanize.latex_strip import strip_markup

    hdrs = {"Accept": "application/vnd.github+json"}
    if os.environ.get("GITHUB_TOKEN"):
        hdrs["Authorization"] = f"Bearer {os.environ['GITHUB_TOKEN']}"
    repos = get_json(f"https://api.github.com/users/{github_user}/repos?per_page=100&type=owner",
                     get, hdrs)
    files, totals = [], Counter()
    for r in repos:
        if r.get("fork") or r.get("private"):
            continue
        branch = r.get("default_branch", "main")
        try:
            tree = get_json(f"https://api.github.com/repos/{r['full_name']}/git/trees/{branch}"
                            "?recursive=1", get, hdrs)
        except Exception:  # noqa: BLE001
            continue
        for node in tree.get("tree", []):
            if node.get("path", "").endswith(".tex") and node.get("size", 0) > 2000:
                files.append((r["full_name"], branch, node["path"]))
    for full, branch, path in files[:max_files]:
        try:
            raw = get(f"https://raw.githubusercontent.com/{full}/{branch}/"
                      f"{urllib.parse.quote(path)}", headers=UA).decode("utf-8", "replace")
        except Exception:  # noqa: BLE001
            continue
        prose = strip_markup(raw, "tex")
        paras = [" ".join(p.split()) for p in re.split(r"\n\s*\n", prose)
                 if len(p.split()) >= 40]
        ft = FullText(paragraphs=paras, source="github")
        got = learn_from_fulltext(ft, {"repo": full, "path": path, "own": True}, pairs_path,
                                  max_paragraphs=5)
        rag_store.upsert("own_style", [f"{full}:{path}:{i}" for i in range(len(paras[:20]))],
                         paras[:20], [{"repo": full} for _ in paras[:20]])
        totals["files"] += 1
        totals["paragraph_pairs"] += got["paragraph_pairs"]
    totals["repos"] = len(repos)
    return dict(totals)
