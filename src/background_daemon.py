"""24/7 idle-time self-training daemon.

Each cycle (default every 10 min):

1. **Synthetic stress tests** (only when the machine is idle): generate and repair bloated
   captions, over-wide tables, orphan/parenthetical floats, crowded diagrams and AI-styled
   paragraphs. Every repair goes through the real gates, which log (rejected, chosen) pairs.
   **Section stress tests** (``section_stress.py``) then run one cycle per canonical section:
   wrong section order for the venue, abstract without a quantitative result, introduction
   without bulleted contributions, related work written as a chronological author list,
   inconsistent notation in the methodology, setup without baselines, results without
   ablations, discussion without limitations and a conclusion that copies the abstract. Each
   pair is tagged with ``section`` and ``section_count`` and logged only when the section gate
   confirms the fault.
2. **Manual edits**: ``git diff`` of watched manuscript repositories since the last seen commit.
3. **Streaming curriculum** every ``harvest_every`` cycles (network; failures are tolerated),
   plus a section-blueprint refresh of every ISSN in ``section_journals`` (cached for 30 days;
   real sections that pass the gate become section pairs).
4. **Training** when enough new pairs exist: ``continuous_trainer.train`` (LoRA-DPO with
   rollback; prepares data only when no GPU is present) and a RAG refresh.

Control files live in ``data/``: ``daemon.pid``, ``daemon.stop`` (touch to stop) and
``daemon.log``. Configuration: ``data/daemon_config.json`` (see ``DEFAULT_CONFIG``).
"""

from __future__ import annotations

import json
import logging
import os
import random
import subprocess
import sys
import time
from pathlib import Path

from studio_common import DATA, read_json, write_json

PID = DATA / "daemon.pid"
STOP = DATA / "daemon.stop"
LOG = DATA / "daemon.log"
CONFIG = DATA / "daemon_config.json"
DEFAULT_CONFIG = {
    "interval_s": 600, "idle_minutes": 5, "cpu_idle_pct": 35, "stress_per_cycle": 3,
    "harvest_every": 6, "curriculum_batch": 20, "train_every_cycles": 36, "min_new_pairs": 64,
    "watched_repos": [], "render_dir": str(DATA / "daemon_scratch"), "verify_tables": False,
    "section_stress_per_cycle": 1, "section_journals": [],
}
log = logging.getLogger("scholar-studio.daemon")

SEED_CAPTIONS = [
    "Detection latency of the four variants across 12 traffic scenarios with 95% intervals.",
    "Spatial distribution of sensor faults over the 18-month deployment in the study corridor.",
    "Ablation of the fusion block on the held-out split; bars show mean F1 over five seeds.",
    "Training and validation loss of the proposed model and two baselines over 300 epochs.",
]
STAGES = ["Raw signal", "Denoising filter", "Feature extractor", "Temporal encoder",
          "Graph attention block", "Fusion layer", "Calibration head", "Decision rule",
          "Uncertainty estimator", "Alert dispatcher", "Context store", "Policy network"]


# ------------------------------------------------------------------------------- idle

def user_idle_seconds() -> float:
    if sys.platform == "win32":
        import ctypes

        class LASTINPUTINFO(ctypes.Structure):
            _fields_ = [("cbSize", ctypes.c_uint), ("dwTime", ctypes.c_uint)]

        lii = LASTINPUTINFO()
        lii.cbSize = ctypes.sizeof(lii)
        if ctypes.windll.user32.GetLastInputInfo(ctypes.byref(lii)):
            return (ctypes.windll.kernel32.GetTickCount() - lii.dwTime) / 1000.0
    return float("inf")  # headless servers: always idle


def is_idle(cfg: dict) -> bool:
    try:
        import psutil

        if psutil.cpu_percent(interval=1.0) > cfg["cpu_idle_pct"]:
            return False
    except ImportError:
        pass
    return user_idle_seconds() >= cfg["idle_minutes"] * 60


# --------------------------------------------------------------------- stress generators

def stress_caption(rng: random.Random) -> int:
    from global_journal_harvester import _bloat_caption
    from manuscript_linter import fix_tex_text

    cap = _bloat_caption(rng.choice(SEED_CAPTIONS)) + " " + _bloat_caption("").strip(".")
    tex = ("\\documentclass{article}\\usepackage{graphicx,placeins}\\begin{document}\n"
           "\\section{Results}\nFigure~\\ref{fig:s} compares the variants; the fused model is "
           "lower than the baseline in every scenario because it filters transient faults "
           "before the decision stage.\n\n\\begin{figure}[htbp]\\centering\n"
           "\\includegraphics[width=\\columnwidth]{x}\n"
           f"\\caption{{{cap}}}\\label{{fig:s}}\n\\end{{figure}}\n\\FloatBarrier\n"
           "\\end{document}\n")
    _, notes = fix_tex_text(tex, log=True)
    return len(notes)


def stress_table(rng: random.Random, verify: bool = False) -> int:
    from modern_table_styler import TableSpec, to_latex

    n_cols = rng.randint(8, 12)  # always wider than a 3.5 in column at default size
    cols = [f"metric_{i}" for i in range(n_cols)]
    rows = [{"method": f"{rng.choice(['Graph', 'Temporal', 'Hybrid', 'Sparse'])} variant {k}",
             **{c: round(rng.uniform(0.5, 99.9), rng.choice([1, 2, 3])) for c in cols}}
            for k in range(rng.randint(3, 7))]
    spec = TableSpec(columns=cols, directions={c: rng.choice(["up", "down"]) for c in cols},
                     caption="Synthetic stress table for width enforcement.", label="tab:s",
                     width="single")
    res = to_latex(rows, spec, log=True)
    if verify:
        from diagram_critic import critique_table_tex

        return int(critique_table_tex(res.latex, res.width_in).passed)
    return 1


def stress_callout(rng: random.Random) -> int:
    from manuscript_linter import lint_tex_text
    from structural_dpo_collector import log_pair

    a, b = rng.sample(["baseline", "the proposed model", "the ablated model", "the rule-based "
                       "detector"], 2)
    metric = rng.choice(["latency", "false alarm rate", "F1 score", "energy use"])
    fig = ("\\begin{figure}[htbp]\\centering\\includegraphics[width=\\columnwidth]{f}\n"
           f"\\caption{{Comparison of {metric} between {a} and {b} across all test scenarios "
           "and operating conditions.}\\label{fig:c}\n\\end{figure}\n\\FloatBarrier\n")
    head = "\\documentclass{article}\\usepackage{graphicx,placeins}\\begin{document}\n"
    bad = head + f"The evaluation covers {metric} (Fig.~\\ref{{fig:c}}).\n\n" + fig + \
        "\\end{document}\n"
    good = head + (f"Figure~\\ref{{fig:c}} compares the {metric} of {a} and {b}. {b[0].upper()}"
                   f"{b[1:]} is lower than {a} in every scenario, and the gap widens under "
                   "heavy load because the queue grows faster for the weaker model.\n\n") + \
        fig + "\\end{document}\n"
    if lint_tex_text(good).gate.passed and not lint_tex_text(bad).gate.passed:
        return int(bool(log_pair(bad, good, "prose_callout", "daemon_synthetic",
                                 {"synthetic": True})))
    return 0


def stress_diagram(rng: random.Random, out_dir: str) -> int:
    from diagram_critic import refine

    n_z = rng.randint(3, 5)
    labels = rng.sample(STAGES, min(len(STAGES), n_z * 2))
    zones, ids = [], []
    for zi in range(n_z):
        nodes = []
        for k in range(rng.randint(1, 2)):
            nid = f"n{zi}_{k}"
            nodes.append({"id": nid, "label": labels[(zi * 2 + k) % len(labels)] + " module"})
            ids.append((zi, nid))
        zones.append({"id": f"z{zi}", "label": f"Stage {zi + 1}",
                      "tone": ["slate", "teal", "amber", "coral", "lavender"][zi % 5],
                      "nodes": nodes})
    edges = []
    for (za, a) in ids:
        later = [b for zb, b in ids if zb > za]
        for b in rng.sample(later, min(len(later), rng.randint(1, 2))):
            edges.append({"src": a, "dst": b})
    spec = {"name": f"stress_{rng.randint(0, 10**6)}", "width": rng.choice(["single", "double"]),
            "routing": "bezier", "zones": zones, "edges": edges,
            "style": {"gap": 10, "node_gap": 2, "font_size": 9.5}}
    res = refine(spec, out_dir, log=True)
    return int(res.gate.passed)


def stress_style(rng: random.Random) -> int:
    from scholar_humanize.replay_buffer import AIBloatExpander
    from studio_common import STATE, read_jsonl
    from stylometric_humanizer import humanize_text

    anchors = read_jsonl(STATE / "humanize" / "academic_anchors.jsonl")
    if not anchors:
        return 0
    text = rng.choice(anchors).get("text", "")
    bloated = AIBloatExpander().expand(text) + " This pivotal finding underscores the " \
        "intricate interplay of the factors involved."
    res = humanize_text(bloated, "txt", log=True, source="daemon_synthetic")
    return int(res.text != bloated)


def run_stress(cfg: dict, rng: random.Random) -> dict:
    out = {}
    Path(cfg["render_dir"]).mkdir(parents=True, exist_ok=True)
    jobs = {"caption": lambda: stress_caption(rng),
            "table": lambda: stress_table(rng, cfg.get("verify_tables", False)),
            "callout": lambda: stress_callout(rng),
            "diagram": lambda: stress_diagram(rng, cfg["render_dir"]),
            "style": lambda: stress_style(rng)}
    for _ in range(cfg["stress_per_cycle"]):
        for name, job in jobs.items():
            try:
                out[name] = out.get(name, 0) + job()
            except Exception as exc:  # noqa: BLE001 - a failing generator must not stop the loop
                log.exception("stress %s failed: %s", name, exc)
    return out


def run_section_stress(cfg: dict, rng: random.Random) -> dict:
    """One verified (rejected, chosen) pair per canonical section plus one order pair."""
    from section_stress import run_section_stress as one_round

    out: dict = {}
    for _ in range(cfg.get("section_stress_per_cycle", 1)):
        try:
            for k, v in one_round(rng).items():
                out[k] = out.get(k, 0) + v
        except Exception as exc:  # noqa: BLE001
            log.exception("section stress failed: %s", exc)
    return out


def refresh_blueprints(cfg: dict) -> dict:
    from global_journal_harvester import harvest_sections

    out = {}
    for issn in cfg.get("section_journals", []):
        try:
            _, bp, cached = harvest_sections(issn, n=25, max_fulltext=15, allow_pdf=False)
            out[issn] = "cached" if cached else f"refreshed ({bp.get('source')})"
        except Exception as exc:  # noqa: BLE001
            out[issn] = f"skipped: {exc}"
    return out


# ------------------------------------------------------------------------- git edits

def collect_manual_edits(cfg: dict, state: dict) -> int:
    from structural_dpo_collector import collect_git_diff

    n = 0
    for repo in cfg.get("watched_repos", []):
        try:
            head = subprocess.run(["git", "-C", repo, "rev-parse", "HEAD"], capture_output=True,
                                  text=True, check=True).stdout.strip()
        except (subprocess.CalledProcessError, FileNotFoundError):
            continue
        last = state.setdefault("seen_heads", {}).get(repo)
        if last and last != head:
            n += len(collect_git_diff(repo, f"{last}..{head}"))
        state["seen_heads"][repo] = head
    return n


# ------------------------------------------------------------------------------ loop

def cycle(cfg: dict, state: dict, rng: random.Random, force_idle: bool = False) -> dict:
    rec: dict = {"cycle": state.get("cycles", 0) + 1, "t": time.strftime("%Y-%m-%dT%H:%M:%S")}
    if force_idle or is_idle(cfg):
        rec["stress"] = run_stress(cfg, rng)
        rec["section_stress"] = run_section_stress(cfg, rng)
    rec["manual_pairs"] = collect_manual_edits(cfg, state)
    if rec["cycle"] % cfg["harvest_every"] == 0:
        try:
            from global_journal_harvester import stream_curriculum

            rec["curriculum"] = stream_curriculum(1, cfg["curriculum_batch"])
        except Exception as exc:  # noqa: BLE001
            rec["curriculum"] = f"skipped: {exc}"
        if cfg.get("section_journals"):
            rec["blueprints"] = refresh_blueprints(cfg)
    if rec["cycle"] % cfg["train_every_cycles"] == 0:
        from continuous_trainer import train

        try:
            rec["train"] = train(min_new=cfg["min_new_pairs"]).get("status")
        except Exception as exc:  # noqa: BLE001
            rec["train"] = f"failed: {exc}"
    state["cycles"] = rec["cycle"]
    return rec


def run(once: bool = False, force_idle: bool = False, seed: int | None = None) -> None:
    DATA.mkdir(parents=True, exist_ok=True)
    logging.basicConfig(filename=LOG, level=logging.INFO,
                        format="%(asctime)s %(levelname)s %(message)s")
    cfg = {**DEFAULT_CONFIG, **read_json(CONFIG, {})}
    state_path = DATA / "daemon_state.json"
    state = read_json(state_path, {})
    rng = random.Random(seed)
    PID.write_text(str(os.getpid()))
    STOP.unlink(missing_ok=True)
    try:
        while True:
            rec = cycle(cfg, state, rng, force_idle)
            log.info(json.dumps(rec, default=str))
            write_json(state_path, state)
            if once or STOP.exists():
                break
            for _ in range(int(cfg["interval_s"])):
                if STOP.exists():
                    break
                time.sleep(1)
            if STOP.exists():
                break
    finally:
        PID.unlink(missing_ok=True)
        STOP.unlink(missing_ok=True)


def stop() -> bool:
    if PID.exists():
        STOP.touch()
        return True
    return False
