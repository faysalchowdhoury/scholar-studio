"""Shared paths, JSON helpers, typography and finding types for scholar-studio modules."""

from __future__ import annotations

import json
import os
import re
from dataclasses import asdict, dataclass, field
from pathlib import Path

ROOT = Path(os.environ.get("SCHOLAR_STUDIO_ROOT", Path(__file__).resolve().parents[1]))
OUTPUTS = ROOT / "outputs"
FIGURES = OUTPUTS / "figures"
TABLES = OUTPUTS / "tables"
DATA = ROOT / "data"
FEEDBACK = DATA / "feedback_logs"
TRAINING_PAIRS = FEEDBACK / "training_pairs.jsonl"
PRESETS = ROOT / "presets"
JOURNAL_PRESETS = PRESETS / "journals"
STATE = ROOT / "state"
MODELS = ROOT / "models"

GITHUB_USER = "faysalchowdhoury"

# Physical page geometry used by every width gate (inches).
WIDTHS_IN = {"single": 3.5, "double": 7.16, "margin": 6.5}

SERIF_STACK = ["Times New Roman", "Times", "Nimbus Roman", "TeX Gyre Termes", "DejaVu Serif"]


@dataclass
class Issue:
    """One gate finding. ``severity`` is HIGH (blocks), MEDIUM or LOW."""

    severity: str
    rule: str
    message: str
    line: int = 0
    target: str = ""
    suggestion: str = ""

    def format(self) -> str:
        loc = f"L{self.line} " if self.line else ""
        tgt = f"[{self.target}] " if self.target else ""
        out = f"[{self.severity}] {loc}{tgt}{self.rule}: {self.message}"
        if self.suggestion:
            out += f"\n    -> {self.suggestion}"
        return out

    def to_dict(self) -> dict:
        return asdict(self)


@dataclass
class GateResult:
    name: str
    issues: list[Issue] = field(default_factory=list)
    metrics: dict = field(default_factory=dict)

    @property
    def blocking(self) -> list[Issue]:
        return [i for i in self.issues if i.severity == "HIGH"]

    @property
    def passed(self) -> bool:
        return not self.blocking

    def summary(self) -> str:
        head = f"{self.name}: {'PASS' if self.passed else 'BLOCKED'}"
        if self.metrics:
            head += "  " + "  ".join(f"{k}={_fmt(v)}" for k, v in self.metrics.items()
                                     if not isinstance(v, (dict, list)))
        order = {"HIGH": 0, "MEDIUM": 1, "LOW": 2}
        body = [i.format() for i in sorted(self.issues, key=lambda i: (order.get(i.severity, 3),
                                                                        i.line))]
        return "\n".join([head, *body])

    def to_dict(self) -> dict:
        return {"name": self.name, "passed": self.passed, "metrics": self.metrics,
                "issues": [i.to_dict() for i in self.issues]}


def _fmt(v) -> str:
    return f"{v:.2f}" if isinstance(v, float) else str(v)


def ensure_dirs(*paths: Path) -> None:
    for p in paths:
        p.mkdir(parents=True, exist_ok=True)


def read_json(path: str | Path, default=None):
    p = Path(path)
    if not p.exists():
        return default
    return json.loads(p.read_text(encoding="utf-8"))


def write_json(path: str | Path, data) -> Path:
    p = Path(path)
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(data, indent=2, sort_keys=True, ensure_ascii=False) + "\n",
                 encoding="utf-8")
    return p


def append_jsonl(path: str | Path, record: dict) -> None:
    p = Path(path)
    p.parent.mkdir(parents=True, exist_ok=True)
    with p.open("a", encoding="utf-8") as fh:
        fh.write(json.dumps(record, sort_keys=True, ensure_ascii=False) + "\n")


def read_jsonl(path: str | Path) -> list[dict]:
    p = Path(path)
    if not p.exists():
        return []
    out = []
    for line in p.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if line:
            try:
                out.append(json.loads(line))
            except json.JSONDecodeError:
                continue
    return out


def line_of(text: str, offset: int) -> int:
    return text.count("\n", 0, offset) + 1


def read_braced(text: str, start: int) -> tuple[str, int]:
    """Return the content of the ``{...}`` group opening at ``text[start]`` and the end index."""
    if start >= len(text) or text[start] != "{":
        return "", start
    depth = 0
    i = start
    while i < len(text):
        ch = text[i]
        if ch == "\\":
            i += 2
            continue
        if ch == "{":
            depth += 1
        elif ch == "}":
            depth -= 1
            if depth == 0:
                return text[start + 1:i], i + 1
        i += 1
    return text[start + 1:], len(text)


_COMMENT = re.compile(r"(?<!\\)%.*")


def strip_comments(tex: str) -> str:
    """Blank LaTeX comments while keeping offsets and line numbers stable."""
    return _COMMENT.sub(lambda m: " " * len(m.group(0)), tex)


def latex_to_words(tex: str) -> list[str]:
    """Rough plain-text word list of a LaTeX fragment (captions, highlights, titles)."""
    t = re.sub(r"\\(?:label|ref|cref|Cref|autoref|eqref|cite\w*)\*?(?:\[[^\]]*\])*\{[^}]*\}", " ", tex)
    t = re.sub(r"\$[^$]*\$", " X ", t)
    t = re.sub(r"\\[a-zA-Z]+\*?(?:\[[^\]]*\])?", " ", t)
    t = re.sub(r"[{}~\\]", " ", t)
    return re.findall(r"[A-Za-z0-9]+(?:[.'\-][A-Za-z0-9]+)*", t)


_INPUT = re.compile(r"\\(?:input|include)\{([^}]+)\}")


def expand_inputs(tex: str, base: Path, depth: int = 0) -> str:
    """Inline ``\\input``/``\\include`` files (relative to ``base``) so gates see the whole text."""
    if depth > 8:
        return tex

    def repl(m: re.Match) -> str:
        name = m.group(1).strip()
        p = base / (name if name.endswith(".tex") else name + ".tex")
        if not p.exists():
            return m.group(0)
        return expand_inputs(p.read_text(encoding="utf-8", errors="replace"), p.parent, depth + 1)

    return _INPUT.sub(repl, strip_comments(tex) if depth else tex)


def serif_font() -> str:
    """Return the first available font of the Times stack known to Matplotlib."""
    from matplotlib import font_manager

    names = {f.name for f in font_manager.fontManager.ttflist}
    for name in SERIF_STACK:
        if name in names:
            return name
    return "serif"
