"""Log every automated or manual repair as a (rejected, chosen) DPO preference pair.

Pairs are appended to ``data/feedback_logs/training_pairs.jsonl`` with sorted keys, one per
line, deduplicated by content hash. ``continuous_trainer.py`` consumes the file.

Every pair carries ``category`` plus ``section`` (one of ``abstract`` ... ``conclusion``) and
``section_count`` (core sections of the manuscript it came from, ``null`` when unknown).
``section_source`` says whether the section was given by the caller or inferred from the text.
"""

from __future__ import annotations

import hashlib
import json
import re
import subprocess
from dataclasses import dataclass
from datetime import UTC, datetime
from pathlib import Path

from section_architecture import SECTIONS, canonical, classify_heading
from studio_common import TRAINING_PAIRS, append_jsonl, read_jsonl

CATEGORIES = ("stylometric", "caption_conciseness", "prose_callout", "table_margin",
              "diagram_aesthetics", "section_structure")

PROMPTS = {
    "stylometric": "Rewrite this scientific passage so it reads like an expert human author. "
                   "Keep every number, citation and symbol unchanged.",
    "caption_conciseness": "Rewrite this caption to journal length. Move commentary to the prose.",
    "prose_callout": "Revise this LaTeX so every figure and table is introduced and discussed "
                     "in the body text.",
    "table_margin": "Restyle this table so it fits the column width without overflow.",
    "diagram_aesthetics": "Revise this diagram specification so it has no overlaps, no clipped "
                          "labels and no crossed connectors.",
    "section_structure": "Restructure this manuscript section so it meets the journal's "
                         "structural requirements for that section.",
}
SECTION_PROMPTS = {
    "abstract": "Rewrite this abstract in 150-250 words covering the problem, the method, a "
                "quantitative result and the practical impact.",
    "introduction": "Revise this introduction so it states the motivation, the technical gap and "
                    "ends with an explicit bulleted list of contributions.",
    "related_work": "Reorganise this related-work section by theme (not author by author), add a "
                    "margin-safe booktabs comparison table and close with the gap this paper "
                    "fills.",
    "methodology": "Revise this methodology so notation is consistent, the architecture figure is "
                   "discussed and implementation details are given.",
    "experimental_setup": "Revise this experimental setup so it names the datasets, baselines, "
                          "hyperparameters and evaluation metrics.",
    "results": "Revise these results so they benchmark against baselines, include an ablation "
               "study and discuss every figure and table in the prose.",
    "discussion": "Revise this discussion so it explains the mechanism behind the results, states "
                  "the limitations and the threats to validity.",
    "conclusion": "Rewrite this conclusion as a synthesis of the takeaways (not a copy of the "
                  "abstract) with concrete future work.",
}
# where pairs of each category usually come from when the caller does not say
CATEGORY_SECTION = {"caption_conciseness": "results", "prose_callout": "results",
                    "table_margin": "results", "diagram_aesthetics": "methodology"}
_SECTION_HINTS = {
    "abstract": r"\\begin\{abstract\}|^abstract\b",
    "introduction": r"\bcontributions? (?:of this|are)\b|\bin this paper\b",
    "related_work": r"\bet al\.|\bprior work|\bexisting (?:methods|approaches)\b",
    "methodology": r"\bwe (?:define|formulate|model)\b|\\begin\{equation|\bdenotes?\b",
    "experimental_setup": r"\bbaselines?\b|\blearning rate\b|\bbatch size\b|\bdataset",
    "results": r"\boutperform|\bablation|\bTable~|\bFigure~|\bFig\.",
    "discussion": r"\blimitations?\b|\bthreats? to validity|\bbecause\b",
    "conclusion": r"\bfuture work\b|\bin conclusion\b|\bwe (?:have )?(?:presented|showed)\b",
}


@dataclass
class Pair:
    rejected: str
    chosen: str
    category: str
    source: str
    meta: dict
    section: str = ""
    section_count: int | None = None
    section_source: str = "explicit"

    @property
    def digest(self) -> str:
        h = hashlib.sha256()
        for part in (self.category, self.rejected, "\x00", self.chosen):
            h.update(part.encode("utf-8"))
        return h.hexdigest()[:16]

    def record(self) -> dict:
        prompt = (SECTION_PROMPTS.get(self.section, PROMPTS[self.category])
                  if self.category == "section_structure" else PROMPTS[self.category])
        return {"id": self.digest, "category": self.category, "source": self.source,
                "section": self.section, "section_count": self.section_count,
                "section_source": self.section_source, "prompt": prompt,
                "rejected": self.rejected,
                "chosen": self.chosen, "meta": self.meta,
                "ts": datetime.now(UTC).strftime("%Y-%m-%dT%H:%M:%SZ")}


def _known_ids(path: Path) -> set[str]:
    return {r.get("id", "") for r in read_jsonl(path)}


def infer_section(category: str, text: str, meta: dict | None = None) -> str:
    """Best guess of the manuscript section a pair belongs to."""
    meta = meta or {}
    if meta.get("section"):
        return canonical(meta["section"])
    head = re.search(r"\\section\*?\{([^}]*)\}|^#{1,2}\s+(.+)$", text, re.M)
    if head:
        b = classify_heading(head.group(1) or head.group(2))
        if b:
            return b[0]
    if category in CATEGORY_SECTION:
        return CATEGORY_SECTION[category]
    scores = {s: len(re.findall(rx, text, re.I | re.M)) for s, rx in _SECTION_HINTS.items()}
    best = max(scores, key=lambda s: scores[s])
    return best if scores[best] else "methodology"


def log_pair(rejected: str, chosen: str, category: str, source: str,
             meta: dict | None = None, path: str | Path | None = None,
             section: str | None = None, section_count: int | None = None) -> dict | None:
    """Append one pair. Returns the record, or ``None`` if it was a no-op or a duplicate."""
    if category not in CATEGORIES:
        raise ValueError(f"unknown category {category!r}; expected one of {CATEGORIES}")
    if not rejected.strip() or not chosen.strip() or rejected.strip() == chosen.strip():
        return None
    meta = dict(meta or {})
    src = "explicit" if (section or meta.get("section")) else "inferred"
    section = canonical(section) if section else infer_section(category, chosen, meta)
    if section not in SECTIONS:
        raise ValueError(f"unknown section {section!r}; expected one of {SECTIONS}")
    if section_count is None:
        section_count = meta.get("section_count")
    target = Path(path) if path else TRAINING_PAIRS
    pair = Pair(rejected, chosen, category, source, meta, section, section_count, src)
    if pair.digest in _known_ids(target):
        return None
    rec = pair.record()
    append_jsonl(target, rec)
    return rec


def ensure_tags(rec: dict) -> dict:
    """Backfill ``section``/``section_count`` on records written before section tagging."""
    if rec.get("section") not in SECTIONS:
        rec["section"] = infer_section(rec.get("category", "stylometric"), rec.get("chosen", ""),
                                       rec.get("meta"))
        rec["section_source"] = "inferred"
    rec.setdefault("section_count", (rec.get("meta") or {}).get("section_count"))
    return rec


def retag_file(path: str | Path | None = None) -> int:
    """Rewrite the pairs file with section tags on every record; returns records changed."""
    target = Path(path) if path else TRAINING_PAIRS
    rows = read_jsonl(target)
    changed = 0
    for r in rows:
        before = (r.get("section"), "section_count" in r)
        ensure_tags(r)
        changed += before != (r["section"], True)
    if changed:
        target.write_text("".join(json.dumps(r, sort_keys=True, ensure_ascii=False) + "\n"
                                  for r in rows), encoding="utf-8")
    return changed


def stats(path: str | Path | None = None) -> dict:
    rows = [ensure_tags(r) for r in read_jsonl(Path(path) if path else TRAINING_PAIRS)]
    out: dict = {"total": len(rows)}
    for c in CATEGORIES:
        out[c] = sum(1 for r in rows if r.get("category") == c)
    out["synthetic"] = sum(1 for r in rows if r.get("meta", {}).get("synthetic"))
    out["by_section"] = {s: sum(1 for r in rows if r["section"] == s) for s in SECTIONS}
    return out


# ---------------------------------------------------------------- manual edits (git diff)

_HUNK = re.compile(r"^@@ -(\d+)(?:,(\d+))? \+(\d+)(?:,(\d+))? @@")


def classify(rejected: str, chosen: str) -> str:
    both = rejected + "\n" + chosen
    if r"\caption" in both:
        return "caption_conciseness"
    if re.search(r"\\section\*?\{|\\begin\{abstract\}", both):
        return "section_structure"
    if re.search(r"\\begin\{(tabular|tabularx|table)|\\resizebox|\\toprule|&", both):
        return "table_margin"
    if re.search(r"\\(?:c|C|auto)?ref\{(?:fig|tab)", both) or re.search(r"\b(Figure|Table)~", both):
        return "prose_callout"
    if re.search(r"\"(nodes|edges|zones)\"|rx=|\\node|\\draw", both):
        return "diagram_aesthetics"
    return "stylometric"


def parse_diff(diff: str) -> list[tuple[str, str, str]]:
    """Return (file, removed_block, added_block) for each modified hunk in a unified diff."""
    out: list[tuple[str, str, str]] = []
    current = ""
    removed: list[str] = []
    added: list[str] = []

    def flush():
        if removed and added:
            out.append((current, "\n".join(removed), "\n".join(added)))
        removed.clear()
        added.clear()

    for line in diff.splitlines():
        if line.startswith("+++ "):
            flush()
            current = line[4:].removeprefix("b/")
        elif line.startswith("--- "):
            flush()
        elif _HUNK.match(line):
            flush()
        elif line.startswith("-"):
            if added:
                flush()
            removed.append(line[1:])
        elif line.startswith("+"):
            added.append(line[1:])
        else:
            flush()
    flush()
    return out


def collect_git_diff(repo: str | Path = ".", rev_range: str = "HEAD~1..HEAD",
                     patterns: tuple[str, ...] = ("*.tex", "*.md", "*.json"),
                     path: str | Path | None = None, min_chars: int = 20) -> list[dict]:
    """Turn the author's own edits in a git range into preference pairs (old = rejected)."""
    cmd = ["git", "-C", str(repo), "diff", "-U0", "--no-color", rev_range, "--", *patterns]
    diff = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8",
                          errors="replace", check=True).stdout
    logged = []
    for fname, old, new in parse_diff(diff):
        if len(old) < min_chars or len(new) < min_chars:
            continue
        rec = log_pair(old, new, classify(old, new), "manual_git_diff",
                       {"file": fname, "range": rev_range}, path)
        if rec:
            logged.append(rec)
    return logged


HOOK = """#!/bin/sh
# scholar-studio: log manual manuscript edits as DPO preference pairs
python "{cli}" collect-diff --repo . --range HEAD~1..HEAD >/dev/null 2>&1 || true
"""


def install_hook(repo: str | Path, cli_path: str | Path) -> Path:
    hook = Path(repo) / ".git" / "hooks" / "post-commit"
    hook.write_text(HOOK.format(cli=Path(cli_path).resolve().as_posix()), encoding="utf-8")
    hook.chmod(0o755)
    return hook
