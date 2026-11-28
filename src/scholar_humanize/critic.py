"""Cadence critic: document-wide length distribution, local rhythm and clause hygiene.

Three rule families, all measured on prose sentences only (``latex_strip`` already
drops captions, display math, floats and bibliography entries):

1. **Distribution.** The share of sentences in each length bucket must sit within
   +/-4 percentage points of the active length profile. The default profile is
   ``profiles/all_journals.json``, a cross-journal calibration written by
   ``scholar-humanize calibrate`` (seeded at 12/30/35/15/8, mean ~18.5 words).
   Every 33+ word sentence must be one clean main clause.
2. **Local rhythm.** Two consecutive sentences over 24 words must be followed by a
   sentence of 12 words or fewer, and no paragraph of 4+ sentences may be monotonous.
3. **Clause hygiene.** No sentence may stack two or more clause joins (``, and`` /
   ``, but`` / ``, yet`` / ``, so`` / ``, which`` / ``, while`` / ``, whereas``), and no
   sentence over 22 words may chain two finite verb phrases with a bare ``and <verb>``.

Clause scanning is delimiter-safe: joins inside ``{...}`` or inline math never count.
"""

from __future__ import annotations

import json
import re
import statistics
from dataclasses import dataclass
from pathlib import Path

from .common import Finding, Report, Sentence, snippet

# --------------------------------------------------------------------------- targets

#: (label, low, high) word-count buckets; ``None`` means open-ended.
BUCKETS: tuple[tuple[str, int, int | None], ...] = (
    ("1-8", 1, 8),
    ("9-16", 9, 16),
    ("17-24", 17, 24),
    ("25-32", 25, 32),
    ("33+", 33, None),
)
#: Seed targets, used only when the profile file is missing.
TARGET_DISTRIBUTION: dict[str, float] = {
    "1-8": 0.12, "9-16": 0.30, "17-24": 0.35, "25-32": 0.15, "33+": 0.08,
}
TOLERANCE = 0.04
TARGET_MEAN = (18.0, 19.0)
MEAN_SLACK = 1.0          # flag the mean outside the target range +/- this
PROFILE_DIR = Path(__file__).resolve().parent / "profiles"
DEFAULT_PROFILE = PROFILE_DIR / "all_journals.json"
MIN_SENTENCES = 20        # bucket shares are noise below this
LONG_LEN = 24             # "long" for the two-long-then-short rule
SHORT_LEN = 12            # the sentence after two long ones must be this short or shorter
MONOTONE_MIN_SENTS = 4
MONOTONE_MIN_STD = 4.0
COMPOUND_MIN_LEN = 22     # sentences above this may not chain "X and <verb> Y"

COORD_JOINS = ("and", "but", "yet", "so")
REL_JOINS = ("which", "while", "whereas")


@dataclass(frozen=True)
class LengthProfile:
    """Target sentence-length distribution, as written by ``scholar-humanize calibrate``."""

    name: str
    distribution: dict[str, float]
    tolerance: float = TOLERANCE
    target_mean: tuple[float, float] = TARGET_MEAN

    @classmethod
    def seed(cls) -> LengthProfile:
        return cls("all_journals (seed)", dict(TARGET_DISTRIBUTION))


def load_profile(path: str | Path | None = None) -> LengthProfile:
    """Load a length profile; ``None`` means the default ``all_journals`` profile."""
    p = Path(path) if path else DEFAULT_PROFILE
    try:
        data = json.loads(p.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        if path:
            raise ValueError(f"cannot read length profile {p}") from None
        return LengthProfile.seed()
    dist = {label: float(data["distribution"][label]) for label, _, _ in BUCKETS}
    total = sum(dist.values())
    if total <= 0:
        raise ValueError(f"length profile {p} has an empty distribution")
    dist = {k: v / total for k, v in dist.items()}
    mean = data.get("target_mean") or TARGET_MEAN
    return LengthProfile(str(data.get("name", p.stem)), dist,
                         float(data.get("tolerance", TOLERANCE)),
                         (float(mean[0]), float(mean[1])))


def bucket_of(n_words: int) -> str:
    for label, lo, hi in BUCKETS:
        if n_words >= lo and (hi is None or n_words <= hi):
            return label
    return BUCKETS[0][0]


# ------------------------------------------------------------ delimiter-safe scanning

def protected_mask(text: str) -> list[bool]:
    """Return ``mask[i] = True`` where ``text[i]`` sits inside braces or math.

    Covers ``{...}`` (any depth, so ``\\cite{a,b}`` and ``\\emph{x, and y}`` are shielded),
    ``$...$``, ``$$...$$``, ``\\(...\\)`` and ``\\[...\\]``. Escaped ``\\{``, ``\\}`` and ``\\$``
    are literal characters.
    """
    n = len(text)
    mask = [False] * n
    depth = 0
    math: str | None = None  # closing delimiter of the open math span
    i = 0
    while i < n:
        ch = text[i]
        if ch == "\\" and i + 1 < n:
            nxt = text[i + 1]
            if math is None and nxt in "([":
                math = "\\)" if nxt == "(" else "\\]"
                mask[i] = mask[i + 1] = True
                i += 2
                continue
            if math is not None and text.startswith(math, i):
                mask[i] = mask[i + 1] = True
                math = None
                i += 2
                continue
            mask[i] = mask[i + 1] = depth > 0 or math is not None
            i += 2  # escaped char or macro start: never a delimiter
            continue
        if math is not None:
            mask[i] = True
            if text.startswith(math, i):
                for k in range(len(math)):
                    mask[i + k] = True
                i += len(math)
                math = None
                continue
            i += 1
            continue
        if ch == "$":
            math = "$$" if text.startswith("$$", i) else "$"
            for k in range(len(math)):
                mask[i + k] = True
            i += len(math)
            continue
        if ch == "{":
            depth += 1
            mask[i] = True
        elif ch == "}":
            mask[i] = True
            depth = max(0, depth - 1)
        else:
            mask[i] = depth > 0
        i += 1
    return mask


def _free(mask: list[bool], start: int, end: int) -> bool:
    return not any(mask[start:end])


_JOIN_RE = re.compile(
    r",\s+(?P<word>" + "|".join(COORD_JOINS + REL_JOINS) + r")\b", re.I)


@dataclass(frozen=True)
class Join:
    """A clause boundary: ``start`` is the comma, ``end`` is just past the joining word."""

    start: int
    end: int
    word: str

    @property
    def kind(self) -> str:
        return "coord" if self.word in COORD_JOINS else "rel"


def _is_serial_and(text: str, mask: list[bool], comma: int) -> bool:
    """True for the Oxford comma in a list ("precision, recall, and F1")."""
    prev = -1
    for k in range(comma - 1, -1, -1):
        if text[k] in ",;:(" and not mask[k]:
            prev = k
            break
    if prev < 0 or text[prev] != ",":
        return False
    item = re.findall(r"[A-Za-z0-9]+", text[prev + 1:comma].lower())
    if not item or len(item) > 3:
        return False
    if item[0] in COORD_JOINS + REL_JOINS + ("or", "nor"):
        return False  # "..., and it failed, and ..." is a clause chain, not a list
    return not any(w in _SUBJECT_PRONOUNS for w in item)


def find_joins(text: str, mask: list[bool] | None = None) -> list[Join]:
    """Clause joins outside braces and math, Oxford-comma list items excluded."""
    mask = mask if mask is not None else protected_mask(text)
    out: list[Join] = []
    for m in _JOIN_RE.finditer(text):
        if not _free(mask, m.start(), m.end()):
            continue
        word = m.group("word").lower()
        if word in ("and", "so") and _is_serial_and(text, mask, m.start()):
            continue
        if word == "so" and re.match(r"\s+(?:that|far|as|on)\b", text[m.end():], re.I):
            continue  # "so that", "so far", "and so on" are not clause joins
        out.append(Join(m.start(), m.end(), word))
    return out


# Finite-verb lexicon for the compound-predicate rule (base forms; -s/-es/-ed/-d added).
VERB_BASES = frozenset("""
accept achieve add adjust aggregate align allow analyse analyze apply assess assign avoid
build calculate capture check classify cluster collect combine compare compute confirm
construct convert correct create crop decode decrease define demonstrate derive describe
detect determine discard discuss download drop encode enforce estimate evaluate examine
exceed exclude expand explain explore extend extract filter find fit fix generate group
identify ignore implement improve include increase infer inspect introduce investigate
keep label learn load locate maintain map match measure merge minimize maximize normalize
normalise observe obtain omit optimize optimise outperform parse perform plot predict
preserve process produce project propose provide prune quantify rank read recover reduce
refine reject release remove render replace report represent require reset resolve
retain retrieve return reuse run sample save scale score select send show simulate skip
solve sort split store subtract summarize support test track train transform tune update
upload use validate verify write yield
""".split())
_IRREGULAR_FINITE = frozenset(
    "ran built found made kept held sent wrote took gave led showed shown chose drew".split())
OBJECT_STARTERS = frozenset("""
the a an its their our his her each every all both whether that how this these those
them it any no one two three several many most some only on in with for across against
using to into from over under at by per between within without through
""".split())
_SUBJECT_PRONOUNS = {"we", "they", "it", "i", "he", "she", "this", "these"}


def _finite_verb(word: str) -> bool:
    w = word.lower()
    if w in _IRREGULAR_FINITE:
        return True
    cands = {w}
    if w.endswith("ies"):
        cands.add(w[:-3] + "y")
    if w.endswith("ied"):
        cands.add(w[:-3] + "y")
    if w.endswith("es"):
        cands.add(w[:-2])
    if w.endswith("s"):
        cands.add(w[:-1])
    if w.endswith("ed"):
        cands.update({w[:-2], w[:-1]})
        if len(w) > 4 and w[-3] == w[-4]:
            cands.add(w[:-3])  # "dropped" -> "drop"
    return bool(cands & VERB_BASES)


_AND_VERB_RE = re.compile(r"(?<![,;])\s+and\s+(?P<verb>[A-Za-z]+)\s+(?P<next>[A-Za-z0-9\\$]+)")
_WORD_RE = re.compile(r"[A-Za-z]+")


@dataclass(frozen=True)
class CompoundPredicate:
    """``and_start`` is the space before ``and``; ``verb_start`` is the second verb."""

    and_start: int
    verb_start: int
    verb: str


def find_compound_predicate(text: str, mask: list[bool] | None = None) -> CompoundPredicate | None:
    """The last unpunctuated ``and <finite verb> <object>`` that follows another finite verb."""
    mask = mask if mask is not None else protected_mask(text)
    found: CompoundPredicate | None = None
    for m in _AND_VERB_RE.finditer(text):
        if not _free(mask, m.start(), m.end("verb")):
            continue
        verb, nxt = m.group("verb"), m.group("next")
        nxt_ok = nxt.lower() in OBJECT_STARTERS or nxt[0] in "\\$" or nxt[0].isdigit() \
            or nxt.lower().endswith("ly")
        if not (_finite_verb(verb) and nxt_ok):
            continue
        head_words = [w.group(0) for w in _WORD_RE.finditer(text[:m.start()])
                      if not any(mask[w.start():w.end()])]
        if not any(_finite_verb(w) for w in head_words[1:]):
            continue
        found = CompoundPredicate(m.start(), m.start("verb"), verb)
    return found


def stacked_clause_count(text: str) -> int:
    return len(find_joins(text))


def is_single_main_clause(text: str) -> bool:
    """No clause joins, no semicolons and no compound predicate outside braces/math."""
    mask = protected_mask(text)
    if any(ch == ";" and not mask[i] for i, ch in enumerate(text)):
        return False
    return not find_joins(text, mask) and find_compound_predicate(text, mask) is None


# ----------------------------------------------------------------------- the critic

def length_distribution(lengths: list[int]) -> dict[str, float]:
    n = len(lengths) or 1
    counts = {label: 0 for label, _, _ in BUCKETS}
    for v in lengths:
        if v > 0:
            counts[bucket_of(v)] += 1
    return {k: round(c / n, 4) for k, c in counts.items()}


def distribution_table(lengths: list[int], profile: LengthProfile | None = None) -> str:
    profile = profile or load_profile()
    dist = length_distribution(lengths)
    n = len(lengths)
    rows = [f"Sentence-length distribution vs {profile.name} "
            f"(+/-{profile.tolerance * 100:g} pts)",
            f"{'bucket':<7} {'count':>5} {'actual':>7} {'target':>7}  status"]
    for label, _, _ in BUCKETS:
        actual, target = dist[label], profile.distribution[label]
        ok = abs(actual - target) <= profile.tolerance + 1e-9
        count = round(actual * n)
        status = "ok" if ok else ("too many" if actual > target else "too few")
        rows.append(f"{label:<7} {count:>5} {actual:>7.1%} {target:>7.1%}  {status}")
    if lengths:
        lo, hi = profile.target_mean
        rows.append(f"mean {statistics.fmean(lengths):.1f} words (target {lo:g}-{hi:g})")
    return "\n".join(rows)


def _distribution_findings(sentences: list[Sentence], report: Report,
                           min_sentences: int, profile: LengthProfile) -> None:
    lengths = [s.n_words for s in sentences]
    dist = length_distribution(lengths)
    mean = statistics.fmean(lengths)
    report.metrics.update({
        "length_distribution": dist,
        "length_profile": profile.name,
        "length_distribution_target": {k: round(v, 4) for k, v in profile.distribution.items()},
        "distribution_max_deviation": round(
            max(abs(dist[k] - profile.distribution[k]) for k in dist), 4),
        "distribution_mean": round(mean, 2),
    })
    if len(lengths) < min_sentences:
        return
    first = sentences[0].line
    for label, _, _ in BUCKETS:
        actual, target = dist[label], profile.distribution[label]
        if abs(actual - target) > profile.tolerance + 1e-9:
            more = actual > target
            report.findings.append(Finding(
                "MEDIUM", "length-distribution", first,
                f"{label}-word sentences are {actual:.1%} of the document "
                f"(target {target:.1%} +/- {profile.tolerance:.0%}, {profile.name})",
                suggestion=_bucket_advice(label, more)))
    t_lo, t_hi = profile.target_mean
    if not t_lo - MEAN_SLACK <= mean <= t_hi + MEAN_SLACK:
        report.findings.append(Finding(
            "MEDIUM", "distribution-mean", first,
            f"mean sentence length {mean:.1f} words; the profile targets {t_lo:g}-{t_hi:g}",
            suggestion="Split long sentences if the mean is high; merge choppy ones if low."))


def _bucket_advice(label: str, too_many: bool) -> str:
    if label == "1-8":
        return ("Merge some short sentences into their neighbours." if too_many else
                "Add short anchor sentences that state a result plainly.")
    if label == "33+":
        return ("Split long sentences at the main clause boundary." if too_many else
                "One long, single-clause sentence may carry a definition or a method chain.")
    return (f"Move some {label}-word sentences into a neighbouring bucket by splitting or merging."
            if too_many else f"Rebalance so more sentences land in {label} words.")


def _rhythm_findings(sentences: list[Sentence], report: Report) -> None:
    for i in range(len(sentences) - 2):
        a, b, c = sentences[i], sentences[i + 1], sentences[i + 2]
        if not a.paragraph == b.paragraph == c.paragraph:
            continue
        if a.n_words > LONG_LEN and b.n_words > LONG_LEN and c.n_words > SHORT_LEN:
            report.findings.append(Finding(
                "MEDIUM", "two-long-then-short", c.line,
                f"two sentences over {LONG_LEN} words ({a.n_words}, {b.n_words}) are followed "
                f"by a {c.n_words}-word sentence (needs <= {SHORT_LEN})", snippet(c.text),
                f"Follow two long sentences with a short one of {SHORT_LEN} words or fewer."))
    paras: dict[int, list[Sentence]] = {}
    for s in sentences:
        paras.setdefault(s.paragraph, []).append(s)
    for group in paras.values():
        if len(group) < MONOTONE_MIN_SENTS:
            continue
        lens = [s.n_words for s in group]
        same_bucket = len({bucket_of(v) for v in lens}) == 1
        std = statistics.pstdev(lens)
        if same_bucket or std < MONOTONE_MIN_STD:
            why = f"all in the {bucket_of(lens[0])} bucket" if same_bucket \
                else f"std {std:.1f} < {MONOTONE_MIN_STD:g}"
            report.findings.append(Finding(
                "MEDIUM", "monotonous-paragraph", group[0].line,
                f"{len(group)} sentences with lengths {', '.join(map(str, lens))} ({why})",
                snippet(group[0].text),
                "Mix one short anchor and one longer explanatory sentence into the paragraph."))


def _clause_findings(sentences: list[Sentence], report: Report) -> None:
    for s in sentences:
        mask = protected_mask(s.text)
        joins = find_joins(s.text, mask)
        if len(joins) >= 2:
            words = ", ".join(f"', {j.word}'" for j in joins)
            report.findings.append(Finding(
                "HIGH" if s.n_words > LONG_LEN else "MEDIUM", "stacked-subclauses", s.line,
                f"{len(joins)} stacked clause joins ({words})", snippet(s.text),
                f"Split at the final ', {joins[-1].word}' and drop the repeated subject pronoun."))
        if s.n_words > COMPOUND_MIN_LEN:
            cp = find_compound_predicate(s.text, mask)
            if cp is not None:
                report.findings.append(Finding(
                    "MEDIUM", "compound-predicate", s.line,
                    f"{s.n_words}-word sentence chains two verb phrases with 'and {cp.verb}'",
                    snippet(s.text), f"Split before 'and {cp.verb}' into two sentences."))
        if s.n_words >= 33 and not is_single_main_clause(s.text):
            report.findings.append(Finding(
                "HIGH", "long-multi-clause", s.line,
                f"{s.n_words}-word sentence is not a single main clause",
                snippet(s.text),
                "A 33+ word sentence must be one clean main clause; split it."))


def analyze(sentences: list[Sentence], min_sentences: int = MIN_SENTENCES,
            profile: LengthProfile | str | Path | None = None) -> Report:
    """Run all three rule families over prose sentences.

    ``profile`` is a :class:`LengthProfile`, a path to a profile JSON, or ``None`` for the
    default cross-journal ``all_journals`` profile.
    """
    if not isinstance(profile, LengthProfile):
        profile = load_profile(profile)
    report = Report()
    sentences = [s for s in sentences if s.n_words > 0]
    if not sentences:
        return report
    _distribution_findings(sentences, report, min_sentences, profile)
    _rhythm_findings(sentences, report)
    _clause_findings(sentences, report)
    return report
