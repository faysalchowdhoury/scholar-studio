"""Cross-journal self-calibration of the sentence-length profile.

``scholar-humanize calibrate`` needs no target journal. By default it asks OpenAlex for a
reproducible random sample of open-access, peer-reviewed journal articles
(``filter=is_oa:true,type:article&sample=100&seed=42``), fetches each article's open full
text where one exists (arXiv LaTeX source, Europe PMC JATS XML, or an open PDF when
``pypdf`` is installed), strips equations, tables, captions and references, and measures
the prose. ``--corpus-dir`` adds (or, with ``--no-openalex``, replaces) a local folder of
``.tex`` and ``.pdf`` papers from any mix of journals.

Every document gets equal weight: the profile is the average of per-document bucket
shares, so one long paper cannot dominate the sample. The result is written to
``profiles/all_journals.json``, which the critic and rewriter use by default.
"""

from __future__ import annotations

import datetime as _dt
import gzip
import io
import json
import re
import statistics
import tarfile
import time
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
from collections.abc import Callable, Iterable
from dataclasses import dataclass, field
from pathlib import Path

from . import critic
from .common import coefficient_of_variation
from .latex_strip import extract_sentences, strip_captions

OPENALEX_URL = "https://api.openalex.org/works"
OPENALEX_FILTER = "is_oa:true,type:article"
ARXIV_EPRINT = "https://export.arxiv.org/e-print/{id}"
EUROPEPMC_XML = "https://www.ebi.ac.uk/europepmc/webservices/rest/{pmcid}/fullTextXML"
USER_AGENT = "scholar-humanize-calibrate/0.1"
MAX_BYTES = 25 * 1024 * 1024
MIN_DOC_SENTENCES = 10

_ARXIV_ID = re.compile(r"arxiv\.org/(?:abs|pdf)/([\w.\-/]+?\d)(?:v\d+)?(?:\.pdf)?$|"
                       r"10\.48550/arxiv\.([\w.\-/]+\d)", re.I)
_PMCID = re.compile(r"(PMC\d+)", re.I)


# ------------------------------------------------------------------------- network

def _http_get(url: str, timeout: float = 30.0) -> bytes:
    req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    with urllib.request.urlopen(req, timeout=timeout) as resp:  # noqa: S310 (https only)
        data = resp.read(MAX_BYTES + 1)
    if len(data) > MAX_BYTES:
        raise OSError(f"response from {url} exceeds {MAX_BYTES} bytes")
    return data


def openalex_sample_url(size: int = 100, seed: int = 42) -> str:
    query = {"filter": OPENALEX_FILTER, "sample": str(size), "seed": str(seed),
             "per-page": str(min(200, size)),
             "select": "id,doi,ids,primary_location,best_oa_location,locations"}
    return f"{OPENALEX_URL}?{urllib.parse.urlencode(query, safe=':,')}"


def fetch_openalex_sample(size: int = 100, seed: int = 42, timeout: float = 30.0,
                          get: Callable[[str, float], bytes] | None = None) -> list[dict]:
    get = get or _http_get
    data = json.loads(get(openalex_sample_url(size, seed), timeout))
    return list(data.get("results", []))


# -------------------------------------------------------------- full-text locating

def arxiv_id(work: dict) -> str | None:
    urls = [work.get("doi") or ""]
    for loc in [work.get("best_oa_location") or {}] + list(work.get("locations") or []):
        urls += [loc.get("landing_page_url") or "", loc.get("pdf_url") or ""]
    for u in urls:
        m = _ARXIV_ID.search(u)
        if m:
            return m.group(1) or m.group(2)
    return None


def pmcid(work: dict) -> str | None:
    raw = (work.get("ids") or {}).get("pmcid") or ""
    m = _PMCID.search(raw)
    if m:
        return m.group(1).upper()
    for loc in work.get("locations") or []:
        url = loc.get("landing_page_url") or ""
        m = _PMCID.search(url)
        if m and ("ncbi" in url or "europepmc" in url):
            return m.group(1).upper()
    return None


def pdf_url(work: dict) -> str | None:
    for loc in [work.get("best_oa_location") or {}] + list(work.get("locations") or []):
        if loc.get("pdf_url"):
            return loc["pdf_url"]
    return None


def journal_name(work: dict) -> str:
    src = ((work.get("primary_location") or {}).get("source") or {})
    return str(src.get("display_name") or "unknown")


# ------------------------------------------------------------------ text extraction

def tex_sources(blob: bytes) -> list[str]:
    """``.tex`` files from an arXiv e-print (tar, gzip'd tar, gzip'd single file or raw)."""
    try:
        with tarfile.open(fileobj=io.BytesIO(blob), mode="r:*") as tar:
            out = []
            for m in tar.getmembers()[:500]:
                if m.isfile() and m.name.lower().endswith(".tex") and m.size < 5_000_000:
                    f = tar.extractfile(m)  # read into memory only, never onto disk
                    if f is not None:
                        out.append(f.read().decode("utf-8", errors="replace"))
            return out
    except (tarfile.TarError, EOFError, OSError):
        pass
    try:
        blob = gzip.decompress(blob)
    except (OSError, EOFError):
        pass
    if blob[:5] == b"%PDF-":
        return []
    text = blob.decode("utf-8", errors="replace")
    return [text] if "\\begin{document}" in text or "\\section" in text else []


def tex_lengths(sources: Iterable[str]) -> list[int]:
    lengths: list[int] = []
    for src in sources:
        lengths += [s.n_words for s in extract_sentences(src, "tex")]
    return lengths


_JATS_SKIP = {"fig", "fig-group", "table-wrap", "table-wrap-group", "table", "disp-formula",
              "inline-formula", "tex-math", "math", "caption", "label", "fn", "fn-group",
              "ref-list", "supplementary-material", "disp-quote", "boxed-text", "graphic",
              "media", "title"}


def _local(tag: str) -> str:
    return tag.rsplit("}", 1)[-1] if isinstance(tag, str) else ""


def _jats_text(el: ET.Element) -> str:
    parts = [el.text or ""]
    for child in el:
        name = _local(child.tag)
        skip = name in _JATS_SKIP or (name == "xref" and child.get("ref-type") == "bibr")
        if not skip:
            parts.append(_jats_text(child))
        parts.append(child.tail or "")
    return "".join(parts)


def _jats_paragraphs(el: ET.Element) -> list[str]:
    name = _local(el.tag)
    if name in _JATS_SKIP:
        return []
    if name == "p":
        return [" ".join(_jats_text(el).split())]
    out: list[str] = []
    for child in el:
        out += _jats_paragraphs(child)
    return out


def jats_prose(xml_bytes: bytes) -> str:
    """Body paragraphs of a JATS article (Europe PMC), without floats, math or references."""
    root = ET.fromstring(xml_bytes)
    body = next((e for e in root.iter() if _local(e.tag) == "body"), None)
    if body is None:
        return ""
    paras = [p for p in _jats_paragraphs(body) if p]
    text = "\n\n".join(paras)
    return re.sub(r"\[\s*[\d,;\s–-]*\]|\(\s*[\d,;\s–-]+\)", "", text)


_REFS_HEADING = re.compile(r"^\s*(?:\d+\.?\s*)?(?:references|bibliography|literature cited)\s*$",
                           re.I | re.M)


def pdf_prose(pdf_bytes: bytes) -> str:
    """Plain prose from a PDF via ``pypdf`` (optional). Drops references, captions, math lines."""
    try:
        from pypdf import PdfReader
    except ImportError as e:  # pragma: no cover - depends on the optional extra
        raise RuntimeError("PDF input needs the optional extra: pip install pypdf") from e
    reader = PdfReader(io.BytesIO(pdf_bytes))
    text = "\n".join((page.extract_text() or "") for page in reader.pages)
    return clean_pdf_text(text)


def clean_pdf_text(text: str) -> str:
    m = _REFS_HEADING.search(text)
    if m:
        text = text[:m.start()]
    text = re.sub(r"(\w)-\n(\w)", r"\1\2", text)  # de-hyphenate line breaks
    keep = []
    for line in text.split("\n"):
        letters = sum(c.isalpha() for c in line)
        if line.strip() and letters < 0.6 * len(line.strip()):
            keep.append("")  # equations, table rows, page numbers
        else:
            keep.append(line)
    text = strip_captions("\n".join(keep))
    paras = re.split(r"\n\s*\n", text)
    return "\n\n".join(" ".join(p.split()) for p in paras if p.strip())


def plain_lengths(text: str) -> list[int]:
    return [s.n_words for s in extract_sentences(text, "txt")]


# ------------------------------------------------------------------------ the sample

@dataclass
class DocStats:
    id: str
    source: str
    journal: str
    lengths: list[int]

    @property
    def distribution(self) -> dict[str, float]:
        return critic.length_distribution(self.lengths)


@dataclass
class CalibrationResult:
    documents: list[DocStats] = field(default_factory=list)
    skipped: list[str] = field(default_factory=list)

    def profile(self, size: int, seed: int, use_openalex: bool) -> dict:
        docs = self.documents
        if not docs:
            raise ValueError("no usable full-text documents; profile not written")
        labels = [b[0] for b in critic.BUCKETS]
        dist = {k: round(statistics.fmean(d.distribution[k] for d in docs), 4) for k in labels}
        drift = round(1.0 - sum(dist.values()), 4)
        dist[max(dist, key=dist.get)] = round(dist[max(dist, key=dist.get)] + drift, 4)
        mean = statistics.fmean(statistics.fmean(d.lengths) for d in docs)
        cov = statistics.fmean(coefficient_of_variation(d.lengths) for d in docs)
        sources = sorted({d.source for d in docs})
        return {
            "name": "all_journals",
            "description": "Cross-journal sentence-length profile measured by "
                           "`scholar-humanize calibrate` (equal weight per document).",
            "source": "+".join(sources),
            "distribution": dist,
            "tolerance": critic.TOLERANCE,
            "mean_sentence_len": round(mean, 2),
            "target_mean": [round(mean - 0.5, 1), round(mean + 0.5, 1)],
            "burstiness_cov": round(cov, 3),
            "n_documents": len(docs),
            "n_journals": len({d.journal for d in docs}),
            "n_sentences": sum(len(d.lengths) for d in docs),
            "sample": ({"openalex_filter": OPENALEX_FILTER, "size": size, "seed": seed}
                       if use_openalex else None),
            "calibrated_at": _dt.datetime.now(_dt.UTC).strftime("%Y-%m-%dT%H:%M:%SZ"),
            "documents": [{"id": d.id, "journal": d.journal, "sentences": len(d.lengths),
                           "source": d.source} for d in docs],
        }


def _add(result: CalibrationResult, doc_id: str, source: str, journal: str,
         lengths: list[int]) -> None:
    if len(lengths) >= MIN_DOC_SENTENCES:
        result.documents.append(DocStats(doc_id, source, journal, lengths))
    else:
        result.skipped.append(f"{doc_id}: only {len(lengths)} prose sentences")


def calibrate_openalex(result: CalibrationResult, size: int = 100, seed: int = 42,
                       timeout: float = 30.0, delay: float = 1.0,
                       get: Callable[[str, float], bytes] | None = None,
                       log: Callable[[str], None] = print) -> None:
    get = get or _http_get
    works = fetch_openalex_sample(size, seed, timeout, get)
    log(f"OpenAlex: {len(works)} sampled works (seed {seed})")
    for work in works:
        wid = str(work.get("id", "?")).rsplit("/", 1)[-1]
        journal = journal_name(work)
        try:
            if (aid := arxiv_id(work)):
                lengths = tex_lengths(tex_sources(get(ARXIV_EPRINT.format(id=aid), timeout)))
                source = "arxiv"
                if not lengths and (url := pdf_url(work)):
                    lengths, source = plain_lengths(pdf_prose(get(url, timeout))), "pdf"
            elif (pmc := pmcid(work)):
                xml = get(EUROPEPMC_XML.format(pmcid=pmc), timeout)
                lengths, source = plain_lengths(jats_prose(xml)), "europepmc"
            elif (url := pdf_url(work)):
                lengths, source = plain_lengths(pdf_prose(get(url, timeout))), "pdf"
            else:
                result.skipped.append(f"{wid}: no open full text")
                continue
        except (OSError, ValueError, RuntimeError, ET.ParseError) as e:
            result.skipped.append(f"{wid}: {type(e).__name__}: {e}")
            continue
        finally:
            if delay:
                time.sleep(delay)
        _add(result, wid, source, journal, lengths)


def calibrate_corpus(result: CalibrationResult, corpus_dir: str | Path) -> None:
    root = Path(corpus_dir)
    if not root.is_dir():
        raise ValueError(f"--corpus-dir {root} is not a directory")
    for path in sorted(root.rglob("*")):
        suffix = path.suffix.lower()
        if suffix not in (".tex", ".pdf") or not path.is_file():
            continue
        name = str(path.relative_to(root)).replace("\\", "/")
        try:
            if suffix == ".tex":
                lengths = tex_lengths([path.read_text(encoding="utf-8", errors="replace")])
            else:
                lengths = plain_lengths(pdf_prose(path.read_bytes()))
        except (OSError, ValueError, RuntimeError) as e:
            result.skipped.append(f"{name}: {e}")
            continue
        _add(result, name, "local", path.parent.name or "local", lengths)


def run_calibration(output: str | Path | None = None, corpus_dir: str | Path | None = None,
                    use_openalex: bool = True, size: int = 100, seed: int = 42,
                    timeout: float = 30.0, delay: float = 1.0, min_documents: int = 5,
                    get: Callable[[str, float], bytes] | None = None,
                    log: Callable[[str], None] = print) -> dict:
    """Calibrate and write the profile. Raises ``ValueError`` (file untouched) if too few docs."""
    result = CalibrationResult()
    if use_openalex:
        try:
            calibrate_openalex(result, size, seed, timeout, delay, get, log)
        except (OSError, ValueError) as e:
            log(f"OpenAlex unavailable ({type(e).__name__}: {e}); using local corpus only")
    if corpus_dir:
        calibrate_corpus(result, corpus_dir)
    if len(result.documents) < min_documents:
        raise ValueError(f"only {len(result.documents)} usable documents (need "
                         f"{min_documents}); {output or critic.DEFAULT_PROFILE} left unchanged")
    profile = result.profile(size, seed, use_openalex)
    profile["skipped"] = len(result.skipped)
    out = Path(output) if output else critic.DEFAULT_PROFILE
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(profile, indent=2) + "\n", encoding="utf-8")
    profile["written_to"] = str(out)
    return profile
