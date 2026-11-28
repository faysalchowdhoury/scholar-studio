"""scholar-radar command line interface."""

from __future__ import annotations

import argparse
import datetime as dt
import json
import logging
import sys
import time
from pathlib import Path

from . import __version__, crawler, gap_analyzer, mailer, novelty_guard, plan_generator, site_builder, watchlist

log = logging.getLogger("scholar_radar")


def _today(arg: str | None) -> str:
    return arg or dt.datetime.now(dt.UTC).date().isoformat()


def _append_jsonl(path: Path, rec: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("a", encoding="utf-8") as f:
        f.write(json.dumps(rec, ensure_ascii=False) + "\n")


def _count_lines(path: Path) -> int:
    if not path.exists():
        return 0
    return sum(1 for line in path.read_text(encoding="utf-8").splitlines() if line.strip())


def ensure_state(state_dir: Path) -> None:
    state_dir.mkdir(parents=True, exist_ok=True)
    (state_dir / "daily_briefs").mkdir(exist_ok=True)
    if not (state_dir / "watched_orgs.json").exists():
        watchlist.write_json(state_dir / "watched_orgs.json", watchlist.default_watchlist())
    if not (state_dir / "researcher_profile.json").exists():
        watchlist.write_json(state_dir / "researcher_profile.json", watchlist.DEFAULT_PROFILE)
    for name in ("seen_works.jsonl", "idea_archive.jsonl", "live_metrics.jsonl"):
        (state_dir / name).touch(exist_ok=True)


def run_pipeline(source: str, state_dir: Path, docs_dir: Path, path: str | None = None, since_days: int = 3,
                 date: str | None = None, send_email: bool = False, offline_novelty: bool | None = None,
                 top_n: int = 12, get=None, use_llm: bool = True) -> dict:
    t0 = time.time()
    state_dir, docs_dir = Path(state_dir), Path(docs_dir)
    ensure_state(state_dir)
    today = _today(date)
    wl = watchlist.load_watchlist(state_dir)
    profile = watchlist.load_profile(state_dir)
    since = crawler.since_date(since_days, dt.date.fromisoformat(today))

    papers, crawl_stats = crawler.crawl(source, wl, profile, since, path=path, get=get)
    seen = crawler.SeenStore(state_dir / "seen_works.jsonl")
    new = seen.filter_new(papers)
    log.info("Crawled %d unique works, %d new since last run", len(papers), len(new))

    analysis = gap_analyzer.analyze(new, profile, wl["organizations"])
    top = analysis["scored"][:top_n]
    plan = plan_generator.synthesize_plan(analysis, profile, today)
    if use_llm:
        plan = plan_generator.maybe_polish(plan)
    else:
        plan["llm"] = {"used": False, "provider": None}
    offline = (source == "file") if offline_novelty is None else offline_novelty
    novelty = novelty_guard.check_novelty(plan, offline_pool=analysis["scored"], offline=offline, get=get)
    bib = plan_generator.bibtex_dict(top + [p for p in novelty_rows_as_papers(novelty)])
    brief = plan_generator.render_brief(plan, novelty, analysis, top, bib, profile, crawl_stats)
    handoff = plan_generator.build_handoff(plan, novelty, top, bib)

    (state_dir / "LATEST_BRIEF.md").write_text(brief, encoding="utf-8")
    (state_dir / "daily_briefs" / f"{today}.md").write_text(brief, encoding="utf-8")
    watchlist.write_json(state_dir / "latest_plan.json", handoff)

    seen.add(new, today)
    seen.save()
    _append_jsonl(state_dir / "idea_archive.jsonl", {
        "date": today, "title": plan["title"], "venues": plan["venues"], "abstract": plan["abstract"],
        "keywords": plan["keywords"], "architecture": plan["architecture"], "domain": plan["domain"],
        "gap_score": plan["gap"].get("score"), "min_novelty_distance": novelty["min_novelty_distance"],
        "novelty_verdict": novelty["verdict"],
        "top_papers": [{"id": p["id"], "title": p["title"], "url": p.get("url"), "labs": p.get("labs", []),
                        "code_links": p.get("code_links", []), "scores": p.get("scores", {})} for p in top],
    })

    emailed = False
    email_error = None
    if send_email:
        try:
            emailed = mailer.send_brief(state_dir / "LATEST_BRIEF.md")
        except Exception as exc:  # noqa: BLE001 - email trouble must not lose the day's state
            email_error = str(exc)[:200]
            log.error("Email delivery failed: %s", email_error)

    duration = round(time.time() - t0, 2)
    stats = {
        "papers_tracked": len(seen), "ideas_generated": _count_lines(state_dir / "idea_archive.jsonl"),
        "last_run_date": today, "new_papers_today": len(new), "crawled_today": len(papers),
        "with_code_today": sum(1 for p in new if p.get("code_links")),
        "lab_affiliated_today": sum(1 for p in new if p.get("labs")),
        "top_gap": f"{plan['architecture']} x {plan['domain']}", "novelty_verdict": novelty["verdict"],
        "run_seconds": duration, "version": __version__,
    }
    watchlist.write_json(state_dir / "latest_stats.json", stats)
    _append_jsonl(state_dir / "live_metrics.jsonl", {
        "timestamp": dt.datetime.now(dt.UTC).isoformat(timespec="seconds"), "date": today, "source": source,
        "sources": crawl_stats, "new_papers": len(new), "crawled": len(papers), "seconds": duration,
        "novelty_mode": novelty["mode"], "llm_used": plan.get("llm", {}).get("used", False),
        "emailed": emailed, "email_error": email_error, "analysis_backend": analysis["backend"],
    })
    site_builder.build_site(state_dir, docs_dir)
    log.info("Run complete in %.1fs: %s", duration, plan["title"])
    return {"stats": stats, "plan": handoff, "emailed": emailed}


def novelty_rows_as_papers(novelty: dict) -> list[dict]:
    """Closest prior works as minimal paper dicts so they get BibTeX entries too."""
    out = []
    for r in novelty.get("closest", []):
        out.append({"title": r["title"], "authors": r.get("authors", []), "published": r.get("year", ""),
                    "url": r.get("url", ""), "doi": r.get("doi", ""), "venue": r.get("venue", ""), "kind": "paper"})
    return out


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(prog="scholar-radar", description=__doc__)
    p.add_argument("--version", action="version", version=__version__)
    p.add_argument("-v", "--verbose", action="store_true")
    sub = p.add_subparsers(dest="cmd", required=True)

    r = sub.add_parser("run", help="crawl -> analyze -> plan -> novelty check -> brief -> site [-> email]")
    r.add_argument("--source", default="auto", choices=["auto", "openalex", "arxiv", "semantic_scholar", "crossref", "rss", "file"])
    r.add_argument("--path", help="JSONL file for --source file")
    r.add_argument("--state-dir", default="state")
    r.add_argument("--docs-dir", default="docs")
    r.add_argument("--since-days", type=int, default=3)
    r.add_argument("--date", help="override run date (YYYY-MM-DD)")
    r.add_argument("--top", type=int, default=12)
    r.add_argument("--send-email", action="store_true")
    r.add_argument("--offline-novelty", action="store_true", help="never query APIs for the novelty check")
    r.add_argument("--no-llm", action="store_true")

    c = sub.add_parser("crawl", help="crawl only and print JSONL to stdout")
    c.add_argument("--source", default="auto")
    c.add_argument("--path")
    c.add_argument("--state-dir", default="state")
    c.add_argument("--since-days", type=int, default=3)

    s = sub.add_parser("build-site", help="rebuild docs/ from state/")
    s.add_argument("--state-dir", default="state")
    s.add_argument("--docs-dir", default="docs")

    e = sub.add_parser("send-email", help="email state/LATEST_BRIEF.md")
    e.add_argument("--state-dir", default="state")

    w = sub.add_parser("watchlist", help="inspect or edit the watchlist")
    w.add_argument("action", choices=["list", "add-org", "add-topic", "apply-issue"])
    w.add_argument("value", nargs="?")
    w.add_argument("--state-dir", default="state")
    w.add_argument("--body-file", help="issue body file for apply-issue")
    w.add_argument("--no-resolve", action="store_true", help="skip OpenAlex ID lookup for new orgs")
    return p


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    logging.basicConfig(level=logging.DEBUG if args.verbose else logging.INFO,
                        format="%(asctime)s %(levelname)s %(name)s: %(message)s")
    if args.cmd == "run":
        if args.source == "file" and not args.path:
            print("--source file requires --path", file=sys.stderr)
            return 2
        res = run_pipeline(args.source, Path(args.state_dir), Path(args.docs_dir), path=args.path,
                           since_days=args.since_days, date=args.date, send_email=args.send_email,
                           offline_novelty=True if args.offline_novelty else None, top_n=args.top,
                           use_llm=not args.no_llm)
        print(json.dumps(res["stats"], indent=2))
        return 0
    if args.cmd == "crawl":
        st = Path(args.state_dir)
        papers, stats = crawler.crawl(args.source, watchlist.load_watchlist(st), watchlist.load_profile(st),
                                      crawler.since_date(args.since_days), path=args.path)
        for p in papers:
            print(json.dumps(p, ensure_ascii=False))
        print(json.dumps(stats), file=sys.stderr)
        return 0
    if args.cmd == "build-site":
        site_builder.build_site(Path(args.state_dir), Path(args.docs_dir))
        return 0
    if args.cmd == "send-email":
        mailer.send_brief(Path(args.state_dir) / "LATEST_BRIEF.md")
        return 0
    if args.cmd == "watchlist":
        st = Path(args.state_dir)
        if args.action == "list":
            wl, prof = watchlist.load_watchlist(st), watchlist.load_profile(st)
            for o in wl["organizations"]:
                print(f"org   {o['name']:<28} {o.get('kind', ''):<10} openalex={o.get('openalex_id')} ror={o.get('ror')}")
            for t in prof["topics"]:
                print(f"topic {t}")
            return 0
        if args.action == "apply-issue":
            body = Path(args.body_file).read_text(encoding="utf-8") if args.body_file else sys.stdin.read()
            cmds = watchlist.parse_issue_commands(body)
        else:
            if not args.value:
                print("value required", file=sys.stderr)
                return 2
            cmds = [(args.action, args.value)]
        if not cmds:
            print("No commands found (expected lines like `add-org: Purdue University`).")
            return 1
        changes = watchlist.apply_commands(st, cmds, http_get=None if args.no_resolve else crawler.http_get)
        print("\n".join(changes))
        return 0
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
