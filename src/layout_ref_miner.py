"""Measure two norms from the literature: references per article and text between floats.

Reference counts come from OpenAlex (`referenced_works_count`, which counts only references
OpenAlex could match, so it reads slightly low). Text between floats is measured in open-access
JATS full texts from the PMC open-access dataset on AWS, found through Europe PMC search. Only
counts are stored, never article text.
"""

from __future__ import annotations

import json
import os
import re
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
from datetime import UTC, datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
NORMS = ROOT / "state" / "norms" / "layout_refs.json"
WATCHLIST = ROOT / "presets" / "journal_watchlist.json"
UA = {"User-Agent": "scholar-studio/0.2"}
EPMC = "https://www.ebi.ac.uk/europepmc/webservices/rest"
S3 = "https://pmc-oa-opendata.s3.amazonaws.com"
FLOATS = {"fig", "table-wrap", "fig-group", "table-wrap-group"}
# Fallback corpus for text between floats, since some journals have little open full text.
POOL_QUERY = '(TITLE_ABS:"traffic safety" OR TITLE_ABS:"road safety" OR TITLE_ABS:"intersection")'
MIN_SAMPLE = 20


def _get(url: str) -> bytes:
    with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=60) as r:
        return r.read()


def quantiles(values: list[int]) -> dict:
    s = sorted(values)

    def q(p: float) -> int:
        x = p * (len(s) - 1)
        i = int(x)
        return round(s[i] + (s[min(i + 1, len(s) - 1)] - s[i]) * (x - i))

    if not s:
        return {"n": 0}
    return {"n": len(s), "p10": q(0.1), "p25": q(0.25), "median": q(0.5), "p75": q(0.75)}


def reference_counts(issn: str, n: int = 200) -> list[int]:
    since = datetime.now(UTC).year - 3
    query = {"filter": f"primary_location.source.issn:{issn},type:article,"
                       f"from_publication_date:{since}-01-01",
             "select": "referenced_works_count", "per-page": str(min(n, 200)),
             "sample": str(min(n, 200)), "seed": "42"}
    key = os.environ.get("OPENALEX_API_KEY")
    if key:
        query["api_key"] = key
    data = json.loads(_get("https://api.openalex.org/works?" + urllib.parse.urlencode(query)))
    return [w["referenced_works_count"] for w in data.get("results", [])
            if w.get("referenced_works_count")]


def float_gaps(xml: bytes) -> list[int]:
    """Words of body text between each pair of consecutive figures or tables."""
    body = ET.fromstring(xml).find(".//body")
    if body is None:
        return []
    gaps: list[int] = []
    words, seen_float = 0, False

    def count(text: str | None) -> None:
        nonlocal words
        words += len(re.findall(r"[A-Za-z][A-Za-z'-]*", text or ""))

    def walk(node: ET.Element) -> None:
        nonlocal words, seen_float
        if node.tag in FLOATS:
            if seen_float:
                gaps.append(words)
            words, seen_float = 0, True
            return
        count(node.text)
        for child in node:
            walk(child)
            count(child.tail)

    walk(body)
    return gaps


def full_text(pmcid: str) -> bytes | None:
    """The newest JATS XML of an article in the PMC open-access dataset."""
    url = f"{S3}/?" + urllib.parse.urlencode({"list-type": "2", "prefix": f"{pmcid}."})
    keys = [e.text for e in ET.fromstring(_get(url)).iter() if e.tag.endswith("Key")]
    versions = [(int(m[1]), k) for k in keys
                if (m := re.fullmatch(rf"{pmcid}\.(\d+)/.+\.xml", k or ""))]
    return _get(f"{S3}/{max(versions)[1]}") if versions else None


def open_access_gaps(query: str, n: int = 40) -> list[int]:
    url = f"{EPMC}/search?" + urllib.parse.urlencode(
        {"query": f"{query} AND OPEN_ACCESS:y AND IN_EPMC:y", "format": "json",
         "pageSize": str(n), "sort": "P_PDATE_D desc"})
    gaps: list[int] = []
    for hit in json.loads(_get(url)).get("resultList", {}).get("result", []):
        if not hit.get("pmcid"):
            continue
        try:
            if xml := full_text(hit["pmcid"]):
                gaps += float_gaps(xml)
        except (OSError, ET.ParseError):
            continue
    return gaps


def mine(journals: list[str] | None = None, max_fulltext: int = 40, out: Path = NORMS) -> dict:
    journals = journals or json.loads(WATCHLIST.read_text(encoding="utf-8"))["journals"]
    old = load_norms(out)
    norms = {"updated": datetime.now(UTC).strftime("%Y-%m-%d"),
             "journals": dict(old.get("journals", {})), "pooled": dict(old.get("pooled", {}))}
    all_refs: list[int] = []
    all_gaps: list[int] = []
    for issn in (j for j in journals if re.fullmatch(r"\d{4}-\d{3}[\dXx]", j)):
        entry = dict(norms["journals"].get(issn, {}))
        for name, fetch, sink in (
                ("references", lambda i=issn: reference_counts(i), all_refs),
                ("bridge_words", lambda i=issn: open_access_gaps(f"ISSN:{i}", max_fulltext), all_gaps)):
            try:
                values = fetch()
            except (OSError, ValueError) as exc:
                print(f"{issn} {name}: {type(exc).__name__}, keeping the previous value")
                continue
            sink += values
            if len(values) >= MIN_SAMPLE:
                entry[name] = quantiles(values)
        norms["journals"][issn] = entry
    try:
        all_gaps += open_access_gaps(POOL_QUERY, max_fulltext)
    except (OSError, ValueError) as exc:
        print(f"pool: {type(exc).__name__}")
    for name, values in (("references", all_refs), ("bridge_words", all_gaps)):
        if len(values) >= MIN_SAMPLE:
            norms["pooled"][name] = quantiles(values)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(norms, indent=2) + "\n", encoding="utf-8")
    return norms


def load_norms(path: Path | None = None) -> dict:
    try:
        return json.loads((path or NORMS).read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {}


def norm(name: str, venue: str | None = None) -> tuple[dict, str]:
    """The journal's own norm when measured, else the pooled one. Returns (quantiles, source)."""
    data = load_norms()
    own = data.get("journals", {}).get(venue or "", {}).get(name)
    if own:
        return own, venue or ""
    return data.get("pooled", {}).get(name, {}), "pooled watched journals"
