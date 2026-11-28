"""Log every automated or manual repair as a (rejected, chosen) DPO preference pair.

Pairs are appended to ``data/feedback_logs/training_pairs.jsonl`` with sorted keys, one per
line, deduplicated by content hash. ``continuous_trainer.py`` consumes the file.
"""

from __future__ import annotations

import hashlib
import re
import subprocess
from dataclasses import dataclass
from datetime import UTC, datetime
from pathlib import Path

from studio_common import TRAINING_PAIRS, append_jsonl, read_jsonl

CATEGORIES = ("stylometric", "caption_conciseness", "prose_callout", "table_margin",
              "diagram_aesthetics")

PROMPTS = {
    "stylometric": "Rewrite this scientific passage so it reads like an expert human author. "
                   "Keep every number, citation and symbol unchanged.",
    "caption_conciseness": "Rewrite this caption to journal length. Move commentary to the prose.",
    "prose_callout": "Revise this LaTeX so every figure and table is introduced and discussed "
                     "in the body text.",
    "table_margin": "Restyle this table so it fits the column width without overflow.",
    "diagram_aesthetics": "Revise this diagram specification so it has no overlaps, no clipped "
                          "labels and no crossed connectors.",
}


@dataclass
class Pair:
    rejected: str
    chosen: str
    category: str
    source: str
    meta: dict

    @property
    def digest(self) -> str:
        h = hashlib.sha256()
        for part in (self.category, self.rejected, "\x00", self.chosen):
            h.update(part.encode("utf-8"))
        return h.hexdigest()[:16]

    def record(self) -> dict:
        return {"id": self.digest, "category": self.category, "source": self.source,
                "prompt": PROMPTS[self.category], "rejected": self.rejected,
                "chosen": self.chosen, "meta": self.meta,
                "ts": datetime.now(UTC).strftime("%Y-%m-%dT%H:%M:%SZ")}


def _known_ids(path: Path) -> set[str]:
    return {r.get("id", "") for r in read_jsonl(path)}


def log_pair(rejected: str, chosen: str, category: str, source: str,
             meta: dict | None = None, path: str | Path | None = None) -> dict | None:
    """Append one pair. Returns the record, or ``None`` if it was a no-op or a duplicate."""
    if category not in CATEGORIES:
        raise ValueError(f"unknown category {category!r}; expected one of {CATEGORIES}")
    if not rejected.strip() or not chosen.strip() or rejected.strip() == chosen.strip():
        return None
    target = Path(path) if path else TRAINING_PAIRS
    pair = Pair(rejected, chosen, category, source, meta or {})
    if pair.digest in _known_ids(target):
        return None
    rec = pair.record()
    append_jsonl(target, rec)
    return rec


def stats(path: str | Path | None = None) -> dict:
    rows = read_jsonl(Path(path) if path else TRAINING_PAIRS)
    out: dict = {"total": len(rows)}
    for c in CATEGORIES:
        out[c] = sum(1 for r in rows if r.get("category") == c)
    out["synthetic"] = sum(1 for r in rows if r.get("meta", {}).get("synthetic"))
    return out


# ---------------------------------------------------------------- manual edits (git diff)

_HUNK = re.compile(r"^@@ -(\d+)(?:,(\d+))? \+(\d+)(?:,(\d+))? @@")


def classify(rejected: str, chosen: str) -> str:
    both = rejected + "\n" + chosen
    if r"\caption" in both:
        return "caption_conciseness"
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
