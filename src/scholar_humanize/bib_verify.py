"""BibTeX hallucination check against Crossref and arXiv (stdlib networking only)."""

from __future__ import annotations

import json
import re
import urllib.error
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
from dataclasses import dataclass, field
from pathlib import Path

USER_AGENT = "scholar-humanize/0.1 (+https://github.com/faysalchowdhoury/scholar-humanize)"
CROSSREF = "https://api.crossref.org/works/"
ARXIV = "http://export.arxiv.org/api/query?id_list="
ATOM = "{http://www.w3.org/2005/Atom}"


@dataclass
class BibEntry:
    key: str
    entry_type: str
    fields: dict[str, str] = field(default_factory=dict)
    line: int = 0


@dataclass
class BibResult:
    key: str
    status: str  # OK | MISMATCH | NOT_FOUND | UNREACHABLE | UNVERIFIED | MISSING_KEY
    detail: str = ""


def parse_bibtex(text: str) -> list[BibEntry]:
    entries: list[BibEntry] = []
    for m in re.finditer(r"@(\w+)\s*\{\s*([^,\s]+)\s*,", text):
        etype = m.group(1).lower()
        if etype in {"comment", "preamble", "string"}:
            continue
        depth, i = 1, m.end()
        while i < len(text) and depth:
            depth += {"{": 1, "}": -1}.get(text[i], 0)
            i += 1
        body = text[m.end():i - 1]
        fields: dict[str, str] = {}
        j = 0
        for fm in re.finditer(r"(\w[\w-]*)\s*=\s*", body):
            if fm.start() < j:
                continue
            name, k = fm.group(1).lower(), fm.end()
            if k < len(body) and body[k] == "{":
                d, k2 = 1, k + 1
                while k2 < len(body) and d:
                    d += {"{": 1, "}": -1}.get(body[k2], 0)
                    k2 += 1
                value, j = body[k + 1:k2 - 1], k2
            elif k < len(body) and body[k] == '"':
                k2 = body.find('"', k + 1)
                value, j = body[k + 1:k2], k2 + 1
            else:
                vm = re.match(r"[^,}\n]+", body[k:])
                value = vm.group(0).strip() if vm else ""
                j = k + len(value)
            fields[name] = " ".join(value.replace("{", "").replace("}", "").split())
        entries.append(BibEntry(m.group(2), etype, fields, text.count("\n", 0, m.start()) + 1))
    return entries


def cited_keys(tex: str) -> set[str]:
    keys: set[str] = set()
    for m in re.finditer(r"\\[a-zA-Z]*cite[a-zA-Z]*\*?(?:\[[^\]]*\]){0,2}\{([^}]*)\}", tex):
        keys.update(k.strip() for k in m.group(1).split(",") if k.strip())
    for m in re.finditer(r"\[(-?@[^\]]+)\]", tex):
        keys.update(re.findall(r"@([\w:.-]*\w)", m.group(1)))
    return keys


def _tokens(title: str) -> set[str]:
    return {w for w in re.findall(r"[a-z0-9]+", title.lower()) if len(w) > 2}


def title_similarity(a: str, b: str) -> float:
    ta, tb = _tokens(a), _tokens(b)
    if not ta or not tb:
        return 0.0
    return len(ta & tb) / len(ta | tb)


def _get(url: str, timeout: float) -> bytes:
    req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    with urllib.request.urlopen(req, timeout=timeout) as resp:  # noqa: S310 (fixed hosts)
        return resp.read()


def arxiv_id(entry: BibEntry) -> str | None:
    f = entry.fields
    for cand in (f.get("eprint", ""), f.get("arxiv", ""), f.get("url", ""), f.get("journal", ""),
                 f.get("doi", "")):
        m = re.search(r"(\d{4}\.\d{4,5})(v\d+)?|([a-z\-]+(?:\.[A-Z]{2})?/\d{7})", cand)
        if m and ("arxiv" in cand.lower() or cand == f.get("eprint") or cand == f.get("arxiv")):
            return m.group(1) or m.group(3)
    return None


def verify_entry(entry: BibEntry, timeout: float = 15.0) -> BibResult:
    f = entry.fields
    title, year = f.get("title", ""), f.get("year", "")
    doi = f.get("doi", "").strip()
    doi = re.sub(r"^https?://(dx\.)?doi\.org/", "", doi)
    try:
        if doi and not doi.lower().startswith("10.48550/arxiv"):
            try:
                data = json.loads(_get(CROSSREF + urllib.parse.quote(doi), timeout))["message"]
            except urllib.error.HTTPError as e:
                if e.code == 404:
                    return BibResult(entry.key, "NOT_FOUND", f"DOI {doi} not registered")
                raise
            remote_title = " ".join((data.get("title") or [""])[0].split())
            parts = (data.get("issued") or {}).get("date-parts") or [[None]]
            remote_year = str(parts[0][0]) if parts and parts[0] and parts[0][0] else ""
            return _judge(entry.key, title, year, remote_title, remote_year, f"DOI {doi}")
        doi_arxiv = re.search(r"arxiv\.(\d{4}\.\d{4,5})", doi, re.I)
        aid = arxiv_id(entry) or (doi_arxiv.group(1) if doi_arxiv else None)
        if aid:
            root = ET.fromstring(_get(ARXIV + aid, timeout))
            node = root.find(f"{ATOM}entry")
            rtitle = node.findtext(f"{ATOM}title") if node is not None else None
            if node is None or not rtitle or node.findtext(f"{ATOM}id", "").endswith("Error"):
                return BibResult(entry.key, "NOT_FOUND", f"arXiv {aid} not found")
            published = node.findtext(f"{ATOM}published", "")[:4]
            return _judge(entry.key, title, year, " ".join(rtitle.split()), published,
                          f"arXiv {aid}", year_tolerance=1)
        if title:
            q = urllib.parse.urlencode({"query.bibliographic": title, "rows": 1})
            items = json.loads(_get(f"{CROSSREF}?{q}".replace("works/?", "works?"),
                                    timeout))["message"]["items"]
            if not items:
                return BibResult(entry.key, "NOT_FOUND", "no Crossref match for title")
            rt = " ".join((items[0].get("title") or [""])[0].split())
            sim = title_similarity(title, rt)
            if sim >= 0.8:
                return BibResult(entry.key, "OK", f"title matched Crossref ({sim:.2f}); add a DOI")
            return BibResult(entry.key, "UNVERIFIED",
                             f"closest Crossref title '{rt[:70]}' (similarity {sim:.2f})")
        return BibResult(entry.key, "UNVERIFIED", "no DOI, arXiv id or title")
    except (OSError, ValueError, KeyError, ET.ParseError) as e:
        return BibResult(entry.key, "UNREACHABLE", f"{type(e).__name__}: {e}")


def _judge(key: str, title: str, year: str, rtitle: str, ryear: str, ident: str,
           year_tolerance: int = 0) -> BibResult:
    problems = []
    sim = title_similarity(title, rtitle)
    if title and sim < 0.6:
        problems.append(f"title mismatch (similarity {sim:.2f}; registry: '{rtitle[:70]}')")
    if year and ryear and year.isdigit() and ryear.isdigit() \
            and abs(int(year) - int(ryear)) > year_tolerance:
        problems.append(f"year {year} != registry {ryear}")
    if problems:
        return BibResult(key, "MISMATCH", f"{ident}: " + "; ".join(problems))
    return BibResult(key, "OK", ident)


def verify_bib(bib_path: str | Path, tex_path: str | Path | None = None, offline: bool = False,
               timeout: float = 15.0) -> list[BibResult]:
    entries = parse_bibtex(Path(bib_path).read_text(encoding="utf-8", errors="replace"))
    results: list[BibResult] = []
    if tex_path:
        keys = {e.key for e in entries}
        tex = Path(tex_path).read_text(encoding="utf-8", errors="replace")
        for k in sorted(cited_keys(tex) - keys):
            results.append(BibResult(k, "MISSING_KEY",
                                     f"cited in {tex_path} but not in {bib_path}"))
    for e in entries:
        if offline:
            ok = e.fields.get("title") and e.fields.get("year")
            results.append(BibResult(e.key, "UNVERIFIED" if ok else "MISMATCH",
                                     "offline: fields present" if ok
                                     else "offline: missing title or year"))
        else:
            results.append(verify_entry(e, timeout))
    return results


FAILING = {"MISMATCH", "NOT_FOUND", "MISSING_KEY"}


def format_results(results: list[BibResult]) -> str:
    lines = [f"{r.status:<12} {r.key:<28} {r.detail}" for r in results]
    bad = sum(r.status in FAILING for r in results)
    lines.append(f"\n{len(results)} checked, {bad} failing")
    return "\n".join(lines)
