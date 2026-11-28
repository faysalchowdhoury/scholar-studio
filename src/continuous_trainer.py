"""Incremental LoRA-DPO fine-tuning with regression rollback, plus RAG exemplar updates.

Data: ``data/feedback_logs/training_pairs.jsonl`` (written by every gate and the daemon).

1. **Quality filter** - each pair is re-scored with the rule-based reward of its category
   (stylometric score, caption compliance, table bounds, float discussion, diagram geometry);
   pairs whose *chosen* side does not beat the *rejected* side are dropped as noise.
2. **Deterministic split** - ~12.5% of pair ids (hash-based) form a frozen held-out set.
3. **Incremental step** - only pairs not yet trained on, mixed with a 30% replay sample of old
   pairs against forgetting, train a LoRA adapter on ``Qwen/Qwen2.5-7B-Instruct`` with TRL's
   ``DPOTrainer`` (4-bit when bitsandbytes is available). Requires a CUDA GPU and the
   ``[train]`` extra; otherwise the step stops after writing the prepared dataset.
4. **Regression gate** - held-out preference accuracy (log p(chosen) > log p(rejected)) and the
   mean stylometric score of generated rewrites must not fall below the current adapter's;
   otherwise the candidate is moved to ``models/rejected/`` and the current adapter stays live.
"""

from __future__ import annotations

import hashlib
import json
import random
import re
import shutil
from collections.abc import Callable
from datetime import UTC, datetime
from pathlib import Path

import rag_store
from studio_common import FEEDBACK, MODELS, TRAINING_PAIRS, read_json, read_jsonl, write_json

BASE_MODEL = "Qwen/Qwen2.5-7B-Instruct"
STATE_FILE = MODELS / "trainer_state.json"
DATASET = FEEDBACK / "dpo_dataset.jsonl"
HELDOUT = FEEDBACK / "dpo_heldout.jsonl"
REPLAY_RATIO = 0.3
ACC_TOLERANCE = 0.02
STYLE_TOLERANCE = 2.0


# ------------------------------------------------------------------------ rule rewards

def _caption_reward(text: str) -> float:
    m = re.search(r"\\caption(?:\[[^\]]*\])?\{", text)
    cap = text
    if m:
        from studio_common import read_braced

        cap, _ = read_braced(text, m.end() - 1)
    n = len(cap.split())
    kind = "table" if "table" in text[:40] else "figure"
    lo, hi = (8, 20) if kind == "table" else (15, 35)
    return 1.0 if lo <= n <= hi else -abs(n - (hi if n > hi else lo)) / 10


def _table_reward(text: str) -> float:
    r = 0.0
    r += 1.0 if re.search(r"tabularx|\\resizebox\{\\(?:column|line|text)width\}", text) else 0
    r += 0.5 if "\\toprule" in text else 0
    r -= 0.5 * len(re.findall(r"\{\|?[lcr]\|", text))
    r -= 0.2 * text.count("\\hline")
    r += 0.3 if "[htbp]" in text else 0
    return r


def _callout_reward(text: str) -> float:
    from manuscript_linter import lint_tex_text

    doc = text if "\\begin{document}" in text else (
        "\\documentclass{article}\\usepackage{placeins}\\begin{document}\n" + text +
        "\n\\end{document}")
    gate = lint_tex_text(doc).gate
    return -sum(1 for i in gate.issues if i.rule in ("orphan-float", "bare-callout",
                                                     "undiscussed-float"))


def _diagram_reward(text: str) -> float:
    try:
        spec = json.loads(text)
    except json.JSONDecodeError:
        return 0.0
    st = spec.get("style", {})
    return st.get("gap", 22) / 22 + st.get("node_gap", 9) / 9 + (spec.get("routing") ==
                                                                  "orthogonal")


def rule_reward(category: str, text: str) -> float:
    if category == "stylometric":
        from stylometric_humanizer import score_text

        return score_text(text, "tex" if "\\" in text else "txt")[0]
    return {"caption_conciseness": _caption_reward, "table_margin": _table_reward,
            "prose_callout": _callout_reward, "diagram_aesthetics": _diagram_reward
            }.get(category, lambda _t: 0.0)(text)


def audit(pairs: list[dict]) -> tuple[list[dict], dict]:
    """Keep pairs whose chosen side scores at least as well as the rejected side."""
    kept, report = [], {"total": len(pairs), "dropped": 0, "by_category": {}}
    for p in pairs:
        cat = p.get("category", "stylometric")
        ok = rule_reward(cat, p["chosen"]) >= rule_reward(cat, p["rejected"])
        if p.get("source") == "manual_git_diff":
            ok = True  # the author's own edits are ground truth
        c = report["by_category"].setdefault(cat, {"kept": 0, "dropped": 0})
        c["kept" if ok else "dropped"] += 1
        if ok:
            kept.append(p)
        else:
            report["dropped"] += 1
    return kept, report


def is_heldout(pair_id: str) -> bool:
    return int(hashlib.sha256(pair_id.encode()).hexdigest(), 16) % 8 == 0


def to_dpo_record(p: dict) -> dict:
    return {"id": p["id"], "category": p["category"],
            "prompt": f"{p['prompt']}\n\n{p['rejected']}", "chosen": p["chosen"],
            "rejected": p["rejected"]}


# ------------------------------------------------------------------------------ state

def load_state() -> dict:
    return read_json(STATE_FILE, {"current_adapter": None, "trained_ids": [], "history": [],
                                  "metrics": {}})


def save_state(st: dict) -> None:
    write_json(STATE_FILE, st)


def prepare(pairs_path: Path | None = None) -> dict:
    pairs = read_jsonl(pairs_path or TRAINING_PAIRS)
    kept, report = audit(pairs)
    st = load_state()
    done = set(st["trained_ids"])
    train = [to_dpo_record(p) for p in kept if not is_heldout(p["id"])]
    held = [to_dpo_record(p) for p in kept if is_heldout(p["id"])]
    new = [r for r in train if r["id"] not in done]
    old = [r for r in train if r["id"] in done]
    rng = random.Random(len(train))
    replay = rng.sample(old, min(len(old), int(len(new) * REPLAY_RATIO / (1 - REPLAY_RATIO))))
    batch = new + replay
    rng.shuffle(batch)
    DATASET.parent.mkdir(parents=True, exist_ok=True)
    DATASET.write_text("".join(json.dumps(r, ensure_ascii=False, sort_keys=True) + "\n"
                               for r in batch), encoding="utf-8")
    HELDOUT.write_text("".join(json.dumps(r, ensure_ascii=False, sort_keys=True) + "\n"
                               for r in held), encoding="utf-8")
    return {"audit": report, "new": len(new), "replay": len(replay), "heldout": len(held),
            "dataset": str(DATASET), "new_ids": [r["id"] for r in new]}


# ------------------------------------------------------------------------- evaluation

def preference_accuracy(heldout: list[dict], logp: Callable[[str, str], float]) -> float:
    if not heldout:
        return 0.0
    wins = sum(logp(r["prompt"], r["chosen"]) > logp(r["prompt"], r["rejected"])
               for r in heldout)
    return wins / len(heldout)


def style_score(heldout: list[dict], generate: Callable[[str], str], k: int = 8) -> float:
    from stylometric_humanizer import score_text

    rows = [r for r in heldout if r["category"] == "stylometric"][:k]
    if not rows:
        return 0.0
    return sum(score_text(generate(r["prompt"]), "txt")[0] for r in rows) / len(rows)


def regression_gate(cand: dict, current: dict) -> tuple[bool, str]:
    if not current:
        return True, "first adapter"
    if cand["pref_acc"] < current.get("pref_acc", 0) - ACC_TOLERANCE:
        return False, f"preference accuracy {cand['pref_acc']:.3f} < {current['pref_acc']:.3f}"
    if cand.get("style", 0) < current.get("style", 0) - STYLE_TOLERANCE:
        return False, f"style score {cand['style']:.1f} < {current['style']:.1f}"
    return True, "no regression"


# ---------------------------------------------------------------------------- training

def deps_available() -> tuple[bool, str]:
    try:
        import peft  # noqa: F401
        import torch
        import transformers  # noqa: F401
        import trl  # noqa: F401
    except ImportError as exc:
        return False, f"missing training dependency: {exc.name} (pip install -e .[train])"
    if not torch.cuda.is_available():
        return False, "no CUDA GPU detected; dataset prepared but LoRA-DPO step skipped"
    return True, "ok"


def _load(base: str, adapter: str | None, trainable: bool):
    import torch
    from peft import LoraConfig, PeftModel, get_peft_model
    from transformers import AutoModelForCausalLM, AutoTokenizer

    tok = AutoTokenizer.from_pretrained(base)
    tok.pad_token = tok.pad_token or tok.eos_token
    kw = {"torch_dtype": torch.bfloat16, "device_map": "auto"}
    try:
        from transformers import BitsAndBytesConfig

        kw["quantization_config"] = BitsAndBytesConfig(load_in_4bit=True,
                                                       bnb_4bit_compute_dtype=torch.bfloat16,
                                                       bnb_4bit_quant_type="nf4")
    except Exception:  # noqa: BLE001
        pass
    model = AutoModelForCausalLM.from_pretrained(base, **kw)
    if adapter:
        model = PeftModel.from_pretrained(model, adapter, is_trainable=trainable)
    elif trainable:
        model = get_peft_model(model, LoraConfig(r=16, lora_alpha=32, lora_dropout=0.05,
                                                 task_type="CAUSAL_LM",
                                                 target_modules=["q_proj", "k_proj", "v_proj",
                                                                 "o_proj"]))
    return model, tok


def _logp_fn(model, tok):
    import torch

    @torch.no_grad()
    def logp(prompt: str, completion: str) -> float:
        p_ids = tok(prompt, return_tensors="pt").input_ids
        ids = tok(prompt + completion, return_tensors="pt", truncation=True,
                  max_length=2048).input_ids.to(model.device)
        logits = model(ids).logits[:, :-1]
        lp = torch.log_softmax(logits.float(), -1).gather(-1, ids[:, 1:].unsqueeze(-1))
        return float(lp[0, p_ids.shape[1] - 1:].sum())
    return logp


def _gen_fn(model, tok):
    import torch

    @torch.no_grad()
    def gen(prompt: str) -> str:
        ids = tok(prompt, return_tensors="pt").input_ids.to(model.device)
        out = model.generate(ids, max_new_tokens=400, do_sample=False)
        return tok.decode(out[0, ids.shape[1]:], skip_special_tokens=True)
    return gen


def train(base_model: str = BASE_MODEL, min_new: int = 64, epochs: int = 1,
          dry_run: bool = False, pairs_path: Path | None = None) -> dict:
    prep = prepare(pairs_path)
    st = load_state()
    result = {"time": datetime.now(UTC).strftime("%Y-%m-%dT%H:%M:%SZ"), **{k: v for k, v in
                                                                            prep.items()
                                                                            if k != "new_ids"}}
    if prep["new"] < min_new:
        result["status"] = f"waiting: {prep['new']} new pairs < {min_new}"
        return _finish(st, result)
    ok, why = deps_available()
    if dry_run or not ok:
        result["status"] = "prepared (dry run)" if dry_run else f"prepared; {why}"
        return _finish(st, result)

    from datasets import load_dataset
    from trl import DPOConfig, DPOTrainer

    step = len(st["history"]) + 1
    out_dir = MODELS / "adapters" / f"step_{step:04d}"
    model, tok = _load(base_model, st["current_adapter"], trainable=True)
    ds = load_dataset("json", data_files=str(DATASET), split="train")
    cfg = DPOConfig(output_dir=str(out_dir), beta=0.1, learning_rate=5e-6,
                    num_train_epochs=epochs, per_device_train_batch_size=1,
                    gradient_accumulation_steps=8, max_length=2048, bf16=True,
                    logging_steps=10, save_strategy="no", report_to=[])
    try:
        trainer = DPOTrainer(model=model, args=cfg, train_dataset=ds, processing_class=tok)
    except TypeError:  # older TRL
        trainer = DPOTrainer(model=model, args=cfg, train_dataset=ds, tokenizer=tok)
    trainer.train()
    trainer.save_model(str(out_dir))
    held = read_jsonl(HELDOUT)
    cand = {"pref_acc": preference_accuracy(held, _logp_fn(trainer.model, tok)),
            "style": style_score(held, _gen_fn(trainer.model, tok))}
    passed, reason = regression_gate(cand, st["metrics"])
    result.update({"candidate": cand, "gate": reason, "adapter": str(out_dir)})
    if passed:
        st["current_adapter"] = str(out_dir)
        st["metrics"] = cand
        st["trained_ids"] = sorted(set(st["trained_ids"]) | set(prep["new_ids"]))
        result["status"] = "promoted"
        update_rag()
    else:
        rej = MODELS / "rejected" / out_dir.name
        rej.parent.mkdir(parents=True, exist_ok=True)
        shutil.move(str(out_dir), str(rej))
        result["status"] = "rolled back"
    return _finish(st, result)


def _finish(st: dict, result: dict) -> dict:
    st["history"].append({k: v for k, v in result.items() if k not in ("audit",)})
    st["history"] = st["history"][-200:]
    save_state(st)
    return result


def update_rag(pairs_path: Path | None = None, limit: int = 2000) -> int:
    """Index chosen sides as retrievable exemplars, one collection per category."""
    pairs = read_jsonl(pairs_path or TRAINING_PAIRS)[-limit:]
    n = 0
    by_cat: dict[str, list[dict]] = {}
    for p in pairs:
        by_cat.setdefault(p["category"], []).append(p)
    for cat, rows in by_cat.items():
        n += rag_store.upsert(f"exemplars_{cat}", [r["id"] for r in rows],
                              [r["chosen"][:4000] for r in rows],
                              [{"source": r.get("source", "")} for r in rows])
    return n


def status() -> dict:
    st = load_state()
    from structural_dpo_collector import stats

    return {"pairs": stats(), "current_adapter": st["current_adapter"],
            "metrics": st["metrics"], "trained": len(st["trained_ids"]),
            "last": st["history"][-1] if st["history"] else None, "rag": rag_store.stats()}
