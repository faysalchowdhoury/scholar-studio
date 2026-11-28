"""Command-line entry point: ``scholar-humanize <command>``."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from . import __version__, burstiness, clarity, critic, redundancy, repetition, syntactic
from .common import SEVERITY_ORDER, Finding, sort_findings
from .latex_strip import load_sentences


def lint_file(path: str, profile: str = "stem", fingerprint: str | None = None,
              state_dir: str | None = "state", length_profile: str | None = None) -> dict:
    prof = burstiness.get_profile(profile, fingerprint)
    sents = load_sentences(path)
    state = state_dir if state_dir and Path(state_dir).exists() else None
    reports = {
        "burstiness": burstiness.analyze(sents, prof),
        "repetition": repetition.analyze(sents, state),
        "syntactic": syntactic.analyze(sents),
        "clarity": clarity.analyze(sents),
        "redundancy": redundancy.analyze(sents),
        "cadence": critic.analyze(sents, profile=length_profile),
    }
    metrics: dict = {}
    findings: list[Finding] = []
    for r in reports.values():
        metrics.update(r.metrics)
        findings += r.findings
    return {"file": path, "profile": prof.name, "metrics": metrics,
            "findings": sort_findings(findings)}


def _format_text(result: dict, histogram: bool, profile: str, fingerprint: str | None,
                 length_profile: str | None = None) -> str:
    m = {k: v for k, v in result["metrics"].items() if k != "lengths"}
    out = [f"scholar-humanize lint: {result['file']} (profile: {result['profile']})", ""]
    keys = ("sentences", "words", "mean_sentence_len", "min_sentence_len", "max_sentence_len",
            "burstiness_cov", "paragraph_uniformity", "ttr", "mattr", "rep_2", "rep_3", "rep_4",
            "opener_diversity", "fk_grade", "passive_per_sentence", "mean_clause_depth",
            "max_similarity")
    out += [f"  {k:<24} {m[k]}" for k in keys if k in m]
    if histogram:
        prof = burstiness.get_profile(profile, fingerprint)
        lengths = result["metrics"].get("lengths", [])
        out += ["", burstiness.ascii_histogram(lengths, profile=prof)]
        out += ["", critic.distribution_table(lengths, critic.load_profile(length_profile))]
    counts = {s: sum(f.severity == s for f in result["findings"]) for s in SEVERITY_ORDER}
    out += ["", f"Findings: {counts['HIGH']} HIGH, {counts['MEDIUM']} MEDIUM, {counts['LOW']} LOW",
            ""]
    out += [f.format() for f in result["findings"]]
    return "\n".join(out)


def _format_markdown(result: dict, min_severity: str = "MEDIUM") -> str:
    m = result["metrics"]
    keep = [f for f in result["findings"]
            if SEVERITY_ORDER[f.severity] <= SEVERITY_ORDER[min_severity]]
    lines = [f"### `{result['file']}`", "",
             f"Mean sentence length **{m.get('mean_sentence_len', 0)}** words · burstiness CoV "
             f"**{m.get('burstiness_cov', 0)}** · MATTR **{m.get('mattr', 0)}** · FK grade "
             f"**{m.get('fk_grade', 0)}** · opener diversity **{m.get('opener_diversity', 0)}**",
             ""]
    if not keep:
        lines.append("No [HIGH] or [MEDIUM] findings.")
        return "\n".join(lines)
    lines += ["| Severity | Line | Rule | Finding |", "|---|---:|---|---|"]
    for f in keep[:60]:
        msg = f.message.replace("|", "\\|")
        if f.snippet:
            msg += f" — _{f.snippet.replace('|', '/')}_"
        lines.append(f"| [{f.severity}] | {f.line} | `{f.rule}` | {msg} |")
    if len(keep) > 60:
        lines.append(f"\n_{len(keep) - 60} more findings not shown._")
    return "\n".join(lines)


def cmd_lint(a: argparse.Namespace) -> int:
    worst = 9
    chunks = []
    for path in a.files:
        result = lint_file(path, a.profile, a.fingerprint, a.state_dir, a.length_profile)
        if a.format == "json":
            chunks.append(json.dumps({**result, "findings": [f.to_dict() for f in
                                                             result["findings"]]}, indent=2))
        elif a.format == "markdown":
            chunks.append(_format_markdown(result))
        else:
            chunks.append(_format_text(result, a.histogram, a.profile, a.fingerprint,
                                       a.length_profile))
        if a.plot:
            from .visualizer import plot_profile

            plot_profile(result["metrics"].get("lengths", []), a.plot,
                         title=f"Sentence-length profile: {Path(path).name}",
                         profile=burstiness.get_profile(a.profile, a.fingerprint))
        worst = min([worst] + [SEVERITY_ORDER[f.severity] for f in result["findings"]])
    print("\n\n".join(chunks))
    threshold = {"high": 0, "medium": 1, "low": 2, "never": -1}[a.fail_on]
    return 1 if worst <= threshold else 0


def cmd_burstiness(a: argparse.Namespace) -> int:
    prof = burstiness.get_profile(a.profile, a.fingerprint)
    rep = burstiness.analyze(load_sentences(a.file), prof)
    for k, v in rep.metrics.items():
        if k != "lengths":
            print(f"{k:<22} {v}")
    print()
    print(burstiness.ascii_histogram(rep.metrics.get("lengths", []), profile=prof))
    for f in sort_findings(rep.findings):
        print(f.format())
    if a.plot:
        from .visualizer import plot_profile

        print(f"\nchart: {plot_profile(rep.metrics.get('lengths', []), a.plot, profile=prof)}")
    return 0


def cmd_cadence(a: argparse.Namespace) -> int:
    sents = load_sentences(a.file)
    prof = critic.load_profile(a.length_profile)
    rep = critic.analyze(sents, min_sentences=a.min_sentences, profile=prof)
    findings = sort_findings(rep.findings)
    if a.format == "json":
        print(json.dumps({"file": a.file, "metrics": rep.metrics,
                          "findings": [f.to_dict() for f in findings]}, indent=2))
    else:
        print(critic.distribution_table([s.n_words for s in sents], prof))
        print(f"\nFindings: {len(findings)}")
        for f in findings:
            print(f.format())
    threshold = {"high": 0, "medium": 1, "low": 2, "never": -1}[a.fail_on]
    worst = min([9] + [SEVERITY_ORDER[f.severity] for f in findings])
    return 1 if worst <= threshold else 0


def cmd_rewrite(a: argparse.Namespace) -> int:
    from .rewriter import rewrite_file

    result = rewrite_file(a.file, a.output, a.length_profile)
    if result.fact_diff:
        print("ABORTED: a split would have changed a fact; the file was left untouched.")
        return 1
    print(f"{len(result.edits)} clause split(s) in {a.file}"
          + (f" -> {a.output}" if a.output else " (dry run; pass -o to write)"))
    for e in result.edits:
        print(f"\n[{e.rule}] L{e.line}\n  - {' '.join(e.before.split())}"
              f"\n  + {' '.join(e.after.split())}")
    for e in result.unresolved:
        print(f"\n[unresolved] L{e.line} stacked clauses need a manual split:"
              f"\n  > {' '.join(e.after.split())}")
    if result.plan:
        print("\nDistribution and rhythm plan (needs the writer):")
        for line in result.plan:
            print(f"  * {line}")
    return 0


def cmd_calibrate(a: argparse.Namespace) -> int:
    from .calibrator import run_calibration

    profile = run_calibration(
        output=a.output, corpus_dir=a.corpus_dir, use_openalex=not a.no_openalex,
        size=a.sample, seed=a.seed, timeout=a.timeout, delay=a.delay,
        min_documents=a.min_documents)
    print(f"Calibrated {profile['n_documents']} documents from {profile['n_journals']} "
          f"journals/folders ({profile['n_sentences']} sentences, {profile['skipped']} skipped)")
    print(f"source: {profile['source']}")
    lengths_note = ", ".join(f"{k}: {v:.1%}" for k, v in profile["distribution"].items())
    print(f"distribution: {lengths_note}")
    print(f"mean {profile['mean_sentence_len']} words, CoV {profile['burstiness_cov']}")
    print(f"wrote {profile['written_to']}")
    return 0


def cmd_fingerprint(a: argparse.Namespace) -> int:
    from .fingerprint import write_fingerprint

    fp = write_fingerprint(a.corpus_dir, a.output)
    print(json.dumps({k: v for k, v in fp.items() if k != "length_histogram"}, indent=2))
    print(f"\nwrote {a.output}")
    return 0


def cmd_verify_facts(a: argparse.Namespace) -> int:
    from .fact_check import verify_files

    ok, report = verify_files(a.original, a.edited)
    print(report)
    return 0 if ok else 1


def cmd_verify_bib(a: argparse.Namespace) -> int:
    from .bib_verify import FAILING, format_results, verify_bib

    results = verify_bib(a.bib, a.tex, offline=a.offline, timeout=a.timeout)
    print(format_results(results))
    return 1 if any(r.status in FAILING for r in results) else 0


def cmd_critic(a: argparse.Namespace) -> int:
    from .detector_critic import CpuScorer, DetectorJury
    from .latex_strip import prose_text
    from .repetition import load_dynamic_blocklist

    text = " ".join(prose_text(a.file).split())
    original = " ".join(prose_text(a.original).split()) if a.original else None
    jury = DetectorJury(load_dynamic_blocklist(a.state_dir), deep=a.deep)
    verdict = jury.judge(text, original)
    cadence = critic.analyze(load_sentences(a.file))
    out = {**verdict.to_dict(), "cpu_components": CpuScorer(
        load_dynamic_blocklist(a.state_dir)).components(text), "skipped_members": jury.skipped,
        "cadence": {
            "length_distribution": cadence.metrics.get("length_distribution", {}),
            "target": cadence.metrics.get("length_distribution_target", {}),
            "findings": {r: sum(f.rule == r for f in cadence.findings)
                         for r in sorted({f.rule for f in cadence.findings})},
        }}
    print(json.dumps(out, indent=2))
    return 0 if verdict.passed else 1


def cmd_live(a: argparse.Namespace) -> int:
    from .continual_trainer import run_adaptive, run_lora

    if a.mode == "lora":
        run_lora(a.state_dir, a.base_model, a.output_dir, max_steps=a.max_steps)
        return 0
    run_adaptive(a.state_dir, a.source, a.path, a.max_batches, offline=a.offline)
    return 0


def cmd_plot(a: argparse.Namespace) -> int:
    from .visualizer import plot_profile

    prof = burstiness.get_profile(a.profile, a.fingerprint)
    lengths = [s.n_words for s in load_sentences(a.file)]
    print(plot_profile(lengths, a.output, title=f"Sentence-length profile: {Path(a.file).name}",
                       profile=prof))
    return 0


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(prog="scholar-humanize", description=__doc__)
    p.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    sub = p.add_subparsers(dest="command", required=True)

    def profile_args(sp: argparse.ArgumentParser) -> None:
        sp.add_argument("--profile", default="stem",
                        choices=["stem", "biomedical", "social-science", "custom"])
        sp.add_argument("--fingerprint", help="style_fingerprint.json for --profile custom")

    length_help = ("sentence-length profile JSON (default: the calibrated "
                   "profiles/all_journals.json)")

    sp = sub.add_parser("lint", help="full stylometric audit of .tex/.md/.txt manuscripts")
    sp.add_argument("files", nargs="+")
    profile_args(sp)
    sp.add_argument("--format", choices=["text", "json", "markdown"], default="text")
    sp.add_argument("--state-dir", default="state", help="reads dynamic_blocklist.json from here")
    sp.add_argument("--fail-on", choices=["high", "medium", "low", "never"], default="never")
    sp.add_argument("--histogram", action="store_true")
    sp.add_argument("--plot", help="write a sentence-length PNG")
    sp.add_argument("--length-profile", help=length_help)
    sp.set_defaults(func=cmd_lint)

    sp = sub.add_parser("burstiness", help="sentence-length distribution and burstiness")
    sp.add_argument("file")
    profile_args(sp)
    sp.add_argument("--plot")
    sp.set_defaults(func=cmd_burstiness)

    sp = sub.add_parser("cadence", help="12/30/35/15/8 length distribution, rhythm, clause rules")
    sp.add_argument("file")
    sp.add_argument("--format", choices=["text", "json"], default="text")
    sp.add_argument("--min-sentences", type=int, default=critic.MIN_SENTENCES,
                    help="enforce bucket shares only at or above this many sentences")
    sp.add_argument("--fail-on", choices=["high", "medium", "low", "never"], default="never")
    sp.add_argument("--length-profile", help=length_help)
    sp.set_defaults(func=cmd_cadence)

    sp = sub.add_parser("rewrite", help="delimiter-safe clause splits plus a distribution plan")
    sp.add_argument("file")
    sp.add_argument("-o", "--output", help="write the rewritten manuscript here")
    sp.add_argument("--length-profile", help=length_help)
    sp.set_defaults(func=cmd_rewrite)

    sp = sub.add_parser("calibrate", help="cross-journal sentence-length calibration "
                                          "(OpenAlex random OA sample and/or a local corpus)")
    sp.add_argument("--corpus-dir", help="folder of .tex/.pdf papers to merge into the sample")
    sp.add_argument("--no-openalex", action="store_true",
                    help="calibrate from --corpus-dir only")
    sp.add_argument("--sample", type=int, default=100, help="OpenAlex sample size")
    sp.add_argument("--seed", type=int, default=42, help="OpenAlex sample seed")
    sp.add_argument("-o", "--output", help="profile path (default: profiles/all_journals.json)")
    sp.add_argument("--min-documents", type=int, default=5,
                    help="refuse to write a profile from fewer usable documents")
    sp.add_argument("--timeout", type=float, default=30.0)
    sp.add_argument("--delay", type=float, default=1.0, help="seconds between full-text fetches")
    sp.set_defaults(func=cmd_calibrate)

    sp = sub.add_parser("fingerprint", help="profile your own past papers")
    sp.add_argument("corpus_dir")
    sp.add_argument("-o", "--output", default="state/style_fingerprint.json")
    sp.set_defaults(func=cmd_fingerprint)

    sp = sub.add_parser("verify-facts", help="assert citation/number/math parity after editing")
    sp.add_argument("original")
    sp.add_argument("edited")
    sp.set_defaults(func=cmd_verify_facts)

    sp = sub.add_parser("verify-bib", help="check a .bib file against Crossref and arXiv")
    sp.add_argument("bib")
    sp.add_argument("--tex", help="also check that every cited key exists")
    sp.add_argument("--offline", action="store_true")
    sp.add_argument("--timeout", type=float, default=15.0)
    sp.set_defaults(func=cmd_verify_bib)

    sp = sub.add_parser("critic", help="Detector Jury score + anti-bypasser guardrail")
    sp.add_argument("file")
    sp.add_argument("--original", help="pre-edit version, enables fact-parity guardrail")
    sp.add_argument("--deep", action="store_true", help="add Binoculars/DetectorScope members")
    sp.add_argument("--state-dir", default="state")
    sp.set_defaults(func=cmd_critic)

    sp = sub.add_parser("live", help="continual self-training step (adaptive or LoRA)")
    sp.add_argument("--source", default="auto",
                    choices=["auto", "bluesky", "mastodon", "hackernews", "hn", "reddit", "file"])
    sp.add_argument("--path", help="JSONL stream for --source file")
    sp.add_argument("--mode", choices=["adaptive", "lora"], default="adaptive")
    sp.add_argument("--max-batches", type=int, default=3)
    sp.add_argument("--state-dir", default="state")
    sp.add_argument("--offline", action="store_true", help="skip benchmark signature sync")
    sp.add_argument("--base-model", default="Qwen/Qwen2.5-0.5B-Instruct")
    sp.add_argument("--output-dir", default="checkpoints/lora")
    sp.add_argument("--max-steps", type=int, default=200)
    sp.set_defaults(func=cmd_live)

    sp = sub.add_parser("plot", help="write a sentence-length chart for a manuscript")
    sp.add_argument("file")
    sp.add_argument("-o", "--output", default="burstiness_profile.png")
    profile_args(sp)
    sp.set_defaults(func=cmd_plot)
    return p


def main(argv: list[str] | None = None) -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    args = build_parser().parse_args(argv)
    try:
        return args.func(args)
    except (FileNotFoundError, ValueError) as e:
        print(f"error: {e}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
