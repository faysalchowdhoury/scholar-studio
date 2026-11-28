"""Dual-mode continual trainer.

``adaptive`` (default, CPU, ~seconds): stream -> register gate -> pair synthesis ->
detector jury -> replay buffer -> EMA cadence model, exemplars, learned blocklist,
telemetry, Markdown log and chart. Everything lives in ``state/`` so a stateless CI
runner can commit it back to git.

``lora`` (optional GPU, ``[train]`` extra): incremental (Q)LoRA fine-tuning of a causal
LM on the 70/30 replay mix with an unlikelihood + rep-dropout auxiliary objective.
"""

from __future__ import annotations

import json
import random
from collections import Counter
from datetime import UTC, datetime
from pathlib import Path

from .common import coefficient_of_variation, words
from .detector_critic import (
    DetectorJury,
    mine_ai_ngrams,
    sync_benchmark_signatures,
    update_blocklist,
)
from .latex_strip import extract_sentences
from .live_stream import Post, collect, filter_posts
from .repetition import load_dynamic_blocklist, mattr
from .replay_buffer import AIBloatExpander, ReplayBuffer, load_anchors, make_pair, replay_mix

DEFAULT_MODEL = {
    "version": 1,
    "step": 0,
    "ema_alpha": 0.2,
    "mean_sentence_len": 17.5,
    "std_sentence_len": 7.5,
    "burstiness_cov": 0.45,
    "target_burstiness": 0.45,
    "mattr": 0.72,
    "short_anchor_rate": 0.15,
    "critic_pass_rate": 0.0,
    "buffer_size": 0,
    "replay_mix": {"anchor": 0.7, "live": 0.3},
    "targets": {"mean_sentence_len": [15, 20], "max_sentence_len": 35, "anchor_len": 8,
                "anchor_per_words": 150, "fk_grade": [10, 16]},
}
FALLBACK_STREAM = Path("examples/sample_social_stream.jsonl")


def _now() -> str:
    return datetime.now(UTC).isoformat(timespec="seconds")


def _read_json(path: Path, default: dict) -> dict:
    if path.exists():
        return json.loads(path.read_text(encoding="utf-8"))
    return json.loads(json.dumps(default))


def _write_json(path: Path, data: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def cadence_stats(texts: list[str]) -> dict:
    lengths: list[int] = []
    tokens: list[str] = []
    for t in texts:
        sents = extract_sentences(t, "txt")
        lengths += [s.n_words for s in sents]
        tokens += [w.lower() for w in words(t)]
    if not lengths:
        return {}
    mean = sum(lengths) / len(lengths)
    std = (sum((v - mean) ** 2 for v in lengths) / len(lengths)) ** 0.5
    return {"lengths": lengths, "mean_sentence_len": mean, "std_sentence_len": std,
            "burstiness_cov": coefficient_of_variation(lengths), "mattr": mattr(tokens),
            "short_anchor_rate": sum(v <= 8 for v in lengths) / len(lengths)}


def run_adaptive(state_dir: str | Path = "state", source: str = "auto",
                 path: str | Path | None = None, max_batches: int = 3, offline: bool = False,
                 sample_size: int = 200, log=print) -> dict:  # noqa: ANN001
    state = Path(state_dir)
    state.mkdir(parents=True, exist_ok=True)
    model = _read_json(state / "live_cadence_model.json", DEFAULT_MODEL)
    step = int(model.get("step", 0)) + 1
    buffer = ReplayBuffer(state / "replay_buffer.jsonl")
    anchors = load_anchors(state / "academic_anchors.jsonl")
    jury = DetectorJury(blocklist=load_dynamic_blocklist(state))
    expander = AIBloatExpander()

    log(f"[step {step}] source={source} batches={max_batches} buffer={len(buffer)}")
    gate_counts: Counter = Counter()
    sources_used: set[str] = set()
    fetched = candidates = accepted = duplicates = 0
    all_posts: list[Post] = []
    for b in range(max_batches):
        posts, used = collect(source, b, path, log=log)
        sources_used.update(used)
        all_posts += posts
        if source == "file":
            break  # a local file is one deterministic batch
    if not all_posts and source == "auto":
        fb = Path(path) if path else FALLBACK_STREAM
        if fb.exists():
            log(f"  all public sources failed; falling back to {fb}")
            all_posts, _ = collect("file", 0, fb)
            sources_used.add("file-fallback")
    fetched = len(all_posts)
    for post, gate in filter_posts(all_posts):
        gate_counts[f"stage{gate.stage}" if gate.stage else "passed"] += 1
        if not gate.passed:
            continue
        if post.id in buffer:
            duplicates += 1
            continue
        candidates += 1
        bloated, generator = make_pair(post.text, expander)
        verdict = jury.judge(post.text, original=bloated)
        bloated_ai = sum(jury.score(bloated).values()) / len(jury.members)
        if verdict.passed and bloated_ai > verdict.ai_score:
            accepted += 1
            lengths = [s.n_words for s in extract_sentences(post.text, "txt")]
            buffer.add({
                "id": post.id, "source": post.source, "human": post.text,
                "ai_bloated": bloated, "generator": generator,
                "burstiness": round(coefficient_of_variation(lengths), 3),
                "words": len(words(post.text)), "reward": verdict.reward,
                "ai_score_human": verdict.ai_score, "ai_score_bloated": round(bloated_ai, 4),
                "step": step,
            })
    buffer.save()
    log(f"  fetched={fetched} gate={dict(gate_counts)} candidates={candidates} "
        f"accepted={accepted} duplicates={duplicates} buffer={len(buffer)}")

    # 70/30 replay mix drives the cadence model.
    mix = replay_mix(anchors, buffer.records, sample_size, 0.7, seed=step)
    stats = cadence_stats([m["text"] for m in mix])
    alpha = float(model.get("ema_alpha", 0.2))
    first = model.get("step", 0) == 0
    for key in ("mean_sentence_len", "std_sentence_len", "burstiness_cov", "mattr",
                "short_anchor_rate"):
        if key in stats:
            old = float(model.get(key, stats[key]))
            model[key] = round(stats[key] if first else (1 - alpha) * old + alpha * stats[key], 4)
    model["target_burstiness"] = round(min(0.8, max(0.35, model["burstiness_cov"])), 3)
    if candidates:
        model["critic_pass_rate"] = round(accepted / candidates, 3)
    model.update({
        "step": step, "buffer_size": len(buffer), "anchors": len(anchors),
        "last_run": _now(), "last_sources": sorted(sources_used),
        "last_batch": {"fetched": fetched, "gate": dict(gate_counts), "candidates": candidates,
                       "accepted": accepted, "duplicates": duplicates},
        "mix_size": len(mix), "mix_live_share": round(
            sum(m["origin"] == "live" for m in mix) / max(1, len(mix)), 3),
    })
    _write_json(state / "live_cadence_model.json", model)

    # Exemplars: the top detector-passing (bloated -> human) rewrites.
    top = sorted(buffer.records, key=ReplayBuffer.rank_key)[:12]
    _write_json(state / "exemplars.json", {
        "updated": model["last_run"], "step": step,
        "pairs": [{"before": r["ai_bloated"], "after": r["human"], "reward": r["reward"],
                   "ai_score_before": r["ai_score_bloated"], "ai_score_after": r["ai_score_human"],
                   "source": r["source"]} for r in top],
        "anchors": [a["text"] for a in sorted(anchors, key=lambda a: a["id"])[:5]],
    })

    # Learned blocklist: buffer contrast + public benchmark signatures (best effort).
    mined = mine_ai_ngrams([r["ai_bloated"] for r in buffer.records],
                           [r["human"] for r in buffer.records], top_k=20, min_count=3)
    blk = update_blocklist(state / "dynamic_blocklist.json", mined, "replay-contrast", step)
    if not offline and source != "file":
        bench, reached = sync_benchmark_signatures(log=log)
        if bench:
            blk = update_blocklist(state / "dynamic_blocklist.json", bench, "benchmark", step)
        model["benchmark_sources"] = len(reached)
        _write_json(state / "live_cadence_model.json", model)

    metrics = {
        "timestamp": model["last_run"], "step": step, "buffer_size": len(buffer),
        "mean_sentence_len": model["mean_sentence_len"],
        "burstiness_cov": model["burstiness_cov"], "mattr": model["mattr"],
        "critic_pass_rate": round(accepted / candidates, 3) if candidates else None,
        "fetched": fetched, "accepted": accepted, "sources": sorted(sources_used),
        "blocklist_size": blk["count"],
    }
    with (state / "live_metrics.jsonl").open("a", encoding="utf-8", newline="\n") as fh:
        fh.write(json.dumps(metrics) + "\n")

    write_training_log(state, model, top[:3])
    from .visualizer import plot_profile

    lengths = stats.get("lengths", [])[:80]
    plot_profile(lengths, state / "burstiness_profile.png",
                 title=f"Live cadence model, step {step}",
                 subtitle=f"70/30 replay mix: first {len(lengths)} sentences | EMA mean "
                          f"{model['mean_sentence_len']:.1f} words | CoV "
                          f"{model['burstiness_cov']:.2f}")
    log(f"  model: mean={model['mean_sentence_len']} cov={model['burstiness_cov']} "
        f"mattr={model['mattr']} pass_rate={model['critic_pass_rate']}")
    return metrics


def write_training_log(state: Path, model: dict, top: list[dict]) -> None:
    rows = []
    path = state / "live_metrics.jsonl"
    if path.exists():
        rows = [json.loads(x) for x in path.read_text(encoding="utf-8").splitlines() if x.strip()]
    lines = [
        "# Training log",
        "",
        "Written by `scholar-humanize live --mode adaptive` after every run. Newest run first.",
        "",
        f"- **Step:** {model['step']}  ",
        f"- **Last run:** {model.get('last_run', '')}  ",
        f"- **Replay buffer:** {model['buffer_size']} pairs (cap 2000)  ",
        f"- **Cadence (EMA):** mean {model['mean_sentence_len']:.1f} words, "
        f"CoV {model['burstiness_cov']:.2f}, MATTR {model['mattr']:.2f}  ",
        f"- **Sources this run:** {', '.join(model.get('last_sources', [])) or 'none'}",
        "",
        "| Step | Timestamp (UTC) | Buffer | Mean len | CoV | MATTR | Critic pass | Fetched | "
        "Accepted |",
        "|---:|---|---:|---:|---:|---:|---:|---:|---:|",
    ]
    for r in reversed(rows[-30:]):
        cpr = "n/a" if r.get("critic_pass_rate") is None else f"{r['critic_pass_rate']:.0%}"
        lines.append(f"| {r['step']} | {r['timestamp']} | {r['buffer_size']} | "
                     f"{r['mean_sentence_len']:.1f} | {r['burstiness_cov']:.2f} | "
                     f"{r['mattr']:.2f} | {cpr} | {r.get('fetched', '')} | "
                     f"{r.get('accepted', '')} |")
    lines += ["", "## Top exemplars", ""]
    if not top:
        lines.append("_No detector-approved pairs yet._")
    for i, r in enumerate(top, 1):
        lines += [f"### {i}. reward {r['reward']:.2f} ({r['source']})", "",
                  f"- **Before (AI-bloated, score {r['ai_score_bloated']:.2f}):** "
                  f"{r['ai_bloated']}",
                  f"- **After (human, score {r['ai_score_human']:.2f}):** {r['human']}", ""]
    (state / "TRAINING_LOG.md").write_text("\n".join(lines).rstrip() + "\n", encoding="utf-8")


# ----------------------------------------------------------------------------- LoRA mode

def repeated_ngram_positions(ids: list[int], n: int = 3) -> list[int]:
    """Indices of tokens that complete an n-gram already seen earlier in ``ids``."""
    seen: set[tuple[int, ...]] = set()
    out = []
    for i in range(n - 1, len(ids)):
        g = tuple(ids[i - n + 1:i + 1])
        if g in seen:
            out.append(i)
        seen.add(g)
    return out


def build_training_pairs(state_dir: str | Path, k: int = 2000, seed: int = 0) -> list[dict]:
    state = Path(state_dir)
    buffer = ReplayBuffer(state / "replay_buffer.jsonl")
    anchors = load_anchors(state / "academic_anchors.jsonl")
    expander = AIBloatExpander()
    mix = replay_mix(anchors, buffer.records, min(k, len(anchors) + len(buffer)), 0.7, seed)
    return [{"bloated": m.get("ai_bloated") or expander.expand(m["text"]), "human": m["text"]}
            for m in mix]


PROMPT = "### Bloated draft:\n{bloated}\n### Concise human rewrite:\n"


def run_lora(state_dir: str | Path = "state", base_model: str = "Qwen/Qwen2.5-0.5B-Instruct",
             output_dir: str | Path = "checkpoints/lora", max_steps: int = 200, lr: float = 2e-4,
             batch_size: int = 4, ul_alpha: float = 0.5, rep_dropout: float = 0.1,
             max_len: int = 384, seed: int = 0, log=print) -> Path:  # noqa: ANN001
    try:
        import torch
        import torch.nn.functional as F
        from peft import LoraConfig, get_peft_model, prepare_model_for_kbit_training
        from transformers import AutoModelForCausalLM, AutoTokenizer
    except ImportError as e:
        raise SystemExit("--mode lora needs the training extra: "
                         "pip install 'scholar-humanize[train]'") from e

    pairs = build_training_pairs(state_dir, seed=seed)
    if not pairs:
        raise SystemExit("no training pairs: run --mode adaptive first")
    tok = AutoTokenizer.from_pretrained(base_model)
    if tok.pad_token is None:
        tok.pad_token = tok.eos_token
    quant = None
    if torch.cuda.is_available():
        try:
            import bitsandbytes  # noqa: F401
            from transformers import BitsAndBytesConfig

            quant = BitsAndBytesConfig(load_in_4bit=True, bnb_4bit_quant_type="nf4",
                                       bnb_4bit_use_double_quant=True,
                                       bnb_4bit_compute_dtype=torch.bfloat16)
        except ImportError:
            log("bitsandbytes not installed: plain LoRA instead of QLoRA")
    model = AutoModelForCausalLM.from_pretrained(
        base_model, quantization_config=quant, device_map="auto" if quant else None)
    if quant:
        model = prepare_model_for_kbit_training(model)
    else:
        model.to("cuda" if torch.cuda.is_available() else "cpu")
    model = get_peft_model(model, LoraConfig(r=16, lora_alpha=32, lora_dropout=0.05,
                                             target_modules="all-linear", task_type="CAUSAL_LM"))
    device = next(model.parameters()).device
    opt = torch.optim.AdamW([p for p in model.parameters() if p.requires_grad], lr=lr)
    rng = random.Random(seed)

    def encode(batch: list[dict]):  # noqa: ANN202
        ids_l, lab_l, att_l = [], [], []
        for ex in batch:
            p = tok(PROMPT.format(bloated=ex["bloated"]), add_special_tokens=False)["input_ids"]
            r = tok(ex["human"] + tok.eos_token, add_special_tokens=False)["input_ids"]
            ids = (p + r)[:max_len]
            labels = ([-100] * len(p) + r)[:max_len]
            att = [1] * len(ids)
            # Rep-dropout: hide tokens that complete a repeated 3-gram in the context.
            for i in repeated_ngram_positions(ids):
                if labels[i] == -100 and rng.random() < rep_dropout:
                    att[i] = 0
            ids_l.append(ids)
            lab_l.append(labels)
            att_l.append(att)
        width = max(map(len, ids_l))
        pad = tok.pad_token_id

        def padded(rows, value):  # noqa: ANN001, ANN202
            return torch.tensor([r + [value] * (width - len(r)) for r in rows], device=device)

        return padded(ids_l, pad), padded(lab_l, -100), padded(att_l, 0)

    model.train()
    for step in range(1, max_steps + 1):
        ids, labels, att = encode(rng.sample(pairs, min(batch_size, len(pairs))))
        logits = model(input_ids=ids, attention_mask=att).logits[:, :-1].float()
        tgt = labels[:, 1:]
        ce = F.cross_entropy(logits.reshape(-1, logits.size(-1)), tgt.reshape(-1),
                             ignore_index=-100)
        # Token-level unlikelihood (Welleck et al., 2020): penalise re-predicting earlier
        # target tokens at each position.
        valid = tgt != -100
        safe = tgt.clamp(min=0)
        T = safe.size(1)
        prev = safe.unsqueeze(1).expand(-1, T, -1)
        probs = torch.softmax(logits, -1).gather(-1, prev)
        tri = torch.tril(torch.ones(T, T, dtype=torch.bool, device=device), diagonal=-1)
        mask = tri & valid.unsqueeze(1) & valid.unsqueeze(2) & (prev != safe.unsqueeze(2))
        ul = -(torch.log((1 - probs).clamp(min=1e-5)) * mask).sum() / mask.sum().clamp(min=1)
        loss = ce + ul_alpha * ul
        loss.backward()
        opt.step()
        opt.zero_grad()
        if step % 10 == 0 or step == 1:
            log(f"lora step {step}/{max_steps} ce={ce.item():.3f} ul={ul.item():.3f}")
    out = Path(output_dir)
    out.mkdir(parents=True, exist_ok=True)
    model.save_pretrained(out)
    tok.save_pretrained(out)
    (out / "scholar_humanize_run.json").write_text(json.dumps({
        "base_model": base_model, "steps": max_steps, "pairs": len(pairs), "lr": lr,
        "ul_alpha": ul_alpha, "rep_dropout": rep_dropout, "quantized": bool(quant),
        "finished": _now()}, indent=2), encoding="utf-8")
    log(f"adapter saved to {out}")
    return out
