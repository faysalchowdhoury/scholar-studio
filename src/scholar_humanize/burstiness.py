"""Sentence-length distribution and burstiness (coefficient of variation) analysis."""

from __future__ import annotations

import json
import statistics
from dataclasses import dataclass
from pathlib import Path

from .common import Finding, Report, Sentence, coefficient_of_variation, snippet


@dataclass(frozen=True)
class Profile:
    name: str
    mean_min: float = 15.0
    mean_max: float = 20.0
    max_len: int = 35
    anchor_len: int = 8
    anchor_window: int = 150
    plateau_tolerance: int = 5
    min_burstiness: float = 0.35


PROFILES: dict[str, Profile] = {
    "stem": Profile("stem"),
    "biomedical": Profile("biomedical", mean_min=16, mean_max=22, max_len=38, min_burstiness=0.33),
    "social-science": Profile("social-science", mean_min=17, mean_max=24, max_len=40,
                              anchor_window=180, min_burstiness=0.33),
}


def profile_from_fingerprint(path: str | Path) -> Profile:
    fp = json.loads(Path(path).read_text(encoding="utf-8"))
    mean = float(fp.get("mean_sentence_len", 17.5))
    std = float(fp.get("std_sentence_len", 7.0))
    p95 = float(fp.get("p95_sentence_len", mean + 2 * std))
    return Profile(
        "custom",
        mean_min=round(max(8.0, mean - 2.5), 1),
        mean_max=round(mean + 2.5, 1),
        max_len=int(max(25, round(p95))),
        anchor_len=int(max(5, min(10, fp.get("p10_sentence_len", 8)))),
        min_burstiness=round(max(0.2, float(fp.get("burstiness_cov", 0.45)) * 0.8), 3),
    )


def get_profile(name: str = "stem", fingerprint: str | Path | None = None) -> Profile:
    if name == "custom":
        if not fingerprint:
            raise ValueError("--profile custom requires --fingerprint style_fingerprint.json")
        return profile_from_fingerprint(fingerprint)
    if name not in PROFILES:
        raise ValueError(f"unknown profile {name!r}; choose from {sorted(PROFILES)} or custom")
    return PROFILES[name]


def paragraph_lengths(sentences: list[Sentence]) -> list[int]:
    paras: dict[int, int] = {}
    for s in sentences:
        paras[s.paragraph] = paras.get(s.paragraph, 0) + s.n_words
    return [paras[k] for k in sorted(paras)]


def analyze(sentences: list[Sentence], profile: Profile | None = None) -> Report:
    profile = profile or PROFILES["stem"]
    report = Report()
    lengths = [s.n_words for s in sentences]
    if not lengths:
        report.metrics = {"sentences": 0}
        return report
    para = paragraph_lengths(sentences)
    mean = statistics.fmean(lengths)
    report.metrics = {
        "sentences": len(lengths),
        "words": sum(lengths),
        "min_sentence_len": min(lengths),
        "max_sentence_len": max(lengths),
        "mean_sentence_len": round(mean, 2),
        "std_sentence_len": round(statistics.pstdev(lengths), 2),
        "burstiness_cov": round(coefficient_of_variation(lengths), 3),
        "paragraphs": len(para),
        "paragraph_len_cov": round(coefficient_of_variation(para), 3),
        "paragraph_uniformity": round(1 - min(1.0, coefficient_of_variation(para)), 3),
        "lengths": lengths,
    }
    f = report.findings
    if len(lengths) >= 5 and not profile.mean_min <= mean <= profile.mean_max:
        f.append(Finding("MEDIUM", "mean-length", sentences[0].line,
                         f"mean sentence length {mean:.1f} words is outside the "
                         f"{profile.mean_min:g}-{profile.mean_max:g} target"))
    if len(lengths) >= 5 and report.metrics["burstiness_cov"] < profile.min_burstiness:
        f.append(Finding("MEDIUM", "low-burstiness", sentences[0].line,
                         f"burstiness CoV {report.metrics['burstiness_cov']:.2f} < "
                         f"{profile.min_burstiness:.2f}: sentence lengths are too uniform",
                         suggestion="Mix a short anchor sentence in with longer explanatory ones."))
    for s in sentences:
        if s.n_words > profile.max_len:
            f.append(Finding("HIGH", "long-sentence", s.line,
                             f"{s.n_words} words (> {profile.max_len})", snippet(s.text),
                             "Split at the main clause boundary."))
    # Anchor sentences: at least one short sentence per window of N words.
    window_words, window_start, has_anchor = 0, 0, False
    for i, s in enumerate(sentences):
        window_words += s.n_words
        has_anchor = has_anchor or s.n_words <= profile.anchor_len
        if window_words >= profile.anchor_window:
            if not has_anchor:
                f.append(Finding("MEDIUM", "missing-anchor", sentences[window_start].line,
                                 f"no sentence of <= {profile.anchor_len} words in the "
                                 f"{window_words}-word stretch ending at L{s.line}",
                                 snippet(sentences[window_start].text),
                                 "Add a short, declarative anchor sentence."))
            window_words, window_start, has_anchor = 0, i + 1, False
    # Plateaus: three or more consecutive sentences of near-identical length.
    i = 0
    while i + 2 < len(lengths):
        j = i + 3
        if max(lengths[i:j]) - min(lengths[i:j]) <= profile.plateau_tolerance:
            while j < len(lengths) and max(lengths[i:j + 1]) - min(lengths[i:j + 1]) \
                    <= profile.plateau_tolerance:
                j += 1
            f.append(Finding("MEDIUM", "length-plateau", sentences[i].line,
                             f"{j - i} consecutive sentences within +/-{profile.plateau_tolerance}"
                             f" words ({', '.join(map(str, lengths[i:j]))})",
                             snippet(sentences[i].text),
                             "Vary the rhythm: shorten one sentence or merge two."))
            i = j
        else:
            i += 1
    return report


def ascii_histogram(lengths: list[int], bucket: int = 5, width: int = 40,
                    profile: Profile | None = None) -> str:
    if not lengths:
        return "(no sentences)"
    profile = profile or PROFILES["stem"]
    top = max(lengths)
    buckets = list(range(0, top + bucket, bucket))
    counts = [sum(1 for v in lengths if b <= v < b + bucket) for b in buckets]
    peak = max(counts) or 1
    rows = ["Sentence length histogram (words)"]
    for b, c in zip(buckets, counts):
        bar = "#" * max(1 if c else 0, round(c / peak * width))
        tag = ""
        if b + bucket - 1 <= profile.anchor_len:
            tag = "  anchor"
        elif b >= profile.max_len:
            tag = "  too long"
        elif profile.mean_min <= b + bucket / 2 <= profile.mean_max:
            tag = "  target"
        rows.append(f"{b:>3}-{b + bucket - 1:<3} | {bar:<{width}} {c:>3}{tag}")
    return "\n".join(rows)
