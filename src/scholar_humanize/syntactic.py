"""Sentence-opener and structural diversity linting."""

from __future__ import annotations

from .common import Finding, Report, Sentence, snippet

DETERMINERS = {"the", "this", "these", "those", "that", "a", "an", "our", "its", "their",
               "such", "each", "both"}
TRANSITIONS = {"however", "furthermore", "moreover", "additionally", "therefore", "thus",
               "consequently", "finally", "first", "second", "third", "overall", "notably"}


def opener(sentence: Sentence) -> tuple[str, str]:
    """Return (first word, grammatical opener pattern)."""
    toks = [w.lower() for w in sentence.words]
    if not toks:
        return "", ""
    first = toks[0]
    if first in DETERMINERS:
        pattern = f"{first.capitalize()} [Noun]"
    elif first in TRANSITIONS:
        pattern = "[Transition],"
    elif first.endswith("ing"):
        pattern = "[Gerund]"
    elif first in {"in", "on", "at", "for", "with", "by", "from", "to", "during", "after",
                   "before", "under", "across", "among"}:
        pattern = "[Prep phrase]"
    elif first in {"we", "they", "it", "he", "she"}:
        pattern = f"{first.capitalize()} [Verb]"
    elif first[0].isdigit():
        pattern = "[Number]"
    else:
        pattern = first.capitalize()
    return first, pattern


def analyze(sentences: list[Sentence]) -> Report:
    report = Report()
    ops = [opener(s) for s in sentences]
    firsts = [o[0] for o in ops if o[0]]
    patterns = [o[1] for o in ops if o[1]]
    report.metrics = {
        "opener_diversity": round(len(set(firsts)) / len(firsts), 3) if firsts else 0.0,
        "opener_pattern_diversity": round(len(set(patterns)) / len(patterns), 3)
        if patterns else 0.0,
    }
    for key, rule, label in ((0, "repeated-opener", "start with"),
                             (1, "repeated-opener-pattern", "share the opener pattern")):
        i = 0
        while i + 2 < len(ops):
            val = ops[i][key]
            if val and ops[i + 1][key] == val and ops[i + 2][key] == val:
                j = i + 3
                while j < len(ops) and ops[j][key] == val:
                    j += 1
                if key == 1 and ops[i][0] == ops[i + 1][0] == ops[i + 2][0]:
                    i = j  # already reported as an exact repeated opener
                    continue
                report.findings.append(Finding(
                    "MEDIUM" if key == 1 else "HIGH", rule, sentences[i].line,
                    f"{j - i} consecutive sentences {label} '{val}'",
                    snippet(sentences[i].text),
                    "Lead one sentence with its subject, a clause, or a short anchor."))
                i = j
            else:
                i += 1
    return report
