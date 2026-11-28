"""Cross-section redundancy detection with TF-IDF cosine similarity (numpy only)."""

from __future__ import annotations

import math

import numpy as np

from .common import STOPWORDS, Finding, Report, Sentence, snippet
from .repetition import stem


def _features(sentence: Sentence) -> list[str]:
    toks = [stem(w) for w in sentence.words if w.lower() not in STOPWORDS and len(w) > 2]
    return toks + [f"{a}_{b}" for a, b in zip(toks, toks[1:])]


def tfidf_matrix(docs: list[list[str]]) -> np.ndarray:
    vocab: dict[str, int] = {}
    for d in docs:
        for t in d:
            vocab.setdefault(t, len(vocab))
    if not vocab:
        return np.zeros((len(docs), 0))
    mat = np.zeros((len(docs), len(vocab)))
    for i, d in enumerate(docs):
        for t in d:
            mat[i, vocab[t]] += 1
    df = (mat > 0).sum(axis=0)
    idf = np.log((1 + len(docs)) / (1 + df)) + 1
    mat = mat * idf
    norms = np.linalg.norm(mat, axis=1, keepdims=True)
    norms[norms == 0] = 1
    return mat / norms


def similarity_matrix(sentences: list[Sentence]) -> np.ndarray:
    m = tfidf_matrix([_features(s) for s in sentences])
    return m @ m.T if m.size else np.zeros((len(sentences), len(sentences)))


def analyze(sentences: list[Sentence], para_threshold: float = 0.55,
            section_threshold: float = 0.6, min_words: int = 6) -> Report:
    report = Report()
    n = len(sentences)
    if n < 2:
        report.metrics = {"max_similarity": 0.0, "redundant_pairs": 0}
        return report
    sim = similarity_matrix(sentences)
    pairs = 0
    top = 0.0
    for i in range(n):
        if sentences[i].n_words < min_words:
            continue
        for j in range(i + 1, n):
            if sentences[j].n_words < min_words:
                continue
            s = float(sim[i, j])
            top = max(top, s)
            a, b = sentences[i], sentences[j]
            if a.section != b.section and s >= section_threshold:
                pairs += 1
                report.findings.append(Finding(
                    "HIGH", "cross-section-boilerplate", b.line,
                    f"repeats L{a.line} ({a.section} -> {b.section}), cosine {s:.2f}",
                    snippet(b.text),
                    "Say it once, in the section where it carries evidence."))
            elif a.paragraph == b.paragraph and a.section == b.section and s >= para_threshold:
                pairs += 1
                report.findings.append(Finding(
                    "MEDIUM", "near-duplicate-claim", b.line,
                    f"near-duplicate of L{a.line} in the same paragraph, cosine {s:.2f}",
                    snippet(b.text), "Merge the two sentences or cut one."))
    report.metrics = {"max_similarity": round(top if not math.isnan(top) else 0.0, 3),
                      "redundant_pairs": pairs}
    return report
