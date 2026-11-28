"""Detector Jury: machine-generation scoring, anti-bypasser guardrail and benchmark sync.

CPU tier (default, numpy only)
    Lexical AI-signature density, sentence-length uniformity, cross-sentence
    predictability (adjacent TF-IDF cosine), bigram entropy and a token-rank proxy.

Deep tier (``pip install scholar-humanize[detect]``, GPU recommended)
    * Binoculars (ahans30/Binoculars): uses the ``binoculars`` package when it is
      importable, otherwise computes the same observer/performer cross-perplexity
      ratio directly with ``transformers``.
    * DetectorScope: an adapter hook that activates only when a ``detectorscope``
      package is importable in the environment. It is skipped silently otherwise.

The guardrail penalises rewrites that "win" against detectors by damaging the
prose (broken grammar, thesaurus swaps, readability outside FK 10-16, or any
lost citation / number).
"""

from __future__ import annotations

import csv
import io
import json
import math
import os
import re
import urllib.request
from collections import Counter
from dataclasses import asdict, dataclass, field
from datetime import UTC, datetime
from pathlib import Path

from .common import (
    STOPWORDS,
    Sentence,
    coefficient_of_variation,
    flesch_kincaid_grade,
    split_sentences,
    syllables,
    words,
)
from .fact_check import compare as fact_compare
from .redundancy import similarity_matrix
from .repetition import TIER1, TIER2

SEED_BLOCKLIST = (
    "it is important to note", "it is worth noting", "plays a crucial role", "a testament to",
    "delve into", "navigate the complexities", "in the realm of", "shed light on",
    "pave the way", "intricate interplay", "a comprehensive overview", "underscores the importance",
    "in today's fast-paced", "ever-evolving landscape", "unlock the potential",
    "a pivotal role", "serves as a", "in conclusion", "harness the power", "rich tapestry",
)

BENCHMARK_URLS = (
    "https://raw.githubusercontent.com/wasitaigenerated/ai-text-detection-benchmark/main/"
    "signatures.json",
    "https://raw.githubusercontent.com/wasitaigenerated/ai-text-detection-benchmark/main/"
    "data/ai_phrases.json",
    "https://api.github.com/repos/wasitaigenerated/ai-text-detection-benchmark/releases/latest",
    "https://huggingface.co/datasets/wasitaigenerated/ai-text-detection-benchmark/resolve/main/"
    "data/test.csv",
)


def _clip(x: float) -> float:
    return 0.0 if x < 0 else 1.0 if x > 1 else x


# ----------------------------------------------------------------------------- CPU tier

class CpuScorer:
    name = "cpu-stylometric"

    def __init__(self, blocklist: list[str] | None = None) -> None:
        phrases = set(TIER1) | set(TIER2) | set(SEED_BLOCKLIST) | set(blocklist or [])
        self._phrases = [re.compile(r"\b" + re.escape(p).replace(r"\ ", r"\s+") + r"\b", re.I)
                         for p in sorted(phrases)]

    def components(self, text: str) -> dict[str, float]:
        toks = [w.lower() for w in words(text)]
        n = max(1, len(toks))
        sents = [s for s, _ in split_sentences(text)]
        lengths = [len(words(s)) for s in sents]
        hits = sum(len(rx.findall(text)) for rx in self._phrases)
        phrase = _clip(hits * 100 / n / 3.0)
        if len(lengths) >= 3:
            uniform = _clip((0.45 - coefficient_of_variation(lengths)) / 0.45)
        elif len(lengths) == 2:
            uniform = _clip((0.3 - coefficient_of_variation(lengths)) / 0.3) * 0.5
        else:
            uniform = 0.2
        if len(sents) >= 2:
            sim = similarity_matrix([Sentence(s, i + 1) for i, s in enumerate(sents)])
            adj = [float(sim[i, i + 1]) for i in range(len(sents) - 1)]
            predict = _clip((sum(adj) / len(adj)) / 0.4)
        else:
            predict = 0.0
        bigrams = Counter(zip(toks, toks[1:]))
        total = sum(bigrams.values())
        if total > 1:
            ent = -sum(c / total * math.log2(c / total) for c in bigrams.values())
            norm = ent / math.log2(total)
            entropy = _clip((0.97 - norm) / 0.15)
        else:
            entropy = 0.0
        func_ratio = sum(t in STOPWORDS for t in toks) / n
        rank = _clip((func_ratio - 0.42) / 0.2)
        return {"ai_phrases": round(phrase, 3), "length_uniformity": round(uniform, 3),
                "cross_sentence_predictability": round(predict, 3),
                "low_ngram_entropy": round(entropy, 3), "token_rank_proxy": round(rank, 3)}

    WEIGHTS = {"ai_phrases": 0.45, "length_uniformity": 0.2,
               "cross_sentence_predictability": 0.1, "low_ngram_entropy": 0.1,
               "token_rank_proxy": 0.15}

    def score(self, text: str) -> float:
        comp = self.components(text)
        return round(sum(self.WEIGHTS[k] * v for k, v in comp.items()), 4)


# ----------------------------------------------------------------------------- deep tier

class BinocularsScorer:
    """Binoculars cross-perplexity score (Hans et al., 2024). Lower raw score = more AI-like."""

    name = "binoculars"
    THRESHOLD = 0.9015  # low-FPR threshold reported by the Binoculars authors

    def __init__(self, observer: str = "tiiuae/falcon-7b",
                 performer: str = "tiiuae/falcon-7b-instruct", device: str | None = None) -> None:
        try:
            from binoculars import Binoculars  # type: ignore

            self._impl = Binoculars(observer_name_or_path=observer,
                                    performer_name_or_path=performer)
            return
        except ImportError:
            self._impl = None
        import torch
        from transformers import AutoModelForCausalLM, AutoTokenizer

        self._torch = torch
        self.device = device or ("cuda" if torch.cuda.is_available() else "cpu")
        self.tok = AutoTokenizer.from_pretrained(observer)
        if self.tok.pad_token is None:
            self.tok.pad_token = self.tok.eos_token
        self.obs = AutoModelForCausalLM.from_pretrained(observer).to(self.device).eval()
        self.perf = AutoModelForCausalLM.from_pretrained(performer).to(self.device).eval()

    def raw(self, text: str) -> tuple[float, list[tuple[str, float]]]:
        if self._impl is not None:
            return float(self._impl.compute_score(text)), []
        torch = self._torch
        enc = self.tok(text, return_tensors="pt", truncation=True, max_length=512).to(self.device)
        with torch.no_grad():
            lo = self.obs(**enc).logits[:, :-1].float()
            lp = self.perf(**enc).logits[:, :-1].float()
        target = enc["input_ids"][:, 1:]
        nll = torch.nn.functional.cross_entropy(lp.transpose(1, 2), target, reduction="none")[0]
        x_ent = -(torch.softmax(lo, -1) * torch.log_softmax(lp, -1)).sum(-1)[0]
        score = float(nll.mean() / x_ent.mean())
        toks = self.tok.convert_ids_to_tokens(target[0])
        # Token-level highlights: tokens the performer finds far more predictable than expected.
        gap = (x_ent - nll).tolist()
        top = sorted(zip(toks, gap), key=lambda t: -t[1])[:10]
        return score, [(t, round(g, 3)) for t, g in top]

    def score(self, text: str) -> float:
        b, _ = self.raw(text)
        return round(1 / (1 + math.exp((b - self.THRESHOLD) * 20)), 4)


class DetectorScopeScorer:
    """Adapter hook for a locally installed ``detectorscope`` package (GPU/Colab)."""

    name = "detectorscope"

    def __init__(self) -> None:
        import detectorscope  # type: ignore  # noqa: F401 - raises ImportError when absent

        self._mod = detectorscope

    def score(self, text: str) -> float:
        for attr in ("score", "detect", "predict"):
            fn = getattr(self._mod, attr, None)
            if callable(fn):
                out = fn(text)
                if isinstance(out, dict):
                    for k in ("ai_probability", "ai_score", "score", "probability"):
                        if k in out:
                            return float(out[k])
                return float(out)
        raise RuntimeError("detectorscope exposes no score/detect/predict function")


# ----------------------------------------------------------------------------- guardrail

@dataclass
class Guardrail:
    penalty: float
    reasons: list[str] = field(default_factory=list)


def guardrail(rewrite: str, original: str | None = None,
              fk_range: tuple[float, float] = (10.0, 16.0)) -> Guardrail:
    reasons: list[str] = []
    penalty = 0.0
    toks = words(rewrite)
    sents = [s for s, _ in split_sentences(rewrite)]
    if len(toks) >= 12:
        fk = flesch_kincaid_grade(rewrite, len(sents))
        if not fk_range[0] <= fk <= fk_range[1]:
            penalty += 0.4
            reasons.append(f"FK grade {fk:.1f} outside [{fk_range[0]:g}, {fk_range[1]:g}]")
    if re.search(r"\b(\w+)\s+\1\b", rewrite, re.I):
        penalty += 0.2
        reasons.append("doubled word")
    if any(s and s[0].isalpha() and s[0].islower() for s in sents):
        penalty += 0.2
        reasons.append("sentence starts lowercase")
    if rewrite.strip() and rewrite.strip()[-1] not in ".?!\"')":
        penalty += 0.2
        reasons.append("missing final punctuation")
    if rewrite.count("(") != rewrite.count(")"):
        penalty += 0.1
        reasons.append("unbalanced parentheses")
    alpha = [t for t in toks if t[0].isalpha()]
    if alpha:
        long_ratio = sum(syllables(t) >= 4 for t in alpha) / len(alpha)
        if long_ratio > 0.15:
            penalty += 0.2
            reasons.append(f"thesaurus-heavy vocabulary ({long_ratio:.0%} words of 4+ syllables)")
    if original:
        o_alpha = [t for t in words(original) if t[0].isalpha()]
        if o_alpha and alpha:
            o_len = sum(map(len, o_alpha)) / len(o_alpha)
            r_len = sum(map(len, alpha)) / len(alpha)
            if r_len - o_len > 0.8:
                penalty += 0.2
                reasons.append(f"mean word length jumped {o_len:.1f} -> {r_len:.1f} "
                               "(awkward synonyms)")
        diff = fact_compare(original, rewrite)
        if diff:
            penalty = 1.0
            reasons.append("fact parity broken: " + ", ".join(sorted(diff)))
    return Guardrail(round(min(1.0, penalty), 3), reasons)


# ----------------------------------------------------------------------------- jury

@dataclass
class Verdict:
    passed: bool
    ai_score: float
    penalty: float
    reward: float
    scores: dict[str, float]
    reasons: list[str]

    def to_dict(self) -> dict:
        return asdict(self)


class DetectorJury:
    def __init__(self, blocklist: list[str] | None = None, deep: bool = False,
                 ai_threshold: float = 0.35, max_penalty: float = 0.3) -> None:
        self.members: list = [CpuScorer(blocklist)]
        self.skipped: dict[str, str] = {}
        if deep:
            for cls in (BinocularsScorer, DetectorScopeScorer):
                try:
                    self.members.append(cls())
                except Exception as e:  # noqa: BLE001 - optional heavy members
                    self.skipped[cls.name] = f"{type(e).__name__}: {e}"
        self.ai_threshold = ai_threshold
        self.max_penalty = max_penalty

    def score(self, text: str) -> dict[str, float]:
        return {m.name: m.score(text) for m in self.members}

    def judge(self, rewrite: str, original: str | None = None) -> Verdict:
        scores = self.score(rewrite)
        ai = sum(scores.values()) / len(scores)
        guard = guardrail(rewrite, original)
        reward = (1 - ai) * (1 - guard.penalty)
        passed = ai < self.ai_threshold and guard.penalty < self.max_penalty
        return Verdict(passed, round(ai, 4), guard.penalty, round(reward, 4), scores,
                       guard.reasons)


# ----------------------------------------------------------------------------- blocklist

def mine_ai_ngrams(ai_texts: list[str], human_texts: list[str], top_k: int = 40,
                   min_count: int = 3, min_ratio: float = 4.0) -> list[tuple[str, float]]:
    """Return n-grams (2-4) strongly over-represented in AI text.

    Uses smoothed document-frequency odds, so the (longer) AI side is not penalised for
    simply containing more tokens.
    """
    def doc_freq(texts: list[str]) -> Counter:
        c: Counter = Counter()
        for t in texts:
            toks = [w.lower() for w in words(t)]
            seen = set()
            for n in (2, 3, 4):
                for i in range(len(toks) - n + 1):
                    g = toks[i:i + n]
                    if all(w in STOPWORDS for w in g) or any(w[0].isdigit() for w in g):
                        continue
                    seen.add(" ".join(g))
            c.update(seen)
        return c

    a, h = doc_freq(ai_texts), doc_freq(human_texts)
    na, nh = len(ai_texts) + 1, len(human_texts) + 1
    out = []
    for g, c in a.items():
        if c < min_count:
            continue
        ratio = ((c + 1) / na) / ((h.get(g, 0) + 1) / nh)
        if ratio >= min_ratio:
            out.append((g, round(math.log(ratio), 3)))
    out.sort(key=lambda x: (-x[1], x[0]))
    # Drop n-grams fully contained in a higher-scoring kept phrase.
    kept: list[tuple[str, float]] = []
    for g, s in out:
        if not any(g in k for k, _ in kept):
            kept.append((g, s))
        if len(kept) >= top_k:
            break
    return kept


def _parse_benchmark(payload: bytes, url: str) -> tuple[list[str], list[str], list[str]]:
    """Return (phrases, ai_texts, human_texts) from a JSON/CSV benchmark payload."""
    text = payload.decode("utf-8", errors="replace")
    phrases: list[str] = []
    ai: list[str] = []
    human: list[str] = []
    try:
        data = json.loads(text)
    except ValueError:
        data = None
    if isinstance(data, dict) and "assets" in data:  # GitHub release metadata
        for asset in data.get("assets", []):
            u = asset.get("browser_download_url", "")
            if u.endswith((".json", ".csv", ".jsonl")) and asset.get("size", 0) < 20_000_000:
                p, a, h = _parse_benchmark(_fetch(u), u)
                phrases += p
                ai += a
                human += h
        return phrases, ai, human
    if isinstance(data, dict):
        data = data.get("phrases") or data.get("signatures") or data.get("data") or []
    if isinstance(data, list):
        for item in data:
            if isinstance(item, str):
                phrases.append(item)
            elif isinstance(item, dict):
                if "phrase" in item or "ngram" in item:
                    phrases.append(str(item.get("phrase") or item.get("ngram")))
                elif "text" in item:
                    (ai if _is_ai_label(item.get("label")) else human).append(item["text"])
        return phrases, ai, human
    if url.endswith(".jsonl"):
        for line in text.splitlines():
            try:
                item = json.loads(line)
                (ai if _is_ai_label(item.get("label")) else human).append(item.get("text", ""))
            except ValueError:
                continue
        return phrases, ai, human
    reader = csv.DictReader(io.StringIO(text))
    for row in reader:
        t = row.get("text") or row.get("content") or ""
        (ai if _is_ai_label(row.get("label") or row.get("generated")) else human).append(t)
    return phrases, ai, human


def _is_ai_label(label: object) -> bool:
    return str(label).strip().lower() in {"1", "ai", "machine", "generated", "true", "llm", "gpt"}


def _fetch(url: str, timeout: float = 8.0) -> bytes:
    req = urllib.request.Request(url, headers={"User-Agent": "scholar-humanize/0.1"})
    with urllib.request.urlopen(req, timeout=timeout) as resp:  # noqa: S310
        return resp.read(10_000_000)


def sync_benchmark_signatures(urls: tuple[str, ...] | None = None, timeout: float = 8.0,
                              log=None) -> tuple[list[tuple[str, float]], list[str]]:  # noqa: ANN001
    """Best-effort pull of AI-signature n-grams from public detection benchmarks."""
    log = log or (lambda _m: None)
    env = os.environ.get("SH_BENCHMARK_URLS")
    urls = tuple(env.split(",")) if env else (urls or BENCHMARK_URLS)
    phrases: list[tuple[str, float]] = []
    reached: list[str] = []
    ai: list[str] = []
    human: list[str] = []
    for url in urls:
        try:
            p, a, h = _parse_benchmark(_fetch(url, timeout), url)
        except Exception as e:  # noqa: BLE001 - benchmark mirrors come and go
            log(f"  benchmark {url.split('/')[2]}: unreachable ({type(e).__name__})")
            continue
        reached.append(url)
        phrases += [(x.lower().strip(), 1.0) for x in p if 1 < len(x.split()) <= 6]
        ai += a[:5000]
        human += h[:5000]
    if ai and human:
        phrases += mine_ai_ngrams(ai, human, top_k=60, min_count=5)
    return phrases, reached


def update_blocklist(path: str | Path, mined: list[tuple[str, float]], source: str, step: int,
                     cap: int = 200) -> dict:
    path = Path(path)
    data = json.loads(path.read_text(encoding="utf-8")) if path.exists() else {}
    entries = {e["phrase"]: e for e in data.get("phrases", [])}
    if not entries:
        for p in SEED_BLOCKLIST:
            entries[p] = {"phrase": p, "score": 5.0, "source": "seed", "first_seen_step": 0,
                          "hits": 1}
    for phrase, score in mined:
        phrase = " ".join(phrase.split())
        if not phrase or phrase in TIER1 or phrase in TIER2:
            continue
        if phrase in entries:
            e = entries[phrase]
            e["hits"] = e.get("hits", 1) + 1
            e["score"] = round(max(e["score"], score), 3)
        else:
            entries[phrase] = {"phrase": phrase, "score": round(score, 3), "source": source,
                               "first_seen_step": step, "hits": 1}
    ranked = sorted(entries.values(), key=lambda e: (-e["score"], -e.get("hits", 1), e["phrase"]))
    out = {"updated": datetime.now(UTC).isoformat(timespec="seconds"),
           "step": step, "count": min(cap, len(ranked)), "phrases": ranked[:cap]}
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(out, indent=2) + "\n", encoding="utf-8")
    return out
