"""Reverse-literature novelty check.

Given a candidate research plan, query OpenAlex and Semantic Scholar with its core technical
keywords, rank retrieved works by TF-IDF cosine similarity to the plan, keep the 3 closest,
report novelty distance (1 - similarity) and build a "Closest Prior Work vs. Our Proposed Method" table.
"""

from __future__ import annotations

import json
import logging
import os
import urllib.parse

from .crawler import http_get, make_paper, reconstruct_abstract
from .gap_analyzer import THREAT_MODELS, ARCHITECTURES, TfIdf, cosine, detect, doc_text, limitation_hooks

log = logging.getLogger(__name__)


def search_openalex(query: str, per_page: int = 15, get=None) -> list[dict]:
    get = get or http_get
    params = {"search": query, "per_page": str(per_page),
              "select": "id,title,authorships,publication_date,abstract_inverted_index,doi,primary_location,cited_by_count"}
    if os.environ.get("OPENALEX_API_KEY"):
        params["api_key"] = os.environ["OPENALEX_API_KEY"]
    data = json.loads(get("https://api.openalex.org/works?" + urllib.parse.urlencode(params)).decode("utf-8"))
    out = []
    for w in data.get("results", []):
        doi = (w.get("doi") or "").replace("https://doi.org/", "")
        loc = w.get("primary_location") or {}
        out.append(make_paper(
            title=w.get("title") or "", authors=[(a.get("author") or {}).get("display_name", "") for a in w.get("authorships") or []][:6],
            abstract=reconstruct_abstract(w.get("abstract_inverted_index")), doi=doi,
            url=loc.get("landing_page_url") or (f"https://doi.org/{doi}" if doi else w.get("id", "")),
            published=w.get("publication_date") or "", venue=((loc.get("source") or {}).get("display_name") or ""),
            source="openalex", cited_by_count=w.get("cited_by_count") or 0,
        ))
    return out


def search_semantic_scholar(query: str, limit: int = 15, get=None) -> list[dict]:
    get = get or http_get
    params = {"query": query, "limit": str(limit),
              "fields": "title,abstract,authors,externalIds,url,publicationDate,venue,citationCount"}
    headers = {}
    if os.environ.get("SEMANTIC_SCHOLAR_API_KEY"):
        headers["x-api-key"] = os.environ["SEMANTIC_SCHOLAR_API_KEY"]
    raw = get("https://api.semanticscholar.org/graph/v1/paper/search?" + urllib.parse.urlencode(params), headers=headers)
    out = []
    for p in json.loads(raw.decode("utf-8")).get("data") or []:
        ext = p.get("externalIds") or {}
        out.append(make_paper(
            title=p.get("title") or "", authors=[a.get("name", "") for a in p.get("authors") or []][:6],
            abstract=p.get("abstract") or "", doi=ext.get("DOI") or "", arxiv_id=ext.get("ArXiv") or "",
            url=p.get("url") or "", published=p.get("publicationDate") or "", venue=p.get("venue") or "",
            source="semantic_scholar", cited_by_count=p.get("citationCount") or 0,
        ))
    return out


def retrieve_candidates(keywords: list[str], offline_pool: list[dict] | None = None, offline: bool = False,
                        get=None) -> tuple[list[dict], str]:
    """Return (candidates, mode). Falls back to today's crawl when the APIs are unreachable or offline."""
    query = " ".join(keywords[:6])
    cands: list[dict] = []
    if not offline:
        for fn in (search_openalex, search_semantic_scholar):
            # Semantic Scholar's unauthenticated pool is tight: only query it when it is keyed or needed.
            if fn is search_semantic_scholar and len(cands) >= 8 and not os.environ.get("SEMANTIC_SCHOLAR_API_KEY"):
                continue
            try:
                cands.extend(fn(query, get=get))
            except Exception as exc:  # noqa: BLE001 - the guard degrades instead of failing the run
                log.warning("Novelty search via %s failed: %s", fn.__name__, exc)
    mode = "live" if cands else "offline"
    if not cands:
        cands = list(offline_pool or [])
    seen, uniq = set(), []
    for c in cands:
        k = c["title"].lower().strip()
        if k and k not in seen and c.get("abstract"):
            seen.add(k)
            uniq.append(c)
    return uniq, mode


def _first_sentence(text: str, limit: int = 220) -> str:
    s = (text or "").split(". ")[0].strip()
    return (s[: limit - 1] + "…") if len(s) > limit else s


def rank_prior_work(plan_text: str, candidates: list[dict], k: int = 3) -> list[dict]:
    if not candidates:
        return []
    tf = TfIdf([doc_text(c) for c in candidates] + [plan_text])
    pv = tf.transform(plan_text)
    ranked = []
    for c, v in zip(candidates, tf.doc_vectors()[:-1], strict=True):
        sim = cosine(pv, v)
        shared = sorted(set(pv) & set(v), key=lambda t: -(pv[t] * v[t]))[:5]
        ranked.append({**c, "similarity": round(sim, 3), "novelty_distance": round(1 - sim, 3), "shared_terms": shared})
    ranked.sort(key=lambda x: -x["similarity"])
    return ranked[:k]


def differentiation_table(plan: dict, priors: list[dict]) -> list[dict]:
    plan_arch = set(plan.get("architectures", []))
    plan_threats = set(plan.get("threat_models", []))
    rows = []
    for p in priors:
        text = doc_text(p)
        p_arch = set(detect(text, ARCHITECTURES))
        p_threat = set(detect(text, THREAT_MODELS))
        missing = sorted(plan_arch - p_arch) + sorted(plan_threats - p_threat)
        hooks = limitation_hooks(p.get("abstract", ""))
        diffs = []
        if missing:
            diffs.append("adds " + ", ".join(missing[:3]))
        if plan.get("domain") and plan["domain"].split(" ")[0].lower() not in text.lower():
            diffs.append(f"targets {plan['domain']}")
        diffs.append(plan.get("key_difference", "joint forecasting + attack-aware evaluation"))
        rows.append({
            "title": p["title"], "year": (p.get("published") or "")[:4], "url": p.get("url", ""),
            "authors": p.get("authors", [])[:6], "doi": p.get("doi", ""), "venue": p.get("venue", ""),
            "what_it_does": _first_sentence(p.get("abstract", "")) or "Abstract unavailable.",
            "gap": _first_sentence(hooks[0]) if hooks else ("No stated limitation; method uses " + (", ".join(sorted(p_arch)) or "a conventional pipeline")),
            "our_difference": "; ".join(diffs),
            "similarity": p.get("similarity", 0.0), "novelty_distance": p.get("novelty_distance", 1.0),
        })
    return rows


def check_novelty(plan: dict, offline_pool: list[dict] | None = None, offline: bool = False, get=None) -> dict:
    plan_text = " ".join([plan.get("title", ""), plan.get("abstract", ""), " ".join(plan.get("keywords", []))])
    cands, mode = retrieve_candidates(plan.get("keywords", []), offline_pool, offline, get)
    priors = rank_prior_work(plan_text, cands)
    table = differentiation_table(plan, priors)
    min_dist = min((r["novelty_distance"] for r in table), default=1.0)
    verdict = ("clear" if min_dist >= 0.75 else "moderate overlap - sharpen contribution" if min_dist >= 0.55
               else "high overlap - pivot recommended")
    return {"mode": mode, "query": " ".join(plan.get("keywords", [])[:6]), "candidates_considered": len(cands),
            "closest": table, "min_novelty_distance": round(min_dist, 3), "verdict": verdict}
