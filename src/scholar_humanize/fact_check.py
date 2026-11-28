"""Strict fact-preservation guard: citations, refs, labels, math and numbers must survive edits."""

from __future__ import annotations

import re
from collections import Counter
from pathlib import Path

CITE_CMD = re.compile(r"\\([a-zA-Z]*cite[a-zA-Z]*\*?)(?:\[[^\]]*\]){0,2}\{([^}]*)\}")
PANDOC_CITE = re.compile(r"\[(-?@[^\]]+)\]|(?<![\w@`])@([A-Za-z][\w:.-]*[\w])")
REF_CMD = re.compile(r"\\(eqref|autoref|cref|Cref|pageref|ref)\{([^}]*)\}")
LABEL_CMD = re.compile(r"\\label\{([^}]*)\}")
MATH = re.compile(
    r"\$\$.*?\$\$|\\\[.*?\\\]|\\\(.*?\\\)|(?<!\\)\$(?:\\\$|[^$])+?(?<!\\)\$|"
    r"\\begin\{(equation|align|gather|multline|eqnarray)\*?\}.*?\\end\{\1\*?\}",
    re.S,
)
FLOAT_NUM = re.compile(r"\b(Table|Tab\.|Figure|Fig\.|Equation|Eq\.|Section|Sec\.|Appendix)"
                       r"\s*~?\s*([A-Z]?\d+(?:\.\d+)*[a-z]?)", re.I)
GIT_HASH = re.compile(r"\b(?=[0-9a-f]*\d)(?=[0-9a-f]*[a-f])[0-9a-f]{7,40}\b")
CI = re.compile(r"\b\d{2}\s*\\?%\s*(?:CI|confidence interval)\b[^.;]{0,40}?"
                r"[\[(]\s*[-\u2212]?\d[\d.,]*\s*(?:,|to|\u2013|-)\s*[-\u2212]?\d[\d.,]*\s*[\])]",
                re.I)
NUMBER = re.compile(r"(?<![\w.])[-\u2212\u2013]?\d+(?:[.,]\d+)*(?:\s?%)?(?![\w])")


def _norm(s: str) -> str:
    return " ".join(s.split())


def extract_facts(text: str) -> dict[str, Counter]:
    text = text.replace("\r\n", "\n")
    facts: dict[str, Counter] = {k: Counter() for k in
                                 ("citations", "refs", "labels", "math", "floats", "hashes",
                                  "confidence_intervals", "numbers")}
    for m in CITE_CMD.finditer(text):
        for key in m.group(2).split(","):
            if key.strip():
                facts["citations"][key.strip()] += 1
    for m in PANDOC_CITE.finditer(text):
        if m.group(1):
            for key in re.findall(r"@([\w:.-]*\w)", m.group(1)):
                facts["citations"][key] += 1
        elif m.group(2) and "\\" not in text[max(0, m.start() - 1):m.start()]:
            facts["citations"][m.group(2)] += 1
    for m in REF_CMD.finditer(text):
        for key in m.group(2).split(","):
            facts["refs"][key.strip()] += 1
    for m in LABEL_CMD.finditer(text):
        facts["labels"][m.group(1).strip()] += 1
    for m in MATH.finditer(text):
        facts["math"][_norm(m.group(0))] += 1
    for m in FLOAT_NUM.finditer(text):
        kind = m.group(1).lower().rstrip(".")
        kind = {"tab": "table", "fig": "figure", "eq": "equation", "sec": "section"}.get(kind, kind)
        facts["floats"][f"{kind} {m.group(2)}"] += 1
    for m in GIT_HASH.finditer(text):
        facts["hashes"][m.group(0)] += 1
    for m in CI.finditer(text):
        facts["confidence_intervals"][_norm(m.group(0))] += 1
    # Numbers from prose only (keys, labels and math are compared separately).
    scrub = CITE_CMD.sub(" ", text)
    scrub = REF_CMD.sub(" ", scrub)
    scrub = LABEL_CMD.sub(" ", scrub)
    scrub = MATH.sub(" ", scrub)
    scrub = GIT_HASH.sub(" ", scrub)
    scrub = re.sub(r"\\(?:documentclass|usepackage|setlength|vspace|hspace|includegraphics)"
                   r"(?:\[[^\]]*\])?\{[^}]*\}", " ", scrub)
    scrub = re.sub(r"\[[^\]]*\]", lambda m: m.group(0) if not m.group(0).startswith("[@")
                   else " ", scrub)
    for m in NUMBER.finditer(scrub):
        val = m.group(0).replace("\u2212", "-").replace("\u2013", "-").replace(" ", "")
        facts["numbers"][val] += 1
    return facts


def compare(original: str, edited: str) -> dict[str, dict[str, list]]:
    a, b = extract_facts(original), extract_facts(edited)
    diff: dict[str, dict[str, list]] = {}
    for kind in a:
        missing = sorted((a[kind] - b[kind]).elements())
        added = sorted((b[kind] - a[kind]).elements())
        if missing or added:
            diff[kind] = {"missing": missing, "added": added}
    return diff


def format_report(diff: dict, original: str = "original", edited: str = "edited") -> str:
    if not diff:
        return f"PASS: 100% fact parity between {original} and {edited}."
    lines = [f"FAIL: fact parity broken between {original} and {edited}"]
    for kind, d in diff.items():
        lines.append(f"\n[{kind}]")
        for v in d["missing"]:
            lines.append(f"  - {v}")
        for v in d["added"]:
            lines.append(f"  + {v}")
    return "\n".join(lines)


def verify_files(original: str | Path, edited: str | Path) -> tuple[bool, str]:
    a = Path(original).read_text(encoding="utf-8", errors="replace")
    b = Path(edited).read_text(encoding="utf-8", errors="replace")
    diff = compare(a, b)
    return not diff, format_report(diff, str(original), str(edited))
