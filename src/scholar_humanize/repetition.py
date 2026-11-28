"""Lexical diversity, n-gram repetition, stem repetition and structural AI-tell linting."""

from __future__ import annotations

import json
import re
from pathlib import Path

from .common import STOPWORDS, Finding, Report, Sentence, snippet, words

TIER1 = {
    "delve": "examine", "delves": "examines", "delving": "examining",
    "testament to": "evidence of", "tapestry": "mix", "leveraging": "using",
    "leverage": "use", "leverages": "uses", "pivotal": "central", "seamless": "smooth",
    "seamlessly": "smoothly", "intricate": "complex", "showcase": "show",
    "showcases": "shows", "underscore": "show", "underscores": "shows", "realm": "field",
    "ever-evolving": "changing", "game-changer": "advance", "meticulous": "careful",
    "meticulously": "carefully", "harness": "use", "harnessing": "using",
    "in the realm of": "in", "navigate the complexities": "handle",
    "a rich tapestry": "a mix", "unlock the potential": "enable",
}
TIER2 = {
    "crucial": "important", "comprehensive": "full", "robust": "reliable",
    "facilitate": "enable", "facilitates": "enables", "furthermore": "also",
    "notably": "", "moreover": "also", "additionally": "also", "utilize": "use",
    "utilizes": "uses", "utilization": "use", "enhance": "improve", "enhances": "improves",
    "foster": "support", "paramount": "essential", "holistic": "overall", "nuanced": "subtle",
    "landscape": "field", "multifaceted": "complex", "it is important to note": "",
    "it is worth noting": "", "plays a crucial role": "matters", "in conclusion": "",
    "shed light on": "explain", "sheds light on": "explains", "endeavor": "effort",
}
HEDGES = ("may", "might", "could", "possibly", "potentially", "likely", "perhaps", "arguably",
          "somewhat", "relatively", "presumably", "conceivably", "appears to", "seems to",
          "suggests that", "tend to", "to some extent")

_SUFFIXES = ("ational", "ization", "isation", "fulness", "ousness", "iveness", "ations",
             "ation", "ments", "ment", "ities", "ity", "ness", "ings", "ing", "ions", "ion",
             "ers", "er", "ies", "ied", "ed", "es", "ly", "al", "s")


def stem(word: str) -> str:
    w = word.lower()
    for suf in _SUFFIXES:
        if w.endswith(suf) and len(w) - len(suf) >= 4:
            return w[: -len(suf)]
    return w


def ttr(tokens: list[str]) -> float:
    return len(set(tokens)) / len(tokens) if tokens else 0.0


def mattr(tokens: list[str], window: int = 50) -> float:
    if not tokens:
        return 0.0
    if len(tokens) <= window:
        return ttr(tokens)
    counts: dict[str, int] = {}
    for t in tokens[:window]:
        counts[t] = counts.get(t, 0) + 1
    total = len(counts)
    acc = total
    for i in range(window, len(tokens)):
        old, new = tokens[i - window], tokens[i]
        counts[old] -= 1
        if counts[old] == 0:
            del counts[old]
            total -= 1
        if counts.get(new, 0) == 0:
            total += 1
        counts[new] = counts.get(new, 0) + 1
        acc += total
    return acc / ((len(tokens) - window + 1) * window)


def rep_n(tokens: list[str], n: int) -> float:
    grams = [tuple(tokens[i:i + n]) for i in range(len(tokens) - n + 1)]
    return 1 - len(set(grams)) / len(grams) if grams else 0.0


def load_dynamic_blocklist(state_dir: str | Path | None) -> list[str]:
    if not state_dir:
        return []
    path = Path(state_dir) / "dynamic_blocklist.json"
    if not path.exists():
        return []
    data = json.loads(path.read_text(encoding="utf-8"))
    return [p["phrase"] if isinstance(p, dict) else str(p) for p in data.get("phrases", [])]


def _phrase_re(phrase: str) -> re.Pattern:
    return re.compile(r"\b" + re.escape(phrase).replace(r"\ ", r"\s+") + r"\b", re.I)


_TIER1_RE = [(p, s, _phrase_re(p)) for p, s in TIER1.items()]
_TIER2_RE = [(p, s, _phrase_re(p)) for p, s in TIER2.items()]
_HEDGE_RE = [re.compile(r"\b" + h.replace(" ", r"\s+") + r"\b", re.I) for h in HEDGES]
_NOT_BUT = re.compile(r"\bnot\s+(?:only\s+|just\s+|merely\s+|simply\s+)?[^.;:]{1,80}?,?\s+but\s+"
                      r"(?:also\s+|rather\s+)?", re.I)
_TRICOLON = re.compile(r"\b([a-z]{4,}),\s([a-z]{4,}),?\s(?:and|or)\s([a-z]{4,})\b", re.I)
_EMDASH = re.compile(r"\S\s*(?:—|---|\s--\s)\s*\S")


def lint_ai_tells(sentences: list[Sentence], blocklist: list[str] | None = None) -> list[Finding]:
    findings: list[Finding] = []
    dyn = [(p, _phrase_re(p)) for p in (blocklist or []) if p.strip()]
    for s in sentences:
        t = s.text
        clauses = [c for c in t.split(";")]
        if len(clauses) >= 3:
            findings.append(Finding("HIGH", "semicolon-chain", s.line,
                                    f"{len(clauses) - 1} semicolons chain independent clauses",
                                    snippet(t), "Split into separate sentences."))
        elif len(clauses) == 2 and all(len(words(c)) >= 4 for c in clauses):
            findings.append(Finding("MEDIUM", "semicolon-join", s.line,
                                    "semicolon joins two independent clauses", snippet(t),
                                    "Use a full stop, or a subordinating conjunction."))
        if _EMDASH.search(t):
            findings.append(Finding("MEDIUM", "em-dash", s.line, "mid-sentence em-dash",
                                    snippet(t), "Use commas, parentheses, or a new sentence."))
        hedges = [h.pattern for h in _HEDGE_RE if h.search(t)]
        if len(hedges) >= 2:
            findings.append(Finding("MEDIUM", "stacked-hedging", s.line,
                                    f"{len(hedges)} hedges in one sentence", snippet(t),
                                    "Keep one hedge that matches the evidence strength."))
        if _NOT_BUT.search(t):
            findings.append(Finding("MEDIUM", "not-x-but-y", s.line, "'not X but Y' framing",
                                    snippet(t), "State the positive claim directly."))
        if _TRICOLON.search(t):
            findings.append(Finding("LOW", "tricolon", s.line, "three-item list (tricolon)",
                                    snippet(t), "Keep the one attribute you can support."))
        for phrase, sub, rx in _TIER1_RE:
            if rx.search(t):
                findings.append(Finding("HIGH", "ai-vocab-tier1", s.line, f"'{phrase}'",
                                        snippet(t), f"Use '{sub}'." if sub else "Delete it."))
        for phrase, sub, rx in _TIER2_RE:
            if rx.search(t):
                findings.append(Finding("MEDIUM", "ai-vocab-tier2", s.line, f"'{phrase}'",
                                        snippet(t), f"Use '{sub}'." if sub else "Delete it."))
        for phrase, rx in dyn:
            if rx.search(t):
                findings.append(Finding("MEDIUM", "ai-vocab-learned", s.line,
                                        f"learned AI phrase '{phrase}'", snippet(t),
                                        "Rephrase in plain words."))
    return findings


def lint_stem_repetition(sentences: list[Sentence]) -> list[Finding]:
    findings: list[Finding] = []
    stems = [{stem(w) for w in s.words if len(w) >= 5 and w.lower() not in STOPWORDS}
             for s in sentences]
    reported: set[tuple[int, str]] = set()
    for i in range(len(sentences) - 2):
        common = stems[i] & stems[i + 1] & stems[i + 2]
        for st in sorted(common):
            if any((j, st) in reported for j in range(i - 2, i + 1)):
                continue
            reported.add((i, st))
            findings.append(Finding("MEDIUM", "stem-repetition", sentences[i].line,
                                    f"root '{st}-' repeats in 3 consecutive sentences",
                                    snippet(sentences[i].text),
                                    "Use a pronoun or restructure the second mention."))
    return findings


def analyze(sentences: list[Sentence], state_dir: str | Path | None = None) -> Report:
    tokens = [w.lower() for s in sentences for w in s.words]
    report = Report()
    report.metrics = {
        "ttr": round(ttr(tokens), 3),
        "mattr": round(mattr(tokens), 3),
        "rep_2": round(rep_n(tokens, 2), 3),
        "rep_3": round(rep_n(tokens, 3), 3),
        "rep_4": round(rep_n(tokens, 4), 3),
    }
    report.findings = lint_ai_tells(sentences, load_dynamic_blocklist(state_dir))
    report.findings += lint_stem_repetition(sentences)
    return report
