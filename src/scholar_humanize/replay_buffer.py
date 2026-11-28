"""Git-friendly replay buffer, deterministic AI-bloat expander and 70/30 replay mix."""

from __future__ import annotations

import hashlib
import json
import os
import random
import re
import urllib.request
from dataclasses import dataclass
from pathlib import Path

from .fact_check import compare as fact_compare

OPENERS = (
    "It is important to note that ",
    "In today's rapidly evolving research landscape, ",
    "Notably, it is worth highlighting that ",
    "From a comprehensive perspective, ",
    "Furthermore, it should be emphasized that ",
)
SWAPS = (
    (r"\buses\b", "leverages"), (r"\buse\b", "leverage"), (r"\bused\b", "utilized"),
    (r"\bshows\b", "demonstrates"), (r"\bshow\b", "showcase"), (r"\bshowed\b", "demonstrated"),
    (r"\bhelps\b", "facilitates"), (r"\bhelp\b", "facilitate"), (r"\bimportant\b", "crucial"),
    (r"\blarge\b", "substantial"), (r"\bmany\b", "a multitude of"), (r"\bexplore\b", "delve into"),
    (r"\bkey\b", "pivotal"), (r"\bimproves\b", "enhances"), (r"\bimprove\b", "enhance"),
    (r"\bfinds\b", "uncovers"), (r"\bstudy\b", "comprehensive study"),
    (r"\bclear\b", "discernible"),
    (r"\bbut\b", "however, at the same time,"), (r"\balso\b", "additionally"),
)
JOINERS = ("; furthermore, ", "; moreover, ", ", and notably, ")
TAILS = (
    " This underscores the pivotal role of rigorous, comprehensive, and robust methodologies.",
    " Ultimately, this serves as a testament to the intricate interplay of multiple factors.",
    " Such insights pave the way for a more nuanced and holistic understanding of the field.",
    " These findings shed light on the multifaceted landscape of contemporary research.",
)


def _lower_first(s: str) -> str:
    if len(s) > 1 and s[0].isupper() and s[1].islower():
        return s[0].lower() + s[1:]
    return s


class AIBloatExpander:
    """Turn concise human prose into a stereotyped 'AI-bloated' paraphrase, deterministically.

    Only words and connectives are added; digits, citation keys and math are never
    touched, so the pair always keeps 100% fact parity.
    """

    def expand(self, text: str) -> str:
        h = int(hashlib.sha1(text.encode()).hexdigest(), 16)
        out = text.strip()
        for i, (pat, rep) in enumerate(SWAPS):
            if (h >> i) & 1 or i < 6:
                out = re.sub(pat, rep, out, count=1)
        sents = re.split(r"(?<=[.?])\s+(?=[A-Z])", out)
        if len(sents) >= 2:
            j = JOINERS[h % len(JOINERS)]
            sents = [sents[0].rstrip(".") + j + _lower_first(sents[1])] + sents[2:]
        out = " ".join(sents)
        out = OPENERS[(h >> 8) % len(OPENERS)] + _lower_first(out)
        if not out.endswith((".", "?")):
            out += "."
        return out + TAILS[(h >> 12) % len(TAILS)]


def openai_expand(text: str, timeout: float = 30.0) -> str | None:
    """Optional: ask an OpenAI model for the bloated paraphrase (needs OPENAI_API_KEY)."""
    key = os.environ.get("OPENAI_API_KEY")
    if not key:
        return None
    body = json.dumps({
        "model": os.environ.get("OPENAI_MODEL", "gpt-4o-mini"),
        "temperature": 0.7,
        "messages": [
            {"role": "system", "content": "Rewrite the text in a verbose, generic AI-assistant "
             "register: add filler transitions, hedges and buzzwords. Keep every number, "
             "citation and technical term exactly. Reply with the rewrite only."},
            {"role": "user", "content": text},
        ],
    }).encode()
    req = urllib.request.Request("https://api.openai.com/v1/chat/completions", data=body,
                                 headers={"Authorization": f"Bearer {key}",
                                          "Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:  # noqa: S310
            out = json.loads(resp.read())["choices"][0]["message"]["content"].strip()
    except Exception:  # noqa: BLE001 - fall back to the deterministic expander
        return None
    return out if out and not fact_compare(text, out) else None


def make_pair(human: str, expander: AIBloatExpander | None = None) -> tuple[str, str]:
    """Return (ai_bloated_text, generator_name)."""
    out = openai_expand(human)
    if out:
        return out, "openai"
    return (expander or AIBloatExpander()).expand(human), "expander"


@dataclass
class ReplayBuffer:
    path: Path
    cap: int = 2000

    def __post_init__(self) -> None:
        self.path = Path(self.path)
        self.records: list[dict] = []
        if self.path.exists():
            for line in self.path.read_text(encoding="utf-8").splitlines():
                if line.strip():
                    self.records.append(json.loads(line))
        self._ids = {r["id"] for r in self.records}

    def __len__(self) -> int:
        return len(self.records)

    def __contains__(self, rid: str) -> bool:
        return rid in self._ids

    def add(self, record: dict) -> bool:
        if record["id"] in self._ids:
            return False
        self.records.append(record)
        self._ids.add(record["id"])
        return True

    @staticmethod
    def rank_key(r: dict) -> tuple:
        return (-(r.get("reward", 0) + 0.5 * r.get("burstiness", 0)), r["id"])

    def trim(self) -> int:
        self.records.sort(key=self.rank_key)
        dropped = max(0, len(self.records) - self.cap)
        self.records = self.records[: self.cap]
        self._ids = {r["id"] for r in self.records}
        return dropped

    def save(self) -> None:
        self.trim()
        self.path.parent.mkdir(parents=True, exist_ok=True)
        with self.path.open("w", encoding="utf-8", newline="\n") as fh:
            for r in self.records:
                fh.write(json.dumps(r, ensure_ascii=False, sort_keys=True) + "\n")


def load_anchors(path: str | Path) -> list[dict]:
    p = Path(path)
    if not p.exists():
        return []
    return [json.loads(x) for x in p.read_text(encoding="utf-8").splitlines() if x.strip()]


def replay_mix(anchors: list[dict], live: list[dict], k: int, anchor_ratio: float = 0.7,
               seed: int = 0) -> list[dict]:
    """Sample k items: ``anchor_ratio`` from scientific anchors, the rest from live pairs.

    Missing live items are back-filled with anchors so formal vocabulary always dominates.
    """
    rng = random.Random(seed)
    n_anchor = round(k * anchor_ratio)
    n_live = min(len(live), k - n_anchor)
    n_anchor = min(len(anchors), k - n_live)
    picked = [dict(a, origin="anchor") for a in rng.sample(anchors, n_anchor)]
    picked += [dict(r, origin="live", text=r["human"]) for r in rng.sample(live, n_live)]
    rng.shuffle(picked)
    return picked
