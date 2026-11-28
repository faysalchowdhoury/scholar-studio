"""Personal style fingerprint built from a researcher's own human-written papers."""

from __future__ import annotations

import json
from datetime import UTC, datetime
from pathlib import Path

import numpy as np

from . import syntactic
from .common import coefficient_of_variation
from .latex_strip import load_sentences
from .repetition import mattr

EXTENSIONS = {".tex", ".md", ".markdown", ".txt"}


def build_fingerprint(corpus_dir: str | Path) -> dict:
    root = Path(corpus_dir)
    files = sorted(p for p in root.rglob("*") if p.is_file() and p.suffix.lower() in EXTENSIONS)
    if not files:
        raise FileNotFoundError(f"no .tex/.md/.txt files found under {root}")
    sentences = []
    for f in files:
        sentences.extend(load_sentences(f))
    if not sentences:
        raise ValueError("corpus contains no prose sentences")
    lengths = np.array([s.n_words for s in sentences], dtype=float)
    prose = " ".join(s.text for s in sentences)
    n_words = int(lengths.sum())
    per100 = 100.0 / max(1, n_words)
    tokens = [w.lower() for s in sentences for w in s.words]
    syn = syntactic.analyze(sentences).metrics
    hist, edges = np.histogram(lengths, bins=range(0, int(lengths.max()) + 6, 5))
    return {
        "version": 1,
        "created": datetime.now(UTC).isoformat(timespec="seconds"),
        "files": len(files),
        "sentences": len(sentences),
        "words": n_words,
        "mean_sentence_len": round(float(lengths.mean()), 2),
        "std_sentence_len": round(float(lengths.std()), 2),
        "median_sentence_len": float(np.median(lengths)),
        "p10_sentence_len": float(np.percentile(lengths, 10)),
        "p90_sentence_len": float(np.percentile(lengths, 90)),
        "p95_sentence_len": float(np.percentile(lengths, 95)),
        "burstiness_cov": round(coefficient_of_variation(lengths.tolist()), 3),
        "semicolons_per_100w": round(prose.count(";") * per100, 3),
        "commas_per_100w": round(prose.count(",") * per100, 3),
        "emdashes_per_100w": round((prose.count("—") + prose.count(" -- ")) * per100, 3),
        "mattr": round(mattr(tokens), 3),
        "opener_diversity": syn["opener_diversity"],
        "length_histogram": {f"{int(edges[i])}-{int(edges[i]) + 4}": int(c)
                             for i, c in enumerate(hist)},
    }


def write_fingerprint(corpus_dir: str | Path, out: str | Path) -> dict:
    fp = build_fingerprint(corpus_dir)
    out = Path(out)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(fp, indent=2) + "\n", encoding="utf-8")
    return fp
