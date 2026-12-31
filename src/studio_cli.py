"""scholar-studio command line: one entry point for every gate, renderer, harvester and trainer.

Exit codes: 0 = pass, 1 = a gate blocked (HIGH findings), 2 = usage or environment error.
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from studio_common import GateResult


def _emit(gate: GateResult, as_json: bool) -> int:
    print(json.dumps(gate.to_dict(), indent=2, default=str) if as_json else gate.summary())
    return 0 if gate.passed else 1


def cmd_humanize(a) -> int:
    from stylometric_humanizer import humanize_file

    res = humanize_file(a.input, a.output, a.min_score, log=not a.no_log)
    if a.show_edits:
        for e in res.edits:
            print(f"  {e.rule}: {e.before!r} -> {e.after!r}")
    print(f"score components: {res.components}")
    print("distribution:", {k: f"{v:.0%}" for k, v in res.distribution.items()})
    return _emit(res.gate, a.json)


def cmd_render_fig(a) -> int:
    import modern_architecture_renderer as mar
    from diagram_critic import critique_geometry, refine

    spec = mar.EXAMPLE_SPEC if a.spec == "example" else mar.load_spec(a.spec)
    if a.width:
        spec = {**spec, "width": a.width}
    if a.name:
        spec = {**spec, "name": a.name}
    if a.no_refine:
        res = mar.render(spec, a.out, dpi=a.dpi)
        gate = critique_geometry(res.geometry, res.paths.get("jpg"))
    else:
        rr = refine(spec, a.out, dpi=a.dpi)
        res, gate = rr.render, rr.gate
        print(f"refinement iterations: {rr.iterations}")
    for k, p in res.paths.items():
        print(f"  {k}: {p}")
    return _emit(gate, a.json)


def cmd_render_table(a) -> int:
    from modern_table_styler import style_file

    spec = json.loads(Path(a.spec).read_text(encoding="utf-8")) if a.spec else {}
    if a.width:
        spec["width"] = a.width
    res = style_file(a.data, spec, a.out, a.name, docx=not a.no_docx, verify=not a.no_verify)
    print(f"  tex: {res.tex_path}")
    if res.docx_path:
        print(f"  docx: {res.docx_path}")
    return _emit(res.gate, a.json)


def cmd_critic(a) -> int:
    from diagram_critic import critique_files

    return _emit(critique_files(a.geometry), a.json)


def cmd_profile_journal(a) -> int:
    from global_journal_harvester import profile_journal

    path, prof = profile_journal(a.journal, n=a.n, since_year=a.since,
                                 max_fulltext=a.max_fulltext, allow_pdf=not a.no_pdf)
    print(f"profile: {path}")
    for k in ("journal", "publisher", "n_works", "n_fulltext", "section_structure",
              "caption_limits", "citation_style"):
        print(f"  {k}: {prof[k]}")
    return 0


def cmd_harvest_sections(a) -> int:
    from global_journal_harvester import harvest_sections

    rc = 0
    for journal in a.journal:
        try:
            path, bp, cached = harvest_sections(journal, n=a.n, max_fulltext=a.max_fulltext,
                                                allow_pdf=not a.no_pdf, s2orc=a.s2orc,
                                                refresh=a.refresh, max_age_days=a.max_age_days,
                                                learn=not a.no_train)
        except LookupError as exc:
            print(f"{journal}: error: {exc}", file=sys.stderr)
            rc = 2
            continue
        if a.json:
            print(json.dumps({"journal": journal, "path": str(path), "cached": cached,
                              "blueprint": bp}, indent=2))
            continue
        cnt = bp["core_section_count"]
        print(f"{journal}: {path}{' (cached)' if cached else ''}")
        print(f"  source: {bp.get('source')}  papers: {bp.get('n_papers', 0)}  "
              f"family: {bp.get('order_family')}")
        print(f"  core sections: {cnt.get('median')} (target {cnt['target'][0]}-"
              f"{cnt['target'][1]})")
        print("  order: " + " > ".join(bp["order"]))
        print("  word share: " + ", ".join(f"{k} {v:.0%}" for k, v in bp["word_share"].items()))
    return rc


def cmd_lint_section(a) -> int:
    from manuscript_linter import lint_section, lint_sections_path

    if a.text:
        text = Path(a.manuscript).read_text(encoding="utf-8")
        fmt = "tex" if a.manuscript.endswith(".tex") else "md"
        if not a.section or a.section == "all":
            print("error: --text needs --section NAME", file=sys.stderr)
            return 2
        return _emit(lint_section(a.section, text, fmt), a.json)
    only = None if a.section in (None, "all") else a.section
    return _emit(lint_sections_path(a.manuscript, a.venue, only), a.json)


def cmd_lint(a) -> int:
    from manuscript_linter import fix_path, lint_path

    if a.fix:
        for note in fix_path(a.input, a.output):
            print(f"  fixed: {note}")
    target = a.output if (a.fix and a.output) else a.input
    return _emit(lint_path(target, a.width).gate, a.json)


def cmd_guard(a) -> int:
    from evidence_integrity_guard import guard

    return _emit(guard(a.tex, a.results, a.bib, a.original, a.online), a.json)


def cmd_freeze(a) -> int:
    from evidence_integrity_guard import freeze

    print(f"frozen: {freeze(a.results)}")
    return 0


def cmd_verify_build(a) -> int:
    from build_verifier import verify

    return _emit(verify(a.tex, a.preset, a.strict, a.png_dir, a.package_dir), a.json)


def cmd_package(a) -> int:
    from submission_package_builder import build

    out, gate = build(a.submission, a.out, a.preset)
    print(f"package: {out}")
    return _emit(gate, a.json)


def cmd_presets(a) -> int:
    from journal_presets import get_preset, list_presets, render_skeleton

    if a.skeleton:
        tex = render_skeleton(a.skeleton, a.title or "Title", out=a.out)
        print(a.out or tex)
        return 0
    if a.show:
        print(json.dumps(get_preset(a.show).to_dict(), indent=2))
        return 0
    print("\n".join(list_presets()))
    return 0


def cmd_harvest(a) -> int:
    if a.what in ("curriculum", "all"):
        from global_journal_harvester import stream_curriculum

        print("curriculum:", stream_curriculum(a.batches, a.batch_size, allow_pdf=a.pdf))
    if a.what in ("visual", "all"):
        from visual_trend_harvester import stream_visual_trends

        print("visual:", stream_visual_trends(a.batches, a.batch_size,
                                              update_cookbook=a.cookbook))
    if a.what in ("own", "all"):
        from global_journal_harvester import harvest_own

        print("own:", harvest_own(a.github_user))
    return 0


def cmd_train(a) -> int:
    from continuous_trainer import status, train, update_rag

    if a.status:
        print(json.dumps(status(), indent=2, default=str))
        return 0
    if a.rag_only:
        print(f"indexed {update_rag()} exemplars")
        return 0
    if a.retag:
        from structural_dpo_collector import retag_file

        print(f"retagged {retag_file()} pairs with section / section_count")
        return 0
    res = train(a.base_model, a.min_new, a.epochs, a.dry_run)
    print(json.dumps(res, indent=2, default=str))
    return 0


def cmd_daemon(a) -> int:
    import background_daemon as d

    if a.stop:
        print("stop requested" if d.stop() else "daemon not running")
        return 0
    d.run(once=a.once, force_idle=a.force_idle, seed=a.seed)
    return 0


def cmd_collect_diff(a) -> int:
    from structural_dpo_collector import collect_git_diff, install_hook, stats

    if a.install_hook:
        print(f"hook: {install_hook(a.repo, Path(__file__).resolve().parents[1] / 'cli.py')}")
        return 0
    recs = collect_git_diff(a.repo, a.range)
    print(f"logged {len(recs)} pairs; totals {stats()}")
    return 0


def cmd_check(a) -> int:
    """Run every manuscript gate in order; used by CLAUDE.md before finishing a task."""
    from build_verifier import verify
    from evidence_integrity_guard import guard
    from manuscript_linter import lint_path
    from stylometric_humanizer import humanize_text

    tex = Path(a.tex)
    text = tex.read_text(encoding="utf-8")
    gates = [humanize_text(text, "tex", log=False).gate, lint_path(tex).gate]
    if a.venue:
        from manuscript_linter import lint_sections_path

        gates.append(lint_sections_path(tex, a.venue))
    if a.results or a.bib:
        gates.append(guard(tex, a.results, a.bib))
    if not a.no_build:
        gates.append(verify(tex, a.preset))
    for g in gates:
        print(g.summary(), end="\n\n")
    ok = all(g.passed for g in gates)
    print("ALL GATES PASS" if ok else "BLOCKED: fix the HIGH findings above")
    return 0 if ok else 1


def cmd_mine_norms(a) -> int:
    from layout_ref_miner import mine

    norms = mine(a.journals or None, a.max_fulltext)
    print(json.dumps(norms, indent=2))
    return 0 if norms["pooled"] else 1


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(prog="scholar-studio", description=__doc__)
    sub = p.add_subparsers(dest="cmd", required=True)

    def add(name, fn, help_):
        sp = sub.add_parser(name, help=help_)
        sp.set_defaults(fn=fn)
        sp.add_argument("--json", action="store_true", help="machine-readable output")
        return sp

    s = add("humanize", cmd_humanize, "stylometric anti-AI rewrite + score gate (>= 90)")
    s.add_argument("input")
    s.add_argument("-o", "--output")
    s.add_argument("--min-score", type=float, default=90.0)
    s.add_argument("--no-log", action="store_true", help="do not log DPO pairs")
    s.add_argument("--show-edits", action="store_true")

    s = add("render-fig", cmd_render_fig, "render a diagram spec to SVG/PDF/JPG + critic loop")
    s.add_argument("spec", help="spec JSON path, or 'example'")
    s.add_argument("--out", default=None)
    s.add_argument("--name")
    s.add_argument("--width", help="single | double | margin | inches")
    s.add_argument("--dpi", type=int, default=300)
    s.add_argument("--no-refine", action="store_true")

    s = add("render-table", cmd_render_table, "results CSV/JSON -> modern LaTeX + .docx table")
    s.add_argument("data")
    s.add_argument("--spec")
    s.add_argument("--width", choices=["single", "double", "margin"])
    s.add_argument("--name", default="table")
    s.add_argument("--out")
    s.add_argument("--no-docx", action="store_true")
    s.add_argument("--no-verify", action="store_true", help="skip the pdflatex width check")

    s = add("critic", cmd_critic, "critique a rendered diagram (geometry JSON)")
    s.add_argument("geometry")

    s = add("mine-norms", cmd_mine_norms,
            "measure references per article and text between floats from the literature")
    s.add_argument("journals", nargs="*", help="ISSNs; default: presets/journal_watchlist.json")
    s.add_argument("--max-fulltext", type=int, default=40)

    s = add("profile-journal", cmd_profile_journal, "distil a journal (ISSN or name) to a preset")
    s.add_argument("journal")
    s.add_argument("-n", type=int, default=50)
    s.add_argument("--since", type=int)
    s.add_argument("--max-fulltext", type=int, default=50)
    s.add_argument("--no-pdf", action="store_true")

    s = add("lint", cmd_lint, "float discussion, caption length, overflow and float placement")
    s.add_argument("input")
    s.add_argument("--fix", action="store_true")
    s.add_argument("-o", "--output")
    s.add_argument("--width", choices=["single", "double", "margin"])

    s = add("guard", cmd_guard, "numbers vs results_frozen.json, \\cite keys vs .bib")
    s.add_argument("tex")
    s.add_argument("--results")
    s.add_argument("--bib")
    s.add_argument("--original")
    s.add_argument("--online", action="store_true", help="verify references on Crossref/arXiv")

    s = add("freeze", cmd_freeze, "lock results_frozen.json with a SHA-256")
    s.add_argument("results")

    s = add("verify-build", cmd_verify_build, "pdflatex/bibtex/chktex zero-warning build gate")
    s.add_argument("tex")
    s.add_argument("--preset")
    s.add_argument("--strict", action="store_true", help="fail on every LaTeX warning")
    s.add_argument("--png-dir")
    s.add_argument("--package-dir")

    s = add("package", cmd_package, "declarations, highlights, GA, bios, cover letter, zip")
    s.add_argument("submission")
    s.add_argument("--out")
    s.add_argument("--preset")

    s = add("presets", cmd_presets, "list/show presets or write a manuscript skeleton")
    s.add_argument("--show")
    s.add_argument("--skeleton", help="preset key or ISSN")
    s.add_argument("--title")
    s.add_argument("--out")

    s = add("harvest", cmd_harvest, "stream open-access literature into training pairs")
    s.add_argument("what", choices=["curriculum", "visual", "own", "all"], nargs="?",
                   default="curriculum")
    s.add_argument("--batches", type=int, default=1)
    s.add_argument("--batch-size", type=int, default=25)
    s.add_argument("--pdf", action="store_true", help="also parse OA PDFs (temp files only)")
    s.add_argument("--cookbook", action="store_true", help="feed idioms to the viz cookbook")
    s.add_argument("--github-user", default="faysalchowdhoury")

    s = add("train", cmd_train, "incremental LoRA-DPO step with rollback (+ RAG update)")
    s.add_argument("--base-model", default="Qwen/Qwen2.5-7B-Instruct")
    s.add_argument("--min-new", type=int, default=64)
    s.add_argument("--epochs", type=int, default=1)
    s.add_argument("--dry-run", action="store_true")
    s.add_argument("--status", action="store_true")
    s.add_argument("--rag-only", action="store_true")
    s.add_argument("--retag", action="store_true", help="backfill section tags on old pairs")

    s = add("daemon", cmd_daemon, "24/7 idle-time stress-test + harvest + train loop")
    s.add_argument("--once", action="store_true")
    s.add_argument("--force-idle", action="store_true")
    s.add_argument("--stop", action="store_true")
    s.add_argument("--seed", type=int)

    s = add("collect-diff", cmd_collect_diff, "log your own git edits as preference pairs")
    s.add_argument("--repo", default=".")
    s.add_argument("--range", default="HEAD~1..HEAD")
    s.add_argument("--install-hook", action="store_true")

    s = add("check", cmd_check, "run humanize-score, lint, guard and build gates together")
    s.add_argument("tex")
    s.add_argument("--results")
    s.add_argument("--bib")
    s.add_argument("--preset")
    s.add_argument("--venue", help="also run the section gate against this venue/ISSN blueprint")
    s.add_argument("--no-build", action="store_true")

    s = add("harvest-sections", cmd_harvest_sections, "crawl OA full texts section by section "
            "into a cached journal section blueprint (+ section DPO pairs)")
    s.add_argument("journal", nargs="+", help="ISSN(s) or journal name(s)")
    s.add_argument("-n", type=int, default=50, help="top-cited recent works to consider")
    s.add_argument("--max-fulltext", type=int, default=50)
    s.add_argument("--no-pdf", action="store_true", help="JATS/S2ORC only, skip OA PDFs")
    s.add_argument("--s2orc", help="S2ORC records: local .jsonl(.gz) or shard URL")
    s.add_argument("--refresh", action="store_true", help="ignore the cached blueprint")
    s.add_argument("--max-age-days", type=int, default=30)
    s.add_argument("--no-train", action="store_true", help="do not log section DPO pairs")

    s = add("lint-section", cmd_lint_section, "section count/order gate and per-section "
            "structural checks against a venue blueprint")
    s.add_argument("manuscript", help=".tex, .md or .docx (or a single section with --text)")
    s.add_argument("--section", default="all",
                   choices=["all", "abstract", "introduction", "related_work", "methodology",
                            "experimental_setup", "results", "discussion", "conclusion"])
    s.add_argument("--venue", default="ieee", help="ISSN, preset (ieee, elsevier, nature, ...) "
                   "or family (ieee_elsevier, nature, imrad)")
    s.add_argument("--text", action="store_true", help="the file holds only one section's text")
    return p


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    try:
        return args.fn(args)
    except (FileNotFoundError, KeyError, LookupError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
