"""Anti-AI stylometric engine: burstiness, cliche, em-dash and repetition repair with a score gate.

Pipeline (every pass edits prose only; math, braces, citations and labels are protected):

1. ``scholar_humanize.rewriter`` splits stacked and compound sentences (fact-safe).
2. AI cliches are replaced with plain academic words; filler frames are deleted.
3. Em-dashes become commas (pairs) or a comma (single).
4. Repeated verbs/adjectives inside a 3-sentence window are swapped for an unused synonym.
5. ``fact_check.compare`` must report zero changed numbers, citations, refs or math, otherwise the
   rewrite is discarded.
6. The Stylometric Human-Likeness Score (0-100) must reach ``min_score`` (default 90) or the run
   is BLOCKED. The engine never invents content, so remaining distribution gaps are reported as
   concrete rewrite instructions for the Writer (human or Claude) to apply.
"""

from __future__ import annotations

import json
import re
import statistics
from collections.abc import Callable
from dataclasses import dataclass, field
from pathlib import Path

from scholar_humanize import critic
from scholar_humanize.common import STOPWORDS, split_sentences
from scholar_humanize.fact_check import compare
from scholar_humanize.latex_strip import detect_format, extract_sentences
from scholar_humanize.repetition import stem
from scholar_humanize.rewriter import _prose_blocks, rewrite_text
from structural_dpo_collector import log_pair
from studio_common import STATE, GateResult, Issue

MIN_SCORE = 90.0

#: (label, low, high) sentence-length buckets in words, with the human target shares.
BUCKETS: tuple[tuple[str, int, int | None], ...] = (
    ("<=10", 1, 10), ("11-16", 11, 16), ("17-24", 17, 24), ("25-32", 25, 32), ("33+", 33, None),
)
TARGET = {"<=10": 0.12, "11-16": 0.30, "17-24": 0.35, "25-32": 0.15, "33+": 0.08}
MIN_SENTENCES_FOR_DISTRIBUTION = 10


def _forms(base: str, rep: str, kind: str) -> list[tuple[str, str]]:
    """Inflect a verb cliche and its replacement (kind: 'e' verbs ending in e, 'c' consonant)."""
    if kind == "e":  # underscore -> underscores/underscored/underscoring
        b, r = base[:-1], rep
        def ing(w):
            return w[:-1] + "ing" if w.endswith("e") and not w.endswith("ee") else w + "ing"
        def ed(w):
            return w + "d" if w.endswith("e") else w + "ed"
        return [(base, rep), (base + "s", rep + "s"), (b + "ed", ed(r)), (b + "ing", ing(r))]
    def ing(w):
        return w[:-1] + "ing" if w.endswith("e") else w + "ing"
    def ed(w):
        return {"show": "showed", "use": "used", "begin": "began"}.get(w, w + "ed")
    return [(base, rep), (base + "s", rep + "s"), (base + "ed", ed(rep)), (base + "ing", ing(rep))]


def _build_cliches() -> list[tuple[str, str]]:
    pairs: list[tuple[str, str]] = [
        # filler frames (deleted)
        (r"it is (?:worth noting|important to note|interesting to note|noteworthy) that ", ""),
        (r"it should be noted that ", ""),
        (r"needless to say, ", ""),
        (r"in today's (?:fast-paced|rapidly evolving|ever-changing) (?:world|landscape), ", ""),
        # phrase-level
        (r"(?:stands|serves) as a testament to", "shows"),
        (r"is a testament to", "shows"),
        (r"a testament to", "evidence of"),
        (r"testaments? to", "evidence of"),
        (r"plays an? (?:pivotal|crucial|vital|key) role in", "is central to"),
        (r"played an? (?:pivotal|crucial|vital|key) role in", "was central to"),
        (r"play an? (?:pivotal|crucial|vital|key) role in", "are central to"),
        (r"playing an? (?:pivotal|crucial|vital|key) role in", "being central to"),
        (r"in the realm of", "in"),
        (r"within the realm of", "within"),
        (r"the realm of", "the field of"),
        (r"a (?:rich )?tapestry of", "a mix of"),
        (r"a myriad of", "many"),
        (r"navigat(?:e|es|ed|ing) the complexit(?:y|ies) of", "handle"),
        (r"pav(?:e|es|ed|ing) the way for", "enable"),
        (r"shed(?:s|ding)? light on", "clarify"),
        (r"in conclusion, ", ""),
        # single words
        (r"pivotal", "key"), (r"intricate", "complex"), (r"intricacies", "details"),
        (r"groundbreaking", "new"), (r"cutting-edge", "recent"), (r"state-of-the-art", "leading"),
        (r"realms?", "field"), (r"tapestry", "mix"), (r"myriad", "many"),
        (r"meticulous", "careful"), (r"meticulously", "carefully"),
        (r"seamless", "smooth"), (r"seamlessly", "smoothly"),
        (r"paramount", "essential"), (r"multifaceted", "complex"),
        (r"commendable", "useful"), (r"invaluable", "valuable"),
        (r"holistic", "complete"), (r"synergy", "interaction"), (r"synergistic", "combined"),
        (r"noteworthy", "notable"), (r"ever-evolving", "changing"),
    ]
    verbs = [("delve into", "examine", "e"), ("underscore", "show", "e"),
             ("foster", "support", "c"), ("leverage", "use", "e"), ("utilize", "use", "e"),
             ("showcase", "show", "e"), ("harness", "use", "c"), ("unveil", "reveal", "c"),
             ("embark on", "begin", "c"), ("bolster", "strengthen", "c"),
             ("streamline", "simplify", "e"), ("elucidate", "explain", "e")]
    for base, rep, kind in verbs:
        if " " in base:  # "delve into" -> inflect the verb only
            verb, tail = base.split(" ", 1)
            for v, r in _forms(verb, rep, kind):
                pairs.append((rf"{v} {tail}", r))
        else:
            pairs.extend(_forms(base, rep, kind))
    pairs.append((r"delv(?:e|es|ed|ing)", "examine"))
    return pairs


CLICHES = _build_cliches()
CLICHE_WORDS: tuple[str, ...] = ("delve", "pivotal", "testament", "underscore", "tapestry", "realm", "foster",
                "intricate", "groundbreaking", "leverage", "utilize", "showcase", "meticulous",
                "seamless", "paramount", "multifaceted", "myriad", "harness", "unveil")
# Deleted frames swallow the next letter so it can be re-capitalised; other patterns carry an
# optional leading article so "an intricate" becomes "a complex", never "an complex".
_CLICHE_RE = [(re.compile(rf"\b{p}([A-Za-z])", re.I) if not rep else
               re.compile(rf"(?:\b(an?|An?)\s+)?\b{p}\b", re.I), rep) for p, rep in CLICHES]
_CLICHE_SCAN = re.compile(r"\b(?:" + "|".join(CLICHE_WORDS) + r")\w*", re.I)

_DASH = re.compile(r"\s*(?:—|---|(?<=\s)--(?=\s))\s*")

#: Swap groups for repeated verbs/adjectives inside the 3-sentence window.
SYNONYMS: dict[str, list[str]] = {
    "show": ["indicate", "reveal"], "shows": ["indicates", "reveals"],
    "showed": ["indicated", "revealed"], "shown": ["indicated", "revealed"],
    "demonstrate": ["show", "confirm"], "demonstrates": ["shows", "confirms"],
    "demonstrated": ["showed", "confirmed"],
    "improve": ["raise", "strengthen"], "improves": ["raises", "strengthens"],
    "improved": ["raised", "strengthened"],
    "achieve": ["reach", "attain"], "achieves": ["reaches", "attains"],
    "achieved": ["reached", "attained"],
    "enhance": ["improve", "strengthen"], "enhances": ["improves", "strengthens"],
    "enhanced": ["improved", "strengthened"],
    "reveal": ["expose", "show"], "reveals": ["exposes", "shows"],
    "indicate": ["suggest", "show"], "indicates": ["suggests", "shows"],
    "highlight": ["stress", "point to"], "highlights": ["stresses", "points to"],
    "propose": ["introduce", "present"], "proposes": ["introduces", "presents"],
    "provide": ["give", "offer"], "provides": ["gives", "offers"],
    "significant": ["substantial", "marked"], "significantly": ["substantially", "markedly"],
    "substantial": ["large", "considerable"], "substantially": ["considerably", "markedly"],
    "important": ["central", "key"], "crucial": ["essential", "central"],
    "notable": ["clear", "marked"], "notably": ["in particular", "especially"],
    "comprehensive": ["thorough", "broad"], "various": ["several", "different"],
    "effective": ["useful", "practical"], "efficient": ["economical", "lean"],
    "novel": ["new", "original"], "particularly": ["especially", "chiefly"],
    "furthermore": ["also", "in addition"], "moreover": ["also", "besides"],
    "additionally": ["also", "in addition"],
}
_SKIP_CONTEXT = re.compile(r"statistically\s+$|\bnot\s+$", re.I)
_REPEAT_SUFFIX = re.compile(r"(?:ive|ous|able|ible|ful|ize|ise|ized|ised|izes|ises|ated|ates)$")


@dataclass
class Edit:
    rule: str
    before: str
    after: str


@dataclass
class HumanizeResult:
    original: str
    text: str
    edits: list[Edit] = field(default_factory=list)
    score: float = 0.0
    components: dict = field(default_factory=dict)
    distribution: dict = field(default_factory=dict)
    gate: GateResult = field(default_factory=lambda: GateResult("stylometric"))
    fact_diff: dict = field(default_factory=dict)

    @property
    def passed(self) -> bool:
        return self.gate.passed


# ------------------------------------------------------------------ masked substitution

def _editable(text: str, fmt: str) -> list[bool]:
    """True where a character is prose that may be edited."""
    ok = [False] * len(text)
    for s, e in _prose_blocks(text, fmt):
        for i in range(s, min(e, len(text))):
            ok[i] = True
    if fmt == "tex":
        mask = critic.protected_mask(text)
        ok = [a and not b for a, b in zip(ok, mask)]
        for m in re.finditer(r"(?<!\\)%.*", text):  # comments
            for i in range(m.start(), m.end()):
                ok[i] = False
        for m in re.finditer(r"\\[A-Za-z]+\*?", text):  # macro names
            for i in range(m.start(), m.end()):
                ok[i] = False
    elif fmt == "md":
        for m in re.finditer(r"`[^`]*`|\$[^$]*\$|\[[^\]]*\]\([^)]*\)|\[@[^\]]*\]", text):
            for i in range(m.start(), m.end()):
                ok[i] = False
    return ok


def _sub(text: str, fmt: str, pattern: re.Pattern, repl: Callable[[re.Match], str],
         rule: str, edits: list[Edit]) -> str:
    ok = _editable(text, fmt)
    out, last = [], 0
    for m in pattern.finditer(text):
        if not all(ok[m.start():m.end()]) or m.start() < last:
            continue
        new = repl(m)
        if new == m.group(0):
            continue
        out.append(text[last:m.start()])
        out.append(new)
        edits.append(Edit(rule, m.group(0), new))
        last = m.end()
    out.append(text[last:])
    return "".join(out)


def _match_case(src: str, rep: str) -> str:
    if rep and src[:1].isupper():
        return rep[0].upper() + rep[1:]
    return rep


def _at_sentence_start(text: str, pos: int) -> bool:
    j = pos - 1
    while j >= 0 and text[j] in " \t\n{":
        j -= 1
    if j < 0 or text[j] in ".!?:":
        return True
    gap = text[j + 1:pos]
    return "\n\n" in gap or (text[j] == "}" and "\n" in gap)  # new paragraph / after heading


def strip_cliches(text: str, fmt: str, edits: list[Edit]) -> str:
    for pat, rep in _CLICHE_RE:
        def repl(m, rep=rep, src=text):  # src: the text this pass matches against
            if not rep:  # deleted frame: keep the swallowed first letter of the next word
                nxt = m.group(1)
                return nxt.upper() if _at_sentence_start(src, m.start()) else nxt
            art = m.group(1)
            core = m.group(0)[len(art) + 1:].lstrip() if art else m.group(0)
            new = _match_case(core, rep)
            if art:
                vowel = new[:1].lower() in "aeiou"
                a = ("An" if vowel else "A") if art[0].isupper() else ("an" if vowel else "a")
                return f"{a} {new}"
            return new
        text = _sub(text, fmt, pat, repl, "cliche", edits)
    return text


def fix_dashes(text: str, fmt: str, edits: list[Edit]) -> str:
    if fmt == "md":  # keep markdown horizontal rules
        lines = text.split("\n")
        keep = {i for i, ln in enumerate(lines) if re.fullmatch(r"\s*-{3,}\s*", ln)}
        if keep:
            parts = []
            for i, ln in enumerate(lines):
                parts.append(ln if i in keep else fix_dashes(ln, "txt", edits))
            return "\n".join(parts)
    return _sub(text, fmt, _DASH, lambda m: ", ", "em-dash", edits)


def reduce_repetition(text: str, fmt: str, edits: list[Edit], window: int = 3
                      ) -> tuple[str, list[str]]:
    """Swap repeated verbs/adjectives in a sliding 3-sentence window; return unresolved repeats."""
    unresolved: list[str] = []
    ok = _editable(text, fmt)
    replacements: list[tuple[int, int, str, str]] = []
    for b_start, b_end in _prose_blocks(text, fmt):
        block = text[b_start:b_end]
        history: list[set[str]] = []
        for sent, off in split_sentences(block):
            used = set().union(*history[-(window - 1):]) if history else set()
            here: set[str] = set()
            for m in re.finditer(r"[A-Za-z][A-Za-z\-]+", sent):
                w = m.group(0).lower()
                abs_s = b_start + off + m.start()
                if w in STOPWORDS or len(w) < 4:
                    continue
                key = stem(w)
                if key in used and key not in here:
                    if (w in SYNONYMS and all(ok[abs_s:abs_s + len(w)])
                            and not _SKIP_CONTEXT.search(sent[:m.start()])):
                        choice = next((c for c in SYNONYMS[w] if stem(c.split()[0])
                                       not in used | here), None)
                        if choice:
                            replacements.append((abs_s, abs_s + len(w), m.group(0),
                                                 _match_case(m.group(0), choice)))
                            here.add(stem(choice.split()[0]))
                            continue
                    if w in SYNONYMS or _REPEAT_SUFFIX.search(w):
                        unresolved.append(w)
                here.add(key)
            history.append(here)
    for s, e, before, after in sorted(replacements, reverse=True):
        text = text[:s] + after + text[e:]
        edits.append(Edit("repetition", before, after))
    return text, unresolved


# --------------------------------------------------------------------------- scoring

def bucket_of(n: int) -> str:
    for label, lo, hi in BUCKETS:
        if n >= lo and (hi is None or n <= hi):
            return label
    return BUCKETS[0][0]


def distribution(lengths: list[int]) -> dict[str, float]:
    n = len(lengths) or 1
    return {label: sum(1 for x in lengths if bucket_of(x) == label) / n for label, *_ in BUCKETS}


def score_text(text: str, fmt: str = "tex", unresolved_repeats: list[str] | None = None
               ) -> tuple[float, dict, dict, list[Issue]]:
    """Return (score, components, distribution, issues) for already-revised text."""
    sents = extract_sentences(text, fmt)
    lengths = [s.n_words for s in sents]
    issues: list[Issue] = []
    comp: dict[str, float] = {}
    dist = distribution(lengths)

    if len(lengths) >= MIN_SENTENCES_FOR_DISTRIBUTION:
        l1 = sum(abs(dist[k] - TARGET[k]) for k in TARGET)
        comp["distribution"] = round(30 * max(0.0, 1 - l1), 2)
        for k in TARGET:
            gap = dist[k] - TARGET[k]
            if abs(gap) > 0.08:
                verb = "Split or trim" if gap > 0 and k in ("25-32", "33+") else (
                    "Merge or extend" if gap > 0 else "Add")
                issues.append(Issue("MEDIUM", "burstiness", f"bucket {k}: {dist[k]:.0%} vs "
                                    f"target {TARGET[k]:.0%}", suggestion=f"{verb} sentences "
                                    f"so the {k}-word bucket moves toward {TARGET[k]:.0%}."))
    else:
        comp["distribution"] = 30.0
    cv = statistics.pstdev(lengths) / statistics.mean(lengths) if len(lengths) > 1 else 0.5
    comp["variation"] = round(10 * min(1.0, cv / 0.45), 2)
    if len(lengths) >= 4 and cv < 0.3:
        issues.append(Issue("MEDIUM", "uniform-pacing", f"length CV {cv:.2f} < 0.30",
                            suggestion="Mix one short anchor sentence (<=10 words) into each "
                                       "paragraph."))

    plain = " ".join(s.text for s in sents)
    cliches = _CLICHE_SCAN.findall(plain)
    comp["cliches"] = max(0.0, 20 - 5 * len(cliches))
    for c in sorted(set(cliches)):
        issues.append(Issue("HIGH", "ai-cliche", f"'{c}' remains"))
    dashes = len(re.findall(r"—|---", text))
    comp["dashes"] = max(0.0, 10 - 5 * dashes)
    if dashes:
        issues.append(Issue("HIGH", "em-dash", f"{dashes} em-dash(es) remain"))
    reps = unresolved_repeats if unresolved_repeats is not None else []
    comp["repetition"] = max(0.0, 15 - 3 * len(reps))
    for w in sorted(set(reps)):
        issues.append(Issue("LOW", "repetition", f"'{w}' repeats inside a 3-sentence window",
                            suggestion="Rephrase one occurrence."))
    openers = [s.words[0].lower() for s in sents if s.words]
    repeats = sum(1 for a, b in zip(openers, openers[1:]) if a == b)
    comp["openers"] = max(0.0, 10 - 4 * repeats)
    if repeats:
        issues.append(Issue("MEDIUM", "repeated-opener",
                            f"{repeats} consecutive sentence pair(s) share the first word"))
    hedges = len(re.findall(r"\b(?:may|might|could|potentially|possibly)\b", plain, re.I))
    comp["hedging"] = 5.0 if hedges <= max(1, len(sents) // 4) else 2.0
    score = round(sum(comp.values()), 1)
    return score, comp, dist, issues


# ----------------------------------------------------------------------------- driver

def humanize_text(text: str, fmt: str = "tex", min_score: float = MIN_SCORE,
                  log: bool = True, source: str = "stylometric_humanizer") -> HumanizeResult:
    original = text.replace("\r\n", "\n")
    edits: list[Edit] = []
    rw = rewrite_text(original, fmt)
    out = rw.text
    edits.extend(Edit("split:" + e.rule, e.before, e.after) for e in rw.edits)
    out = strip_cliches(out, fmt, edits)
    out = fix_dashes(out, fmt, edits)
    out, unresolved = reduce_repetition(out, fmt, edits)

    diff = compare(original, out)
    if diff:  # never ship a rewrite that moved a fact
        out, edits = original, []
    score, comp, dist, issues = score_text(out, fmt, unresolved)
    gate = GateResult("stylometric", issues, {"score": score, "min_score": min_score,
                                               "edits": len(edits)})
    if diff:
        gate.issues.insert(0, Issue("HIGH", "fact-drift", "automatic rewrite changed protected "
                                    "facts and was discarded: " + json.dumps(diff)[:300]))
    if score < min_score:
        gate.issues.insert(0, Issue("HIGH", "score-gate", f"Stylometric Human-Likeness Score "
                                    f"{score:.1f} < {min_score:.0f}", suggestion="Apply the "
                                    "MEDIUM suggestions, then rerun `humanize`."))
    if log and out != original:
        _log_pairs(original, out, source)
    return HumanizeResult(original, out, edits, score, comp, dist, gate, diff)


def _log_pairs(original: str, revised: str, source: str) -> None:
    a = re.split(r"\n\s*\n", original)
    b = re.split(r"\n\s*\n", revised)
    chunks = zip(a, b) if len(a) == len(b) else [(original, revised)]
    for old, new in chunks:
        if old.strip() != new.strip():
            log_pair(old.strip()[:6000], new.strip()[:6000], "stylometric", source)


def humanize_file(path: str | Path, output: str | Path | None = None,
                  min_score: float = MIN_SCORE, log: bool = True) -> HumanizeResult:
    p = Path(path)
    res = humanize_text(p.read_text(encoding="utf-8", errors="replace"), detect_format(p),
                        min_score, log)
    if output:
        Path(output).write_text(res.text, encoding="utf-8")
    return res


def dynamic_blocklist() -> list[str]:
    data = json.loads((STATE / "humanize" / "dynamic_blocklist.json").read_text(encoding="utf-8"))
    return [p["phrase"] for p in data.get("phrases", [])]
