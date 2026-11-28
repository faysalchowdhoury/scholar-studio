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

Set ``OPENALEX_MAILTO`` to join the OpenAlex polite pool and ``S2_API_KEY`` for Semantic Scholar.
"""

from __future__ import annotations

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

CANONICAL_SECTIONS = (
    ("introduction", r"^(?:\d+\.?\s*)?introduction|^background$"),
    ("related_work", r"related work|literature review|state of the art|prior work"),
    ("methods", r"method|materials|approach|experimental (?:setup|design)|framework|model$"),
    ("data", r"^data|dataset|study area|case study"),
    ("results", r"^results?|experiments?$|evaluation|findings|performance"),
    ("discussion", r"discussion|implications|limitations"),
    ("conclusion", r"conclu|summary|outlook|future work"),
)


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


def _text(el) -> str:
    return " ".join("".join(el.itertext()).split()) if el is not None else ""


def parse_jats(xml: bytes) -> FullText:
    root = ET.fromstring(xml)
    ft = FullText(source="jats")
    body = root.find(".//body")
    if body is not None:
        ft.sections = [_text(s.find("title")) for s in body.findall("sec") if s.find("title")
                       is not None]
        ft.paragraphs = [_text(p) for p in body.iter("p") if len(_text(p).split()) >= 25]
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


_PDF_HEAD = re.compile(r"^(?:\d{1,2}(?:\.\d)?\.?\s+)?([A-Z][A-Za-z &\-]{3,40})$")
_PDF_CAP = re.compile(r"^(Fig(?:ure)?\.?|Table)\s*\d+[.:]\s*(.+)", re.I)


def parse_pdf_bytes(data: bytes) -> FullText:
    """Extract structure from a PDF inside a temporary directory that is deleted at once."""
    import pymupdf

    ft = FullText(source="pdf")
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
                    elif len(txt.split()) >= 40:
                        ft.paragraphs.append(txt)
                        ft.citation_marks += re.findall(r"\[\d+(?:[,–-]\s*\d+)*\]|\([A-Z][a-z]+"
                                                        r"(?: et al\.)?,? \d{4}\)", txt)
        finally:
            doc.close()
    return ft  # the TemporaryDirectory (and the PDF) is gone here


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
    t = title.lower().strip()
    for name, rx in CANONICAL_SECTIONS:
        if re.search(rx, t):
            return name
    return None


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
    }


def profile_journal(query: str, n: int = 50, since_year: int | None = None,
                    get: Getter = http_get, out_dir: Path | None = None,
                    max_fulltext: int = 50, allow_pdf: bool = True) -> tuple[Path, dict]:
    j = resolve_journal(query, get)
    works = top_works(j, n, since_year, get)
    texts = []
    for w in works[:max_fulltext]:
        ft = fetch_fulltext(w, get, allow_pdf)
        if ft:
            texts.append(ft)
            j.sources.append(ft.source)
    prof = distill(j, works, texts)
    path = write_json((out_dir or JOURNAL_PRESETS) / f"{prof['issn']}.json", prof)
    rag_store.upsert("journal_profiles", [prof["issn"]], [json.dumps(
        {k: prof[k] for k in ("journal", "section_structure", "caption_limits",
                              "citation_style")})], [{"journal": prof["journal"],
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
    for p in ft.paragraphs:
        if n_p >= max_paragraphs:
            break
        if _human_paragraph_ok(p):
            if log_pair(expander.expand(p), p, "stylometric", "curriculum",
                        {**meta, "synthetic_rejected": True}, pairs_path):
                n_p += 1
    for c in ft.fig_captions:
        if 15 <= len(c.split()) <= 35 and n_c < 2:
            if log_pair(_bloat_caption(c), c, "caption_conciseness", "curriculum",
                        {**meta, "synthetic_rejected": True}, pairs_path):
                n_c += 1
    return {"paragraph_pairs": n_p, "caption_pairs": n_c,
            "lengths": sentence_lengths(ft.paragraphs)}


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
