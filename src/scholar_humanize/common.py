"""Shared data types and text primitives used by every analysis module."""

from __future__ import annotations

import math
import re
from dataclasses import asdict, dataclass, field

SEVERITY_ORDER = {"HIGH": 0, "MEDIUM": 1, "LOW": 2}

WORD_RE = re.compile(r"\d+(?:[.,]\d+)+|[A-Za-z0-9]+(?:['’\-][A-Za-z0-9]+)*")

# Abbreviations that end in a period but do not end a sentence.
_ABBREVIATIONS = {
    "e.g", "i.e", "et al", "al", "fig", "figs", "eq", "eqs", "vs", "etc", "dr", "prof",
    "mr", "mrs", "ms", "approx", "cf", "no", "vol", "pp", "sec", "ch", "ref", "refs",
    "tab", "resp", "ca", "st", "jr", "sr", "inc", "ltd", "dept", "univ", "min", "max",
}

STOPWORDS = frozenset(
    """a about above after again against all am an and any are as at be because been before
    being below between both but by can could did do does doing down during each few for from
    further had has have having he her here hers herself him himself his how i if in into is it
    its itself just me more most my myself no nor not now of off on once only or other our ours
    ourselves out over own same she should so some such than that the their theirs them
    themselves then there these they this those through to too under until up very was we were
    what when where which while who whom why will with would you your yours yourself also may
    might must shall upon via within without per thus however""".split()
)


@dataclass
class Sentence:
    """A prose sentence with its 1-based source line and structural position."""

    text: str
    line: int
    paragraph: int = 0
    section: str = "body"

    @property
    def words(self) -> list[str]:
        return words(self.text)

    @property
    def n_words(self) -> int:
        return len(self.words)


@dataclass
class Finding:
    severity: str  # HIGH | MEDIUM | LOW
    rule: str
    line: int
    message: str
    snippet: str = ""
    suggestion: str = ""

    def to_dict(self) -> dict:
        return asdict(self)

    def format(self) -> str:
        out = f"[{self.severity}] L{self.line} {self.rule}: {self.message}"
        if self.snippet:
            out += f'\n    > "{self.snippet}"'
        if self.suggestion:
            out += f"\n    -> {self.suggestion}"
        return out


@dataclass
class Report:
    metrics: dict = field(default_factory=dict)
    findings: list[Finding] = field(default_factory=list)


def words(text: str) -> list[str]:
    return WORD_RE.findall(text)


def snippet(text: str, limit: int = 90) -> str:
    text = " ".join(text.split())
    return text if len(text) <= limit else text[: limit - 3] + "..."


def split_sentences(text: str) -> list[tuple[str, int]]:
    """Split text into sentences, returning (sentence, char_offset) pairs.

    The splitter is abbreviation-aware ("et al.", "Fig.", "e.g.") and keeps
    decimals ("3.14") intact. Offsets point into ``text``.
    """
    out: list[tuple[str, int]] = []
    start = 0
    i = 0
    n = len(text)
    while i < n:
        ch = text[i]
        boundary = False
        if ch in ".!?":
            j = i + 1
            while j < n and text[j] in ".!?\"')]”":
                j += 1
            if j >= n:
                boundary = True
            elif text[j].isspace():
                k = j
                while k < n and text[k].isspace():
                    k += 1
                nxt = text[k] if k < n else ""
                paragraph_break = "\n\n" in text[j:k] or "\n" in text[j:k] and not nxt
                if ch == "." and _is_abbreviation(text, start, i):
                    boundary = paragraph_break
                elif nxt and (nxt.isupper() or nxt.isdigit() or nxt in "\"'(“["):
                    boundary = True
                elif paragraph_break or not nxt:
                    boundary = True
            if boundary:
                seg = text[start:j]
                if seg.strip():
                    lead = len(seg) - len(seg.lstrip())
                    out.append((seg.strip(), start + lead))
                start = j
                i = j
                continue
        elif ch == "\n" and text.startswith("\n\n", i):
            seg = text[start:i]
            if seg.strip():
                lead = len(seg) - len(seg.lstrip())
                out.append((seg.strip(), start + lead))
            start = i
        i += 1
    seg = text[start:]
    if seg.strip():
        lead = len(seg) - len(seg.lstrip())
        out.append((seg.strip(), start + lead))
    return out


def _is_abbreviation(text: str, start: int, dot: int) -> bool:
    m = re.search(r"([A-Za-z][A-Za-z.]*)$", text[start:dot])
    if not m:
        return False
    token = m.group(1).lower().rstrip(".")
    if token in _ABBREVIATIONS:
        return True
    tail = text[max(start, dot - 6):dot].lower()
    if tail.endswith("et al"):
        return True
    # Single capital initial such as "J. Smith".
    return len(token) == 1 and text[dot - 1].isupper()


_VOWEL_GROUPS = re.compile(r"[aeiouy]+")


def syllables(word: str) -> int:
    w = word.lower().strip("'")
    if not w:
        return 0
    if w.isdigit():
        return max(1, len(w) // 2)
    count = len(_VOWEL_GROUPS.findall(w))
    if w.endswith("e") and not w.endswith(("le", "ee", "ye")) and count > 1:
        count -= 1
    if w.endswith(("ed", "es")) and len(w) > 4 and w[-3] not in "aeiouytd" and count > 1:
        count -= 1
    return max(1, count)


def flesch_kincaid_grade(text: str, sentence_count: int | None = None) -> float:
    toks = [t for t in words(text) if not t[0].isdigit()]
    if not toks:
        return 0.0
    n_sent = sentence_count or max(1, len(split_sentences(text)))
    n_syll = sum(syllables(t) for t in toks)
    return 0.39 * (len(toks) / n_sent) + 11.8 * (n_syll / len(toks)) - 15.59


def coefficient_of_variation(values: list[float]) -> float:
    if len(values) < 2:
        return 0.0
    mean = sum(values) / len(values)
    if mean == 0:
        return 0.0
    var = sum((v - mean) ** 2 for v in values) / len(values)
    return math.sqrt(var) / mean


def sort_findings(findings: list[Finding]) -> list[Finding]:
    return sorted(findings, key=lambda f: (SEVERITY_ORDER.get(f.severity, 9), f.line, f.rule))
