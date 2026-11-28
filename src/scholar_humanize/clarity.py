"""Nominalization, passive-voice, readability and clause-depth linting."""

from __future__ import annotations

import re

from .common import Finding, Report, Sentence, flesch_kincaid_grade, snippet

NOMINALIZATION_RE = re.compile(r"\b[a-z]{3,}(?:tions?|ments?|ities|ity|ances?|ences?)\b", re.I)
# Common words that match the suffixes but are not verb-derived nominalizations.
NOT_NOMINAL = {"sentence", "sentences", "science", "sciences", "evidence", "experiment",
               "experiments", "city", "cities", "entity", "entities", "quantity", "quantities",
               "element", "elements", "segment", "segments", "instance", "instances", "distance",
               "distances", "variance", "reference", "references", "audience", "sequence",
               "sequences", "community", "university", "station", "nation", "section",
               "sections", "equation", "equations", "population", "populations", "function",
               "functions", "question", "questions", "condition", "conditions", "position",
               "mention", "fraction", "dimension", "dimensions", "patience", "conference",
               "environment", "environments", "comment", "comments", "moment", "moments"}
NOMINAL_TO_VERB = {"tion": "-te / -ze verb", "ment": "base verb", "ance": "base verb",
                   "ence": "base verb", "ity": "adjective"}

IRREGULAR_PARTICIPLES = (
    "known|shown|given|taken|seen|found|made|done|written|chosen|drawn|grown|held|kept|"
    "left|lost|met|paid|put|read|run|said|sent|set|split|spent|told|thought|understood|"
    "built|caught|brought|bought|fed|led|meant|won|begun|broken|driven|eaten|fallen|"
    "forgotten|frozen|hidden|ridden|risen|spoken|stolen|thrown|woken|worn|bound|"
    "undertaken|overlooked|cut|hit|shut|spread"
)
PASSIVE_RE = re.compile(
    rf"\b(?:is|are|was|were|be|been|being)\s+(?:\w+ly\s+)?(?:\w{{3,}}ed|{IRREGULAR_PARTICIPLES})\b",
    re.I,
)
SUBORDINATORS = re.compile(
    r"\b(?:because|although|though|while|whereas|which|whom|whose|since|unless|if|when|"
    r"whenever|where|wherein|whereby|after|before|until|so that|such that|even though|"
    r"provided that|given that)\b",
    re.I,
)


def nominalizations(text: str) -> list[str]:
    return [m.group(0) for m in NOMINALIZATION_RE.finditer(text)
            if m.group(0).lower() not in NOT_NOMINAL]


def passives(text: str) -> list[str]:
    return [m.group(0) for m in PASSIVE_RE.finditer(text)
            if not re.search(r"\b(?:need|indeed|speed|seed|feed|bleed)\b", m.group(0), re.I)]


def clause_depth(text: str) -> int:
    return text.count(",") + len(SUBORDINATORS.findall(text))


def analyze(sentences: list[Sentence], max_nominal: int = 3, max_depth: int = 3) -> Report:
    report = Report()
    text = " ".join(s.text for s in sentences)
    n_nom = n_pass = 0
    for s in sentences:
        noms = nominalizations(s.text)
        pas = passives(s.text)
        depth = clause_depth(s.text)
        n_nom += len(noms)
        n_pass += len(pas)
        if len(noms) > max_nominal:
            report.findings.append(Finding(
                "MEDIUM", "nominalization", s.line,
                f"{len(noms)} nominalizations ({', '.join(noms[:5])})", snippet(s.text),
                f"Turn '{noms[0]}' back into a verb and give it an agent."))
        if len(pas) >= 2:
            report.findings.append(Finding(
                "MEDIUM", "stacked-passive", s.line,
                f"{len(pas)} passive constructions ({'; '.join(pas[:3])})", snippet(s.text),
                "Name the agent: 'We measured X' instead of 'X was measured'."))
        if depth > max_depth:
            report.findings.append(Finding(
                "MEDIUM" if depth > max_depth + 1 else "LOW", "clause-depth", s.line,
                f"clause depth {depth} (commas + subordinators > {max_depth})", snippet(s.text),
                "Move one subordinate clause into its own sentence."))
    n = max(1, len(sentences))
    report.metrics = {
        "fk_grade": round(flesch_kincaid_grade(text, len(sentences)) if sentences else 0.0, 2),
        "nominalizations_per_sentence": round(n_nom / n, 2),
        "passive_per_sentence": round(n_pass / n, 2),
        "mean_clause_depth": round(sum(clause_depth(s.text) for s in sentences) / n, 2),
    }
    return report
