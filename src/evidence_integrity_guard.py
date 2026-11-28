"""Evidence integrity guard: numbers must come from the frozen results, citations from the .bib.

* Every decimal or percentage in body prose and table cells must match a value in
  ``results_frozen.json`` at the precision written (fractions and percentages are matched both
  ways, so 0.942 supports "94.2%"). Values listed under ``"_allowed_numbers"`` are exempt.
* ``freeze`` writes ``results_frozen.lock`` (SHA-256); any later change to the frozen file is a
  HIGH finding, so humanization or table restyling can never silently move a result.
* Every ``\\cite`` key must exist in the .bib; optional online verification (Crossref/arXiv via
  ``scholar_humanize.bib_verify``) flags mismatched or non-existent references.
* With ``original=``, ``scholar_humanize.fact_check`` confirms an edited manuscript kept every
  number, citation, reference and equation of the original.
"""

from __future__ import annotations

import hashlib
import json
import math
import re
from pathlib import Path

from scholar_humanize.bib_verify import FAILING, cited_keys, parse_bibtex, verify_bib
from scholar_humanize.fact_check import compare, format_report
from studio_common import GateResult, Issue, expand_inputs, line_of, strip_comments

LOCK_SUFFIX = ".lock"

_SKIP_CMDS = re.compile(
    r"\\(?:label|ref|cref|Cref|autoref|eqref|pageref|cite\w*|includegraphics|usepackage|"
    r"documentclass|input|include|url|href|definecolor|setlength|hspace|vspace|rule|"
    r"resizebox|begin|end|bibliography\w*|cmidrule|multicolumn|multirow|textcolor|"
    r"rowcolor|columncolor|arraystretch|renewcommand|newcommand|geometry|scalebox|"
    r"fontsize|linespread|setcounter|addtolength|graphicspath)\*?"
    r"(?:\[[^\]]*\])*(?:\{[^{}]*(?:\{[^{}]*\}[^{}]*)*\})*")
_LENGTH = re.compile(r"-?\d*\.?\d+\s*(?:pt|em|ex|in|cm|mm|bp|sp)\b|\d*\.?\d+\\(?:column|"
                     r"line|text)width")
NUM = re.compile(r"(?<![\w.\\])(-?\d+(?:\.\d+)?)(\s*\\?%)?(?![\w.]*\d)")


def flatten_numbers(obj, prefix: str = "") -> dict[str, float]:
    out: dict[str, float] = {}
    if isinstance(obj, dict):
        for k, v in obj.items():
            if k == "_allowed_numbers":
                continue
            out.update(flatten_numbers(v, f"{prefix}.{k}" if prefix else str(k)))
    elif isinstance(obj, list):
        for i, v in enumerate(obj):
            out.update(flatten_numbers(v, f"{prefix}[{i}]"))
    elif isinstance(obj, bool):
        pass
    elif isinstance(obj, (int, float)) and math.isfinite(obj):
        out[prefix] = float(obj)
    elif isinstance(obj, str):
        try:
            out[prefix] = float(obj.strip().rstrip("%"))
        except ValueError:
            pass
    return out


def sha256(path: str | Path) -> str:
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def freeze(results: str | Path) -> Path:
    p = Path(results)
    lock = p.with_name(p.name + LOCK_SUFFIX)
    lock.write_text(json.dumps({"file": p.name, "sha256": sha256(p)}, indent=2) + "\n",
                    encoding="utf-8")
    return lock


def _decimals(s: str) -> int:
    return len(s.split(".", 1)[1]) if "." in s else 0


def matches(value_str: str, is_pct: bool, frozen: dict[str, float]) -> str | None:
    """Return the frozen key that supports ``value_str`` at its written precision."""
    v = float(value_str)
    d = _decimals(value_str)
    tol = 0.5 * 10 ** (-d) + 1e-9
    for key, f in frozen.items():
        cands = [f, -f] + ([f * 100] if is_pct or abs(f) <= 1 else []) + \
            ([f / 100] if not is_pct and abs(f) > 1 else [])
        if any(abs(c - v) <= tol for c in cands):
            return key
    return None


def extract_claims(tex: str) -> list[tuple[str, bool, int, str]]:
    """(number, is_percent, line, context) for decimals/percentages in prose and tables."""
    clean = strip_comments(tex)
    start = clean.find("\\begin{document}")
    start = start + len("\\begin{document}") if start >= 0 else 0
    body = re.sub(r"[^\n]", " ", clean[:start]) + clean[start:]  # blank preamble, keep lines
    body = re.sub(r"\\begin\{(?:thebibliography|lstlisting|verbatim)\}.*?\\end\{(?:"
                  r"thebibliography|lstlisting|verbatim)\}", lambda m: re.sub(r"[^\n]", " ",
                                                                             m.group(0)),
                  body, flags=re.S)
    body = _SKIP_CMDS.sub(lambda m: re.sub(r"[^\n]", " ", m.group(0)), body)
    body = _LENGTH.sub(lambda m: " " * len(m.group(0)), body)
    body = re.sub(r"\\begin\{tabular[x*]?\}(\{[^}]*\})?\{[^}]*\}", lambda m: " " * len(m.group(0)),
                  body)
    out = []
    for m in NUM.finditer(body):
        num, pct = m.group(1), bool(m.group(2))
        if "." not in num and not pct:
            continue
        ls = body.rfind("\n", 0, m.start()) + 1
        le = body.find("\n", m.end())
        out.append((num, pct, line_of(body, m.start()), body[ls:le if le > 0 else None].strip()))
    return out


def check_numbers(tex: str, results: str | Path) -> list[Issue]:
    data = json.loads(Path(results).read_text(encoding="utf-8"))
    frozen = flatten_numbers(data)
    allowed = {str(a) for a in data.get("_allowed_numbers", [])} if isinstance(data, dict) else set()
    issues = []
    for num, pct, line, ctx in extract_claims(tex):
        if num in allowed or num.lstrip("-") in allowed:
            continue
        if not matches(num, pct, frozen):
            issues.append(Issue("HIGH", "unverified-number", f"{num}{'%' if pct else ''} is not "
                                f"in {Path(results).name}", line, suggestion=ctx[:120]))
    return issues


def check_lock(results: str | Path) -> list[Issue]:
    p = Path(results)
    lock = p.with_name(p.name + LOCK_SUFFIX)
    if not lock.exists():
        return [Issue("MEDIUM", "no-lock", f"{p.name} is not frozen; run `freeze` once the "
                      "experiments are final")]
    want = json.loads(lock.read_text(encoding="utf-8"))["sha256"]
    if sha256(p) != want:
        return [Issue("HIGH", "results-changed", f"{p.name} changed after it was frozen")]
    return []


def check_citations(tex: str, bib: str | Path, online: bool = False,
                    tex_path: str | Path | None = None) -> list[Issue]:
    entries = parse_bibtex(Path(bib).read_text(encoding="utf-8", errors="replace"))
    keys = [e.key for e in entries]
    cited = cited_keys(strip_comments(tex))
    issues = []
    for k in sorted(cited - set(keys)):
        m = re.search(r"\\\w*cite\w*\*?(?:\[[^\]]*\])*\{[^}]*\b" + re.escape(k), tex)
        issues.append(Issue("HIGH", "missing-bib-entry", f"\\cite{{{k}}} has no .bib entry",
                            line_of(tex, m.start()) if m else 0))
    dupes = {k for k in keys if keys.count(k) > 1}
    for k in sorted(dupes):
        issues.append(Issue("MEDIUM", "duplicate-bib-key", f"{k} defined more than once"))
    for k in sorted(set(keys) - cited):
        issues.append(Issue("LOW", "unused-bib-entry", f"{k} is never cited"))
    if online:
        for r in verify_bib(bib, tex_path, offline=False):
            if r.status in FAILING and r.status != "MISSING_KEY":
                issues.append(Issue("HIGH", "reference-check", f"{r.key}: {r.status} {r.detail}"))
    return issues


def guard(tex_path: str | Path, results: str | Path | None = None,
          bib: str | Path | None = None, original: str | Path | None = None,
          online: bool = False) -> GateResult:
    tp = Path(tex_path)
    tex = expand_inputs(tp.read_text(encoding="utf-8", errors="replace"), tp.parent)
    gate = GateResult("evidence_integrity_guard")
    if results:
        gate.issues += check_lock(results)
        num_issues = check_numbers(tex, results)
        gate.issues += num_issues
        gate.metrics["claims"] = len(extract_claims(tex))
        gate.metrics["unverified"] = len(num_issues)
    if bib:
        gate.issues += check_citations(tex, bib, online, tex_path)
        gate.metrics["cited"] = len(cited_keys(strip_comments(tex)))
    if original:
        orig = Path(original).read_text(encoding="utf-8", errors="replace")
        diff = compare(orig, tex)
        if diff:
            gate.issues.append(Issue("HIGH", "fact-drift", format_report(diff, str(original),
                                                                         str(tex_path))[:800]))
    return gate
