"""Delimiter-safe clause splitter and distribution planner.

The rewriter edits the *raw* manuscript (``.tex``, ``.md`` or ``.txt``) and changes only
clause boundaries that sit outside ``{...}`` braces, inline math and comments:

* **Stacked subclauses** (two or more ``, and`` / ``, but`` / ``, yet`` / ``, so`` /
  ``, which`` / ``, while`` / ``, whereas`` joins) are split at the final boundary.
  ``"X does A, yet it leaves B"`` contracts to ``"X does A, not B"``.
* **Long compound predicates** (over 22 words, ``"... downloads X and verifies Y"``) are
  split into two sentences.

Words are only moved, never invented, so the rewriter cannot by itself hit the
calibrated length distribution (``profiles/all_journals.json``). It returns a ``plan``
that tells the writer which buckets to rebalance and which sentences break the local
rhythm rules. Every rewrite is
checked with ``fact_check.compare``; if any citation, reference, label, math span or
number changed, the original text is returned untouched.
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from pathlib import Path

from . import critic
from .common import split_sentences, words
from .fact_check import compare
from .latex_strip import detect_format, extract_sentences, strip_markup

MAX_PASSES = 4

_NEGATING_VERBS = frozenset(
    "leaves lacks misses ignores omits neglects overlooks skips excludes loses".split())
_PRONOUNS = r"(?:it|they|this|these|that|he|she|we)"
_CONTRACT_RE = re.compile(
    rf"^\s*{_PRONOUNS}\s+(?P<verb>[a-z]+)\s+(?P<obj>[^,;]+?)(?P<end>[.!?]?[\"')\]]*)\s*$",
    re.I)
_DANGLING_COMPLEMENT = frozenset(
    "open unanswered untested unresolved unexplained unclear aside out behind intact "
    "unchanged unaddressed undone".split())
_CONNECTORS = {
    "and": "", "but": "However, ", "yet": "However, ", "so": "As a result, ",
    "which": "This ", "while": "", "whereas": "By contrast, ",
}
_SUBORDINATORS = frozenset(
    "because although though when whenever if since unless while whereas after before as "
    "once until whether".split())


@dataclass
class Edit:
    rule: str
    line: int
    before: str
    after: str


@dataclass
class RewriteResult:
    text: str
    edits: list[Edit] = field(default_factory=list)
    unresolved: list[Edit] = field(default_factory=list)
    plan: list[str] = field(default_factory=list)
    distribution: dict[str, float] = field(default_factory=dict)
    fact_diff: dict = field(default_factory=dict)


# ------------------------------------------------------------------------- helpers

def _comment_mask(text: str, fmt: str) -> list[bool]:
    mask = [False] * len(text)
    if fmt == "tex":
        for m in re.finditer(r"(?<!\\)%[^\n]*", text):
            for k in range(m.start(), m.end()):
                mask[k] = True
    elif fmt == "md":
        for m in re.finditer(r"`[^`\n]*`|<!--.*?-->", text, re.S):
            for k in range(m.start(), m.end()):
                mask[k] = True
    return mask


def _mask(text: str, fmt: str) -> list[bool]:
    return [a or b for a, b in zip(critic.protected_mask(text), _comment_mask(text, fmt))]


def _n_words(raw: str, fmt: str) -> int:
    return len(words(strip_markup(raw, fmt)))


def _capitalize(tail: str) -> str:
    if tail and tail[0].islower():
        return tail[0].upper() + tail[1:]
    return tail


def _has_subject(tail: str) -> bool:
    """Can ``tail`` stand alone as a sentence (does it start with a subject)?"""
    m = re.match(r"\s*([A-Za-z]+)", tail)
    if not m:
        return tail.lstrip()[:1] in ("\\", "$") or tail.lstrip()[:1].isdigit()
    first = m.group(1)
    if first[0].isupper():
        return True
    low = first.lower()
    if low in {"not", "also", "then", "thus", "therefore", "hence", "only"}:
        return False
    return not (critic._finite_verb(low) or low.endswith("ing"))


def _ws_after(text: str, pos: int) -> tuple[str, int]:
    m = re.match(r"\s*", text[pos:])
    ws = m.group(0)
    return ("\n" if "\n" in ws else " "), pos + len(ws)


def _end_of(head: str) -> str:
    head = head.rstrip()
    return head if head.endswith((".", "!", "?")) else head + "."


# --------------------------------------------------------------------- single fixes

def split_stacked(sentence: str, fmt: str = "tex") -> str | None:
    """Split a sentence with 2+ clause joins at its final join, or return ``None``."""
    mask = _mask(sentence, fmt)
    joins = critic.find_joins(sentence, mask)
    if len(joins) < 2:
        return None
    j = joins[-1]
    head = sentence[:j.start]
    ws, tail_start = _ws_after(sentence, j.end)
    tail = sentence[tail_start:]
    if j.word in ("but", "yet"):
        m = _CONTRACT_RE.match(tail)
        if m and m.group("verb").lower() in _NEGATING_VERBS:
            obj = m.group("obj").strip()
            last = obj.split()[-1].lower() if obj.split() else ""
            if (len(obj.split()) <= 6 and last not in _DANGLING_COMPLEMENT
                    and not last.endswith(("ed", "en"))):
                return f"{head.rstrip()}, not {obj}{m.group('end')}"
    if j.word == "which":
        return f"{_end_of(head)}{ws}This {tail}"
    if not _has_subject(tail):
        return None
    connector = _CONNECTORS[j.word]
    new_tail = connector + tail if connector else _capitalize(tail)
    return f"{_end_of(head)}{ws}{new_tail}"


def _subject_for(head: str, fmt: str) -> str:
    plain = words(strip_markup(head, fmt))
    for idx, w in enumerate(plain):
        if idx and critic._finite_verb(w):
            subj = plain[:idx]
            if len(subj) == 1 and subj[0].lower() in {"we", "they", "i", "he", "she"}:
                return subj[0].capitalize() if subj[0] != "i" else "I"
            low = w.lower()
            return "It" if low.endswith("s") and not low.endswith("ss") else "They"
    return "They"


def split_compound(sentence: str, fmt: str = "tex") -> str | None:
    """Split a 22+ word ``... X and <verb> Y`` sentence into two, or return ``None``."""
    if _n_words(sentence, fmt) <= critic.COMPOUND_MIN_LEN:
        return None
    mask = _mask(sentence, fmt)
    cp = critic.find_compound_predicate(sentence, mask)
    if cp is None:
        return None
    head = sentence[:cp.and_start]
    rest = sentence[cp.verb_start:]
    first = re.match(r"\s*\W*([A-Za-z]+)", strip_markup(head, fmt))
    if first and first.group(1).lower() in _SUBORDINATORS:
        return None  # the compound sits inside a subordinate clause
    rest_mask = mask[cp.verb_start:]
    if any(ch == "," and not rest_mask[i] for i, ch in enumerate(rest)):
        return None  # a main clause may follow; splitting would orphan it
    if _n_words(head, fmt) < 4 or _n_words(rest, fmt) < 3:
        return None
    ws = "\n" if "\n" in sentence[cp.and_start:cp.verb_start] else " "
    return f"{_end_of(head)}{ws}{_subject_for(head, fmt)} {rest}"


def fix_sentence(sentence: str, fmt: str = "tex") -> tuple[str, list[str], bool]:
    """Apply clause fixes until stable.

    Returns ``(new_text, rules_applied, unresolved)``; ``unresolved`` is True when a piece
    still stacks two or more joins that could not be split safely.
    """
    current = sentence
    rules: list[str] = []
    for _ in range(MAX_PASSES * 2):
        changed = False
        for piece, off in reversed(split_sentences(current)):
            new, rule = split_stacked(piece, fmt), "stacked-subclauses"
            if new is None:
                new, rule = split_compound(piece, fmt), "compound-predicate"
            if new and new != piece:
                current = current[:off] + new + current[off + len(piece):]
                rules.append(rule)
                changed = True
                break
        if not changed:
            break
    unresolved = any(len(critic.find_joins(piece, _mask(piece, fmt))) >= 2
                     for piece, _ in split_sentences(current))
    return current, rules, unresolved


# ------------------------------------------------------------------- whole document

def _prose_blocks(text: str, fmt: str) -> list[tuple[int, int]]:
    """(start, end) char spans of consecutive prose lines."""
    raw_lines = text.split("\n")
    stripped = strip_markup(text, fmt).split("\n")
    spans: list[tuple[int, int]] = []
    pos = 0
    cur: int | None = None
    for raw, plain in zip(raw_lines, stripped):
        is_prose = bool(re.search(r"[A-Za-z]{2,}", plain))
        if is_prose and cur is None:
            cur = pos
        elif not is_prose and cur is not None:
            spans.append((cur, pos - 1))
            cur = None
        pos += len(raw) + 1
    if cur is not None:
        spans.append((cur, len(text)))
    return spans


def plan_distribution(text: str, fmt: str, profile: critic.LengthProfile | None = None
                      ) -> tuple[list[str], dict[str, float]]:
    profile = profile or critic.load_profile()
    target = profile.distribution
    sents = extract_sentences(text, fmt)
    lengths = [s.n_words for s in sents]
    dist = critic.length_distribution(lengths)
    plan: list[str] = []
    n = len(lengths)
    if n < critic.MIN_SENTENCES:
        plan.append(f"Only {n} prose sentences; bucket shares are advisory below "
                    f"{critic.MIN_SENTENCES}.")
    for label, _, _ in critic.BUCKETS:
        delta = round((dist[label] - target[label]) * n)
        if abs(dist[label] - target[label]) > profile.tolerance + 1e-9 \
                and delta:
            verb = "Remove" if delta > 0 else "Add"
            plan.append(f"{verb} about {abs(delta)} sentence(s) in the {label}-word bucket "
                        f"(now {dist[label]:.0%}, target {target[label]:.0%}).")
    longest = sorted((s for s in sents if s.n_words >= 25), key=lambda s: -s.n_words)
    if dist["33+"] > target["33+"] + profile.tolerance and longest:
        plan.append("Split first: " + ", ".join(f"L{s.line} ({s.n_words}w)"
                                                  for s in longest[:5]))
    for f in critic.analyze(sents, profile=profile).findings:
        if f.rule in ("two-long-then-short", "monotonous-paragraph"):
            plan.append(f"L{f.line} {f.rule}: {f.message}")
    return plan, dist


def rewrite_text(text: str, fmt: str = "tex",
                 profile: critic.LengthProfile | None = None) -> RewriteResult:
    text = text.replace("\r\n", "\n")
    line_starts = [0] + [m.end() for m in re.finditer(r"\n", text)]

    def line_of(off: int) -> int:
        return sum(1 for s in line_starts if s <= off)

    replacements: list[tuple[int, int, str]] = []
    edits: list[Edit] = []
    unresolved: list[Edit] = []
    for b_start, b_end in _prose_blocks(text, fmt):
        block = text[b_start:b_end]
        for sent, off in split_sentences(block):
            new, rules, stuck = fix_sentence(sent, fmt)
            abs_off = b_start + off
            if rules:
                replacements.append((abs_off, abs_off + len(sent), new))
                edits.append(Edit(",".join(sorted(set(rules))), line_of(abs_off), sent, new))
            if stuck:
                unresolved.append(Edit("stacked-subclauses", line_of(abs_off), sent, new))
    out = text
    for start, end, new in sorted(replacements, reverse=True):
        out = out[:start] + new + out[end:]
    diff = compare(text, out)
    if diff:  # never ship a rewrite that touched a fact
        out, edits = text, []
    plan, dist = plan_distribution(out, fmt, profile)
    return RewriteResult(out, edits, unresolved, plan, dist, diff)


def rewrite_file(path: str | Path, output: str | Path | None = None,
                 profile: str | Path | None = None) -> RewriteResult:
    p = Path(path)
    result = rewrite_text(p.read_text(encoding="utf-8", errors="replace"), detect_format(p),
                          critic.load_profile(profile))
    if output:
        Path(output).write_text(result.text, encoding="utf-8")
    return result
