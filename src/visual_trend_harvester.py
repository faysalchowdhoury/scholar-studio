"""Visual trend harvester: multi-panel figure, chart-type and table-design norms from OA full text.

Streams the same open-access works as ``global_journal_harvester`` and keeps only statistics:
panel counts, chart-type idioms (via ``scholar_viz.stream_miner``'s lexicon applied to captions),
caption length, table column counts, grouped-header and footnote shares. Idioms are critic-gated
into the scholar-viz cookbook (``state/viz``) and the running aggregates are written to
``data/visual_trends.json``.
"""

from __future__ import annotations

import re
import time
from collections import Counter
from datetime import UTC, datetime
from pathlib import Path

from global_journal_harvester import (
    OPENALEX,
    FullText,
    Getter,
    _openalex_work,
    fetch_fulltext,
    get_json,
)
from scholar_radar.crawler import http_get
from scholar_viz.stream_miner import Paper, extract_idioms
from studio_common import DATA, STATE, read_json, write_json

TRENDS = DATA / "visual_trends.json"
_PANEL = re.compile(r"\(([a-hA-H])\)|\b([a-hA-H])[,)]\s|\bpanels?\s+([a-hA-H])\b|^([A-H])\s",
                    re.M)


def panel_count(caption: str) -> int:
    letters = {next(g for g in m.groups() if g).lower() for m in _PANEL.finditer(caption)}
    return max(1, len(letters))


def caption_idioms(caption: str, venue: str = "", doi: str = "", year: int | None = None
                   ) -> list[dict]:
    paper = Paper(title=caption[:200], abstract=caption, venue=venue, doi=doi, year=year,
                  source="caption")
    out = []
    for idiom in extract_idioms(paper):
        d = idiom.to_dict()
        if panel_count(caption) > 1:
            d["topology"] = "multi-panel"
        out.append(d)
    return out


def analyse(ft: FullText, venue: str = "", doi: str = "", year: int | None = None) -> dict:
    figs = [c for c in ft.fig_captions if c]
    idioms = [i for c in figs for i in caption_idioms(c, venue, doi, year)]
    return {
        "figures": len(figs),
        "panels": [panel_count(c) for c in figs],
        "caption_words": [len(c.split()) for c in figs],
        "chart_types": [i["chart_type"] for i in idioms],
        "idioms": idioms,
        "tables": ft.tables,
        "table_caption_words": [len(c.split()) for c in ft.table_captions if c],
    }


def merge(trends: dict, a: dict) -> dict:
    t = trends
    t["works"] = t.get("works", 0) + 1
    t["figures"] = t.get("figures", 0) + a["figures"]
    t["multi_panel"] = t.get("multi_panel", 0) + sum(p > 1 for p in a["panels"])
    hist = t.setdefault("panel_hist", {})
    for p in a["panels"]:
        hist[str(min(p, 8))] = hist.get(str(min(p, 8)), 0) + 1
    ct = Counter(t.get("chart_types", {}))
    ct.update(a["chart_types"])
    t["chart_types"] = dict(ct.most_common(60))
    cw = t.setdefault("caption_word_hist", {})
    for n in a["caption_words"]:
        cw[str(min(n, 80))] = cw.get(str(min(n, 80)), 0) + 1
    tb = t.setdefault("tables", {"n": 0, "columns_hist": {}, "grouped_header": 0, "footnotes": 0})
    for info in a["tables"]:
        tb["n"] += 1
        k = str(min(info.get("columns", 0), 16))
        tb["columns_hist"][k] = tb["columns_hist"].get(k, 0) + 1
        tb["grouped_header"] += int(info.get("header_rows", 1) > 1)
        tb["footnotes"] += int(bool(info.get("footnotes")))
    t["multi_panel_share"] = round(t["multi_panel"] / max(1, t["figures"]), 3)
    t["updated"] = datetime.now(UTC).strftime("%Y-%m-%dT%H:%M:%SZ")
    return t


def feed_cookbook(idioms: list[dict], state_dir: Path | None = None) -> dict:
    """Critic-gate mined idioms into the scholar-viz cookbook (renders probe figures)."""
    from scholar_viz import continual_trainer as ct

    sdir = state_dir or (STATE / "viz")
    state = ct.load_state(sdir)
    step = int(state.get("meta", {}).get("step", 0)) + 1
    counts = ct.train_on_idioms(state, idioms, step=step, origin="caption-mined")
    state.setdefault("meta", {})["step"] = step
    ct.save_state(state, sdir)
    return dict(counts)


def stream_visual_trends(batches: int = 1, batch_size: int = 25, get: Getter = http_get,
                         seed: int | None = None, update_cookbook: bool = False,
                         out: Path | None = None, sleep: float = 1.0) -> dict:
    trends = read_json(out or TRENDS, {})
    all_idioms: list[dict] = []
    for b in range(batches):
        s = seed if seed is not None else int(time.time()) + 7 * b
        url = (f"{OPENALEX}/works?sample={batch_size}&seed={s}"
               "&filter=is_oa:true,type:article,has_pmcid:true"
               "&select=id,doi,title,publication_year,ids,best_oa_location,primary_location")
        try:
            results = get_json(url, get).get("results", [])
        except Exception:  # noqa: BLE001
            continue
        for w in results:
            venue = ((w.get("primary_location") or {}).get("source") or {}).get("display_name", "")
            work = _openalex_work(w, venue)
            ft = fetch_fulltext(work, get, allow_pdf=False)
            if not ft:
                continue
            a = analyse(ft, venue, work.doi, work.year)
            merge(trends, a)
            all_idioms += a["idioms"]
            del ft
        if sleep and b < batches - 1:
            time.sleep(sleep)
    write_json(out or TRENDS, trends)
    result = {"works": trends.get("works", 0), "idioms": len(all_idioms)}
    if update_cookbook and all_idioms:
        result["cookbook"] = feed_cookbook(all_idioms)
    return result
