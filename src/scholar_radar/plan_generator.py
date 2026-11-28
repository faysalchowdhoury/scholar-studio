"""Research plan, publication outline and ecosystem handoff generator.

Produces a deterministic structured synthesis (always available) and, when OPENAI_API_KEY or
ANTHROPIC_API_KEY is configured, asks an LLM to polish the abstract. The LLM output is accepted only
if it passes the same prose checks as the deterministic draft; otherwise the draft is kept.
"""

from __future__ import annotations

import hashlib
import json
import logging
import os
import re
import urllib.request

from . import RAW_BASE

log = logging.getLogger(__name__)

# --------------------------------------------------------------------------- prose rules (scholar-humanize)
BANNED_PHRASES = [
    "delve", "tapestry", "landscape", "pivotal", "harness", "leverage", "cutting-edge", "groundbreaking",
    "revolutioniz", "seamless", "in today's", "it is important to note", "furthermore", "moreover",
    "plays a crucial role", "paradigm shift", "unlock", "realm", "navigate", "underscore", "showcase",
    "intricate", "multifaceted", "holistic", "game-changer", "game changer", "ever-evolving", "testament",
    "a myriad", "plethora", "in conclusion", "notably,", "crucial", "vital role", "embark", "elevate",
]
HUMANIZE_RULES = {
    "banned_phrases": BANNED_PHRASES,
    "sentence_length_words": {"min": 4, "max": 38, "target_stdev_at_least": 6},
    "max_em_dashes_per_paragraph": 0,
    "voice": "first-person plural, active, specific numbers over adjectives",
    "claims": "no unmeasured results; phrase outcomes as hypotheses or evaluation targets",
    "hedging": "one hedge per claim at most",
}


def cliche_violations(text: str) -> list[str]:
    low = text.lower()
    return [p for p in BANNED_PHRASES if p in low]


def burstiness(text: str) -> float:
    """Std-dev of sentence lengths in words (higher = more human rhythm)."""
    lens = [len(s.split()) for s in re.split(r"(?<=[.!?])\s+", text.strip()) if s.strip()]
    if len(lens) < 2:
        return 0.0
    mean = sum(lens) / len(lens)
    return (sum((x - mean) ** 2 for x in lens) / (len(lens) - 1)) ** 0.5


# --------------------------------------------------------------------------- knowledge kits (real, open resources)
DOMAIN_KITS = {
    "EV charging-load forecasting & grid resilience": {
        "short": "EV charging load", "title": "EV Charging Load", "object": "station-level charging demand",
        "problem": ("Public charging demand is bursty, spatially coupled through the road network, and increasingly "
                    "sets the peak on distribution feeders. Operators need multi-horizon forecasts that stay usable "
                    "when telemetry is missing or manipulated."),
        "datasets": [
            ("ACN-Data (Caltech Adaptive Charging Network)", "https://ev.caltech.edu/dataset", "session-level charging records"),
            ("UrbanEV (Shenzhen, 1,682 stations)", "https://github.com/IntelligentSystemsLab/UrbanEV", "city-scale occupancy/volume time series"),
            ("Open Power System Data - time series", "https://data.open-power-system-data.org/time_series/", "system load & renewables for grid coupling"),
            ("pandapower (feeder simulation)", "https://github.com/e2nIEE/pandapower", "distribution-grid impact studies"),
        ],
        "metrics": ["MAE / RMSE / MAPE at 15-min, 1-h, 24-h horizons", "CRPS for probabilistic forecasts",
                    "peak-hour error", "feeder overload hours avoided (simulated)"],
        "venues": ["IEEE Transactions on Smart Grid", "IEEE T-ITS", "Applied Energy", "Nature Energy"],
    },
    "V2X / cyber-physical security": {
        "short": "V2X security", "title": "V2X Safety Messages", "object": "basic safety message stream",
        "problem": ("Cooperative driving depends on beacons that any compromised on-board unit can falsify. "
                    "Detectors trained on fixed attack catalogues miss coordinated or slowly drifting attacks, "
                    "and they rarely run within the latency budget of a safety application."),
        "datasets": [
            ("VeReMi / VeReMi Extension", "https://veremi-dataset.github.io/", "V2X misbehavior (position/speed falsification, Sybil, DoS)"),
            ("Car-Hacking Dataset (HCRL)", "https://ocslab.hksecurity.net/Datasets/car-hacking-dataset", "in-vehicle CAN intrusion"),
            ("F2MD framework", "https://github.com/josephkamel/F2MD", "misbehavior-detection simulation on Veins/SUMO"),
            ("Eclipse SUMO", "https://github.com/eclipse-sumo/sumo", "traffic generation for new attack scenarios"),
        ],
        "metrics": ["F1 / AUROC per attack class", "detection latency (ms)", "false-alarm rate per 1k messages",
                    "robust accuracy under adaptive attacker"],
        "venues": ["IEEE S&P", "ACM CCS", "NDSS", "IEEE T-ITS"],
    },
    "Predictive energy & emissions modeling": {
        "short": "vehicle energy & emissions", "title": "Vehicle Energy and Emissions", "object": "trip-level energy and CO2 trace",
        "problem": ("Energy and emissions estimates drive eco-routing, fleet electrification and carbon accounting, "
                    "yet most models are fitted per vehicle type and degrade on unseen routes, weather and drivers."),
        "datasets": [
            ("Vehicle Energy Dataset (VED)", "https://github.com/gsoh/VED", "383 vehicles, fuel/energy + GPS"),
            ("eVED (extended VED)", "https://github.com/zhangsl2013/eVED", "map-matched VED with road attributes"),
            ("Open Power System Data - time series", "https://data.open-power-system-data.org/time_series/", "grid carbon intensity proxy"),
        ],
        "metrics": ["MAE / MAPE of trip energy (kWh, L)", "CO2 error (g/km)", "zero-shot error on unseen vehicles",
                    "calibration (PICP) of prediction intervals"],
        "venues": ["Applied Energy", "IEEE T-ITS", "Transportation Research Part D", "NeurIPS (Datasets & Benchmarks)"],
    },
    "Smart & sustainable transportation": {
        "short": "network traffic", "title": "Network Traffic", "object": "sensor-level traffic state",
        "problem": ("Road-network forecasting models are evaluated on a handful of small benchmarks and break when "
                    "sensors churn, the graph changes, or the model must transfer to a new city."),
        "datasets": [
            ("METR-LA / PEMS-BAY", "https://github.com/liyaguang/DCRNN", "loop-detector speed benchmarks"),
            ("LargeST", "https://github.com/liuxu77/LargeST", "8,600-sensor California benchmark"),
            ("Eclipse SUMO", "https://github.com/eclipse-sumo/sumo", "counterfactual scenario generation"),
        ],
        "metrics": ["MAE / RMSE / MAPE at 15/30/60 min", "transfer error to unseen city", "inference latency per graph"],
        "venues": ["IEEE T-ITS", "KDD", "NeurIPS", "Transportation Research Part C"],
    },
}

ARCH_KITS = {
    "state space model": {
        "lead": "State-Space", "support": "Selective State-Space Encoding",
        "name": "selective state-space (Mamba-style) encoder", "short": "SSM",
        "mechanism": "scans long histories in linear time with input-dependent state transitions",
        "baselines": [("Mamba", "https://github.com/state-spaces/mamba"), ("S4", "https://github.com/state-spaces/s4"),
                      ("PatchTST", "https://github.com/yuqinie98/PatchTST"), ("iTransformer", "https://github.com/thuml/iTransformer")],
    },
    "temporal graph network": {
        "lead": "Temporal-Graph", "support": "Temporal Graph Memory",
        "name": "temporal graph network with event memory", "short": "TGN",
        "mechanism": "keeps a per-node memory updated by timestamped interaction events",
        "baselines": [("TGN", "https://github.com/twitter-research/tgn"), ("Graph WaveNet", "https://github.com/nnzhan/Graph-WaveNet"),
                      ("DCRNN", "https://github.com/liyaguang/DCRNN"), ("STAEformer", "https://github.com/XDZhelheim/STAEformer")],
    },
    "graph neural network": {
        "lead": "Graph-Neural", "support": "Graph Message Passing",
        "name": "spatio-temporal graph neural network", "short": "STGNN",
        "mechanism": "propagates information over a learned adjacency between sensors",
        "baselines": [("Graph WaveNet", "https://github.com/nnzhan/Graph-WaveNet"), ("DCRNN", "https://github.com/liyaguang/DCRNN"),
                      ("PyTorch Geometric", "https://github.com/pyg-team/pytorch_geometric")],
    },
    "foundation model": {
        "lead": "Foundation-Model", "support": "Foundation-Model Priors",
        "name": "pretrained time-series foundation model with lightweight adapters", "short": "TSFM",
        "mechanism": "reuses a model pretrained on billions of time points and adapts it with a few thousand parameters",
        "baselines": [("Chronos", "https://github.com/amazon-science/chronos-forecasting"), ("TimesFM", "https://github.com/google-research/timesfm"),
                      ("Moirai (uni2ts)", "https://github.com/SalesforceAIResearch/uni2ts")],
    },
    "multimodal transformer": {
        "lead": "Multimodal", "support": "Multimodal Fusion",
        "name": "multimodal transformer fusing telemetry, maps and text", "short": "MMT",
        "mechanism": "aligns time series, road-graph tokens and operator notes in one attention space",
        "baselines": [("iTransformer", "https://github.com/thuml/iTransformer"), ("Time-Series-Library", "https://github.com/thuml/Time-Series-Library"),
                      ("Chronos", "https://github.com/amazon-science/chronos-forecasting")],
    },
    "large language model": {
        "lead": "LLM-Conditioned", "support": "Language-Model Context",
        "name": "LLM-conditioned forecaster", "short": "LLM",
        "mechanism": "conditions numeric forecasts on retrieved event descriptions",
        "baselines": [("Time-Series-Library", "https://github.com/thuml/Time-Series-Library"), ("Chronos", "https://github.com/amazon-science/chronos-forecasting")],
    },
    "llm agent": {
        "lead": "Agentic", "support": "Agentic Triage",
        "name": "tool-using LLM agent for operator triage", "short": "Agent",
        "mechanism": "calls forecasting and detection tools, then explains its decision trace to an operator",
        "baselines": [("Time-Series-Library", "https://github.com/thuml/Time-Series-Library"), ("ART", "https://github.com/Trusted-AI/adversarial-robustness-toolbox")],
    },
    "diffusion model": {
        "lead": "Diffusion-Augmented", "support": "Diffusion Scenario Generation",
        "name": "conditional diffusion generator", "short": "Diff",
        "mechanism": "samples realistic scenario trajectories conditioned on graph context",
        "baselines": [("Time-Series-Library", "https://github.com/thuml/Time-Series-Library")],
    },
    "mixture of experts": {
        "lead": "Mixture-of-Experts", "support": "Sparse Expert Routing",
        "name": "sparse mixture-of-experts head", "short": "MoE",
        "mechanism": "routes each node to a small set of regime-specific experts",
        "baselines": [("Time-Series-Library", "https://github.com/thuml/Time-Series-Library"), ("PatchTST", "https://github.com/yuqinie98/PatchTST")],
    },
    "transformer": {
        "lead": "Patch-Transformer", "support": "Patch Attention",
        "name": "patch-based transformer", "short": "Tfm",
        "mechanism": "attends over patched sub-series instead of individual steps",
        "baselines": [("PatchTST", "https://github.com/yuqinie98/PatchTST"), ("iTransformer", "https://github.com/thuml/iTransformer")],
    },
}
THREAT_TITLES = {
    "intrusion": "Network Intrusions", "adversarial examples": "Adversarial Perturbations",
    "data poisoning / backdoor": "Data Poisoning and Backdoors", "false data injection": "False Data Injection",
    "spoofing / sybil": "Spoofing and Sybil Attacks", "jamming / DoS": "Jamming and DoS Attacks",
    "V2X misbehavior": "V2X Misbehavior", "prompt injection / jailbreak": "Prompt Injection",
    "privacy inference": "Privacy Inference Attacks",
}
DEFAULT_ARCH = "state space model"
SECURITY_DOMAIN = "V2X / cyber-physical security"
EV_DOMAIN = "EV charging-load forecasting & grid resilience"


def _a(phrase: str) -> str:
    return ("an " if phrase[:1].lower() in "aeiou" or phrase.startswith(("LLM", "MoE")) else "a ") + phrase


def _plural(arch: str) -> str:
    return arch if arch.endswith("s") else arch + "s"


def _join(items: list[str]) -> str:
    items = [i for i in items if i]
    return items[0] if len(items) == 1 else ", ".join(items[:-1]) + " and " + items[-1] if items else ""


_NUMS = "zero one two three four five six seven eight nine ten".split()


def _num(n: int) -> str:
    return _NUMS[n] if 0 <= n < len(_NUMS) else str(n)


def _cap(text: str) -> str:
    return " ".join(w if w.isupper() or any(c.isdigit() for c in w) else w[:1].upper() + w[1:] for w in text.split())


def _pick(options: list[str], seed: str) -> str:
    h = int(hashlib.sha256(seed.encode()).hexdigest(), 16)
    return options[h % len(options)]


# --------------------------------------------------------------------------- BibTeX
def _bib_escape(s: str) -> str:
    s = s or ""
    for ch in "\\":
        s = s.replace(ch, " ")
    for ch in "&%$#_":
        s = s.replace(ch, "\\" + ch)
    return s.replace("{", "").replace("}", "").replace("~", "\\textasciitilde{}")


def bib_key(p: dict, used: set[str]) -> str:
    last = re.sub(r"[^A-Za-z]", "", (p.get("authors") or ["anon"])[0].split()[-1] if p.get("authors") else "anon") or "anon"
    year = (p.get("published") or "")[:4] or "nd"
    word = next((w for w in re.findall(r"[A-Za-z]+", p.get("title", "")) if len(w) > 3 and w.lower() not in {"with", "from", "towards", "toward", "using"}), "work")
    base = f"{last.lower()}{year}{word.lower()}"
    key, i = base, 0
    while key in used:
        i += 1
        key = base + "abcdefghijklmnopqrstuvwxyz"[(i - 1) % 26]
    used.add(key)
    return key


def to_bibtex(p: dict, key: str) -> str:
    authors = " and ".join(_bib_escape(a) for a in (p.get("authors") or ["Anonymous"])[:12])
    if len(p.get("authors") or []) > 12:
        authors += " and others"
    year = (p.get("published") or "")[:4] or "n.d."
    fields = [("title", "{" + _bib_escape(p.get("title", "")) + "}"), ("author", authors), ("year", year)]
    venue = p.get("venue", "")
    is_journal = bool(p.get("doi")) and p.get("kind") != "blog" and not venue.lower().startswith("arxiv") and venue
    if is_journal:
        etype = "article"
        fields.append(("journal", _bib_escape(venue)))
    else:
        etype = "misc"
        if p.get("arxiv_id"):
            fields += [("eprint", p["arxiv_id"]), ("archivePrefix", "arXiv")]
        hp = f"{venue}" if venue else "Online"
        fields.append(("howpublished", _bib_escape(hp)))
    if p.get("doi"):
        fields.append(("doi", p["doi"]))
    if p.get("url"):
        fields.append(("url", p["url"]))
    body = ",\n".join(f"  {k} = {{{v}}}" for k, v in fields)
    return f"@{etype}{{{key},\n{body}\n}}"


def bibtex_dict(papers: list[dict]) -> dict[str, str]:
    used: set[str] = set()
    out = {}
    for p in papers:
        k = bib_key(p, used)
        out[k] = to_bibtex(p, k)
    return out


# --------------------------------------------------------------------------- synthesis
def _why_it_matters(p: dict, profile: dict) -> str:
    bits = []
    if p.get("labs"):
        bits.append(f"from {', '.join(p['labs'][:2])}")
    if p.get("architectures"):
        bits.append(f"uses {', '.join(p['architectures'][:2])}")
    doms = sorted(p.get("domains", {}).items(), key=lambda x: -x[1])
    if doms:
        bits.append(f"touches {doms[0][0].split(' (')[0].lower()}")
    if p.get("threat_models"):
        bits.append(f"threat model: {p['threat_models'][0]}")
    if p.get("code_links"):
        bits.append("code released")
    if p.get("kind") == "blog":
        bits.append("same-day lab release")
    if not bits:
        bits.append("high novelty against today's corpus")
    s = p.get("scores", {})
    return "; ".join(bits).capitalize() + f" (score {s.get('composite', 0):.2f})."


def synthesize_plan(analysis: dict, profile: dict, date: str) -> dict:
    scored = analysis.get("scored", [])
    gaps = analysis.get("gaps", [])
    gap = gaps[0] if gaps else {"architecture": DEFAULT_ARCH, "domain": EV_DOMAIN, "score": 0.0,
                                "evidence_ids": [], "intersection_papers_today": 0}
    arch = gap["architecture"] if gap["architecture"] in ARCH_KITS else DEFAULT_ARCH
    domain = gap["domain"] if gap["domain"] in DOMAIN_KITS else EV_DOMAIN
    coupled = SECURITY_DOMAIN if domain != SECURITY_DOMAIN else EV_DOMAIN
    ak, dk, ck = ARCH_KITS[arch], DOMAIN_KITS[domain], DOMAIN_KITS[coupled]

    by_id = {p["id"]: p for p in scored}
    anchors = [by_id[i] for i in gap.get("evidence_ids", []) if i in by_id] or scored[:3]
    anchor = anchors[0] if anchors else None
    threats = [t for t, _ in analysis.get("threat_models", [])][:2] or ["false data injection", "spoofing / sybil"]
    second_arch = next((a for a, _ in analysis.get("architectures", []) if a != arch and a in ARCH_KITS
                        and "physics" not in a), "graph neural network" if arch != "graph neural network" else "foundation model")
    sk = ARCH_KITS[second_arch]

    seed = date + arch + domain
    acronym = _pick(["GRIDSENTRY", "CHARGEGUARD", "VOLTSCAN", "SAFEFLOW", "TRACE-EV", "AEGIS-ST"], seed) \
        if domain == EV_DOMAIN else _pick(["V2X-SCOPE", "BEACONGUARD", "SENTRY-ST", "TRUSTLANE", "AEGIS-ST"], seed)
    if domain not in (EV_DOMAIN, SECURITY_DOMAIN):
        acronym = _pick(["ECOSCAN", "TRACE-ST", "FLOWSENTRY", "AEGIS-ST"], seed)
    threat_title = THREAT_TITLES.get(threats[0], " and ".join(_cap(t) for t in threats[0].split(" / ")))
    title = (f"{acronym}: Attack-Aware {ak['lead']} Forecasting with {sk['support']} "
             f"for {dk['title']} under {threat_title}")

    anchor_line = ""
    if anchor:
        lab = f" ({anchor['labs'][0]})" if anchor.get("labs") else ""
        anchor_line = f" Today's crawl surfaced \"{anchor['title'][:110]}\"{lab}, which shows the {arch} family moving fast."
    n_inter = gap.get("intersection_papers_today", 0)
    n_threat = gap.get("intersection_with_threat_model", 0)
    n_all = analysis.get("n_papers", 0)
    if n_inter == 0:
        gap_sentence = (f"Of the {_num(n_all)} new papers we screened, none pairs {_plural(arch)} with {dk['short']}.")
    else:
        adv = "none of them models" if n_threat == 0 else f"only {_num(n_threat)} {'models' if n_threat == 1 else 'model'}"
        gap_sentence = (f"Of the {_num(n_all)} new papers we screened, {_num(n_inter)} "
                        f"{'pairs' if n_inter == 1 else 'pair'} {_plural(arch)} with {dk['short']}, and {adv} an adversary.")

    abstract = {
        "background": dk["problem"],
        "gap": (f"Recent {arch} work is aimed at language and generic benchmarks, not at the {dk['object']} "
                f"under attack.{anchor_line} {gap_sentence}"),
        "method": (f"We propose {acronym}. It couples {_a(ak['name'])}, which {ak['mechanism']}, with "
                   f"{_a(sk['name'])} that {sk['mechanism']}. A residual-consistency head flags nodes whose "
                   f"readings stop agreeing with their graph neighbours, so the forecaster can down-weight them online. "
                   f"Training mixes clean data with {threats[0]} and {threats[-1]} perturbations drawn from an "
                   f"explicit threat model."),
        "evaluation": (f"The protocol uses {dk['datasets'][0][0]} and {dk['datasets'][1][0]}, compares against "
                       f"{_join([b for b, _ in ak['baselines'][:3]])}, and reports {dk['metrics'][0]} together "
                       f"with {ck['metrics'][1] if len(ck['metrics']) > 1 else ck['metrics'][0]}."),
        "contribution": ("If the hypothesis holds, operators get one model that forecasts and screens its own "
                         "inputs. Short version: fewer silent failures. Code, attack scripts and splits will be public."),
    }
    abstract_text = " ".join(abstract.values())

    keywords = [arch, second_arch, dk["short"], threats[0].split(" /")[0], "robust forecasting", "anomaly detection"]
    notation = [
        r"G_t = (\mathcal{V}, \mathcal{E}_t, \mathbf{A}_t)\ \text{dynamic graph of } N=|\mathcal{V}| \text{ nodes (stations / vehicles / sensors)}",
        r"\mathbf{X}_{t-L+1:t} \in \mathbb{R}^{N \times L \times F}\ \text{observed history},\ \mathbf{Y}_{t+1:t+H} \in \mathbb{R}^{N \times H}\ \text{targets}",
        r"\tilde{\mathbf{X}} = \mathbf{X} + \boldsymbol{\delta},\ \|\boldsymbol{\delta}\|_{p} \le \epsilon,\ \boldsymbol{\delta} \in \Delta_{\text{threat}}\ \text{(adversarial manipulation)}",
        r"f_\theta = h_\phi \circ g_\psi\ \text{with temporal encoder } g_\psi \text{ and graph mixer } h_\phi;\ s_\omega(\tilde{\mathbf{X}}) \in [0,1]^N\ \text{trust scores}",
        r"\min_\theta \ \mathbb{E}_{(\mathbf{X},\mathbf{Y})}\Big[\max_{\boldsymbol{\delta}\in\Delta}\ \ell\big(f_\theta(\tilde{\mathbf{X}} \odot s_\omega),\mathbf{Y}\big)\Big] + \lambda\, \mathcal{L}_{\text{detect}}(s_\omega)",
    ]
    problem = (f"Given a dynamic graph $G_t$ and a possibly manipulated history $\\tilde{{X}}$, learn $f_\\theta$ "
               f"that forecasts {dk['object']} over horizon $H$ while producing per-node trust scores $s_\\omega$, "
               f"such that worst-case error under the threat set $\\Delta$ stays within a factor $(1+\\kappa)$ of clean error "
               f"and detection latency stays below a safety budget $\\tau$.")
    pipeline = [
        f"Ingest: windowed telemetry ({dk['object']}) + road/feeder graph snapshot $G_t$.",
        f"Temporal encoder: {ak['name']} per node ({ak['mechanism']}).",
        f"Spatial mixer: {sk['name']} ({sk['mechanism']}).",
        "Trust head: residual-consistency scorer $s_\\omega$ comparing each node with its graph neighbours and its own forecast residual.",
        "Gated forecast: down-weight low-trust inputs; output multi-horizon quantiles.",
        f"Adversarial curriculum: inner maximisation over {', '.join(threats)} with budget $\\epsilon$ ramp.",
        "Operator report: forecast, flagged nodes, and an attribution trace per alert.",
    ]
    baselines = list(dict.fromkeys(ak["baselines"] + sk["baselines"]))[:6]
    ablations = [
        ("Full model", "✓", "✓", "✓", "✓"),
        ("- trust head", "✓", "✓", "✗", "✓"),
        ("- adversarial curriculum", "✓", "✓", "✓", "✗"),
        (f"- {sk['short']} spatial mixer", "✓", "✗", "✓", "✓"),
        (f"{ak['short']} → Transformer encoder", "✗", "✓", "✓", "✓"),
    ]
    return {
        "date": date, "title": title, "acronym": acronym, "architecture": arch, "second_architecture": second_arch,
        "domain": domain, "coupled_domain": coupled, "gap": gap, "threat_models": threats,
        "architectures": [arch, second_arch],
        "venues": list(dict.fromkeys(dk["venues"] + ck["venues"][:2]))[:6],
        "abstract_sections": abstract, "abstract": abstract_text, "keywords": keywords,
        "problem_statement": problem, "notation": notation, "pipeline": pipeline,
        "datasets": dk["datasets"] + [d for d in ck["datasets"][:1] if d not in dk["datasets"]],
        "baselines": baselines, "metrics": dk["metrics"] + ck["metrics"][1:2], "ablations": ablations,
        "key_difference": f"joint {ak['short']}+{sk['short']} forecasting with an online trust head trained against an explicit threat model",
        "anchors": [a["id"] for a in anchors],
    }


# --------------------------------------------------------------------------- optional LLM polish
LLM_PROMPT = """Rewrite the abstract below for a top venue. Rules:
- 170-260 words, one paragraph, first-person plural, active voice.
- Vary sentence length sharply: include at least one sentence under 8 words and one over 28 words.
- Never use these words or phrases: {banned}.
- No em dashes. No claims of measured results: the study has not run yet, so phrase outcomes as hypotheses.
- Keep every dataset, baseline and method name exactly as given.
Return only the abstract text.

Title: {title}
Draft abstract: {abstract}"""


def _llm_polish(plan: dict) -> tuple[str | None, str | None]:
    prompt = LLM_PROMPT.format(banned=", ".join(BANNED_PHRASES), title=plan["title"], abstract=plan["abstract"])
    try:
        if os.environ.get("ANTHROPIC_API_KEY"):
            body = {
                "model": os.environ.get("ANTHROPIC_MODEL", "claude-opus-5-5"),
                "max_tokens": 4000,
                "output_config": {"effort": "medium"},
                "fallbacks": "default",
                "messages": [{"role": "user", "content": prompt}],
            }
            req = urllib.request.Request(
                "https://api.anthropic.com/v1/messages", data=json.dumps(body).encode(), method="POST",
                headers={"x-api-key": os.environ["ANTHROPIC_API_KEY"], "anthropic-version": "2023-06-01",
                         "anthropic-beta": "server-side-fallback-2026-07-01", "content-type": "application/json"})
            with urllib.request.urlopen(req, timeout=90) as r:
                data = json.loads(r.read().decode())
            if data.get("stop_reason") == "refusal":
                return None, "anthropic"
            text = "".join(b.get("text", "") for b in data.get("content", []) if b.get("type") == "text")
            return text.strip() or None, "anthropic"
        if os.environ.get("OPENAI_API_KEY"):
            body = {"model": os.environ.get("OPENAI_MODEL", "gpt-5-mini"),
                    "messages": [{"role": "user", "content": prompt}]}
            req = urllib.request.Request(
                "https://api.openai.com/v1/chat/completions", data=json.dumps(body).encode(), method="POST",
                headers={"Authorization": f"Bearer {os.environ['OPENAI_API_KEY']}", "Content-Type": "application/json"})
            with urllib.request.urlopen(req, timeout=90) as r:
                data = json.loads(r.read().decode())
            return (data["choices"][0]["message"]["content"] or "").strip() or None, "openai"
    except Exception as exc:  # noqa: BLE001 - the deterministic draft is always available
        log.warning("LLM polish failed, keeping deterministic abstract: %s", exc)
    return None, None


def maybe_polish(plan: dict) -> dict:
    text, provider = _llm_polish(plan)
    plan["llm"] = {"used": False, "provider": provider}
    if text and not cliche_violations(text) and "—" not in text and 120 <= len(text.split()) <= 320:
        plan["abstract_deterministic"] = plan["abstract"]
        plan["abstract"] = text
        plan["llm"]["used"] = True
    elif text:
        log.warning("LLM abstract rejected by prose checks; keeping deterministic draft")
    return plan


# --------------------------------------------------------------------------- rendering
def _md_escape_cell(s: str) -> str:
    return (s or "").replace("|", "\\|").replace("\n", " ")


def latex_outline(plan: dict, novelty: dict, bib_keys: list[str]) -> str:
    def tex(s: str) -> str:
        return re.sub(r"([&%#_])", r"\\\1", s or "")

    rows = "\n".join(
        f"    {tex(r['title'][:60])} ({r['year']}) & {tex(r['what_it_does'][:90])} & {tex(r['our_difference'][:90])} \\\\"
        for r in novelty.get("closest", [])) or "    -- & -- & -- \\\\"
    cites = ",".join(bib_keys[:5]) or "placeholder"
    notation = "\n".join(f"  {n} \\\\" for n in plan["notation"])
    pipeline = "\n".join(f"  \\State {tex(re.sub(r'\$', '', s))}" for s in plan["pipeline"])
    return rf"""\documentclass[journal]{{IEEEtran}}
\usepackage{{amsmath,amssymb,booktabs,graphicx,algorithm,algpseudocode,hyperref}}
\title{{{tex(plan['title'])}}}
\author{{Author Names\thanks{{Affiliations.}}}}
\begin{{document}}
\maketitle
\begin{{abstract}}
{tex(plan['abstract'])}
\end{{abstract}}
\begin{{IEEEkeywords}}
{tex(', '.join(plan['keywords']))}
\end{{IEEEkeywords}}

\section{{Introduction}}
% Motivation: {tex(plan['domain'])}; gap: {tex(plan['architecture'])} x {tex(plan['domain'])} under attack.
% Contributions (3 bullets): model, trust head + threat model, open benchmark protocol.
Recent work \cite{{{cites}}} ...

\section{{Related Work}}
\subsection{{{tex(plan['architecture'].title())} for Forecasting}}
\subsection{{Attacks and Defenses in {tex(plan['coupled_domain'])}}}

\section{{Problem Formulation}}
\begin{{align}}
{notation}
\end{{align}}

\section{{Method: {tex(plan['acronym'])}}}
\begin{{algorithm}}[t]
\caption{{{tex(plan['acronym'])} training loop}}
\begin{{algorithmic}}[1]
{pipeline}
\end{{algorithmic}}
\end{{algorithm}}

\section{{Experimental Setup}}
% Datasets: {tex('; '.join(d[0] for d in plan['datasets']))}
% Baselines: {tex('; '.join(b[0] for b in plan['baselines']))}
% Metrics: {tex('; '.join(plan['metrics']))}

\begin{{table}}[t]
\centering
\caption{{Closest prior work vs.\ {tex(plan['acronym'])}}}
\begin{{tabular}}{{p{{2.6cm}}p{{2.6cm}}p{{2.6cm}}}}
\toprule
Prior work & What it does & Our difference \\
\midrule
{rows}
\bottomrule
\end{{tabular}}
\end{{table}}

\section{{Results}}
\subsection{{Clean Accuracy}}
\subsection{{Robustness Under Attack}}
\subsection{{Ablations}}

\section{{Discussion and Limitations}}
\section{{Conclusion}}
\bibliographystyle{{IEEEtran}}
\bibliography{{refs}}
\end{{document}}"""


def viz_recipes(plan: dict) -> dict:
    return {
        "figures": [
            {"id": "fig1", "type": "architecture_diagram", "title": f"{plan['acronym']} pipeline",
             "nodes": [s.split(":")[0] for s in plan["pipeline"]], "layout": "left-to-right"},
            {"id": "fig2", "type": "line_chart", "title": "Error vs. forecast horizon (clean and under attack)",
             "x": "horizon", "y": "MAE", "series": ["proposed", *[b[0] for b in plan["baselines"][:3]]], "facet": "attack_budget_epsilon"},
            {"id": "fig3", "type": "heatmap", "title": "Ablation matrix: metric delta vs. full model",
             "rows": [a[0] for a in plan["ablations"]], "cols": plan["metrics"][:3]},
            {"id": "fig4", "type": "roc_curve", "title": "Trust-head detection per attack class", "classes": plan["threat_models"]},
        ],
        "tables": [
            {"id": "tab1", "type": "novelty_differentiation", "source": "latest_plan.json#/novelty/closest"},
            {"id": "tab2", "type": "main_results", "rows": ["proposed", *[b[0] for b in plan["baselines"]]],
             "cols": plan["metrics"], "highlight": "best_per_column"},
            {"id": "tab3", "type": "dataset_summary", "rows": [d[0] for d in plan["datasets"]]},
        ],
        "style": {"palette": "colorblind-safe", "font": "serif, 8pt", "width": "IEEE single column 3.5in"},
    }


def render_brief(plan: dict, novelty: dict, analysis: dict, top: list[dict], bib: dict[str, str],
                 profile: dict, crawl_stats: dict) -> str:
    L: list[str] = []
    a = L.append
    n_new = analysis.get("n_papers", 0)
    src = ", ".join(f"{k}: {v['count']}" + (" (failed)" if v.get("error") else "") for k, v in crawl_stats.items())
    a(f"# Scholar Radar Daily Brief: {plan['date']}")
    a("")
    a(f"> {n_new} new works screened ({src}). Profile: *{profile.get('name', '')}*. "
      f"Gap selected: **{plan['architecture']} × {plan['domain']}** (gap score {plan['gap'].get('score', 0)}).")
    a("")
    a("## 1. Working Title & Target Venues")
    a("")
    a(f"**{plan['title']}**")
    a("")
    a("Target venues: " + ", ".join(plan["venues"]))
    a("")
    a("## 2. Structured Abstract Draft")
    a("")
    for k, v in plan["abstract_sections"].items():
        a(f"- **{k.title()}.** {v}")
    a("")
    a("**Full paragraph" + (" (LLM-polished, " + plan["llm"]["provider"] + ")" if plan.get("llm", {}).get("used") else "") + ":**")
    a("")
    a(plan["abstract"])
    a("")
    a(f"*Keywords:* {', '.join(plan['keywords'])}")
    a("")
    a("## 3. Problem Statement & Notation")
    a("")
    a(plan["problem_statement"])
    a("")
    a("```latex")
    L.extend(plan["notation"])
    a("```")
    a("")
    a("## 4. Proposed System Architecture / Algorithm Pipeline")
    a("")
    for i, s in enumerate(plan["pipeline"], 1):
        a(f"{i}. {s}")
    a("")
    a("```text")
    a("telemetry + G_t ──► temporal encoder ──► spatial mixer ──► trust head ──► gated quantile forecast")
    a("                          ▲                                   │")
    a("                          └──── adversarial curriculum ◄──────┘ (inner max over threat set Δ)")
    a("```")
    a("")
    a("## 5. Novelty Differentiation Table")
    a("")
    a(f"Reverse-literature check ({novelty['mode']}, query: `{novelty['query']}`, "
      f"{novelty['candidates_considered']} candidates). Minimum novelty distance: **{novelty['min_novelty_distance']}** → {novelty['verdict']}.")
    a("")
    a("| # | Closest Prior Work | What It Does | Stated Gap | Our Proposed Method | Novelty Distance |")
    a("|---|---|---|---|---|---|")
    for i, r in enumerate(novelty["closest"], 1):
        link = f"[{_md_escape_cell(r['title'][:90])}]({r['url']})" if r.get("url") else _md_escape_cell(r["title"][:90])
        a(f"| {i} | {link} ({r['year']}) | {_md_escape_cell(r['what_it_does'])} | {_md_escape_cell(r['gap'])} | "
          f"{_md_escape_cell(r['our_difference'])} | {r['novelty_distance']} |")
    if not novelty["closest"]:
        a("| – | No candidates retrieved | – | – | – | – |")
    a("")
    a("## 6. Datasets, Baselines, Metrics & Ablation Matrix")
    a("")
    a("**Open datasets / simulators**")
    a("")
    for name, url, note in plan["datasets"]:
        a(f"- [{name}]({url}): {note}")
    a("")
    a("**Open-source baselines**")
    a("")
    for name, url in plan["baselines"]:
        a(f"- [{name}]({url})")
    a("")
    a("**Metrics:** " + "; ".join(plan["metrics"]))
    a("")
    a("| Variant | Temporal encoder | Spatial mixer | Trust head | Adversarial curriculum |")
    a("|---|---|---|---|---|")
    for row in plan["ablations"]:
        a("| " + " | ".join(row) + " |")
    a("")
    a("## 7. Today's Top Crawled Papers & Lab Releases")
    a("")
    a("| # | Title | Authors & Lab/University | DOI / arXiv / Blog URL | Code | Why It Matters |")
    a("|---|---|---|---|---|---|")
    for i, p in enumerate(top, 1):
        authors = ", ".join(p.get("authors", [])[:3]) + (" et al." if len(p.get("authors", [])) > 3 else "")
        labs = ", ".join(p.get("labs", [])[:2]) or ", ".join(p.get("affiliations", [])[:1])
        ident = (f"doi:{p['doi']}" if p.get("doi") else f"arXiv:{p['arxiv_id']}" if p.get("arxiv_id") else p.get("kind", "link"))
        code = " ".join(f"[{'HF' if 'huggingface' in c else 'GitHub'}]({c})" for c in (p.get("code_links", []) + p.get("dataset_links", []))[:2]) or "–"
        a(f"| {i} | {_md_escape_cell(p['title'][:120])} | {_md_escape_cell(authors)}" + (f" ({_md_escape_cell(labs)})" if labs else "")
          + f" | [{_md_escape_cell(ident)}]({p.get('url', '')}) | {code} | {_md_escape_cell(_why_it_matters(p, profile))} |")
    if not top:
        a("| – | No new works today (all sources empty or already seen). | – | – | – | – |")
    a("")
    a("## 8. Trend Radar")
    a("")
    a("- **Emerging keyphrases:** " + (", ".join(k for k, _ in analysis.get("keyphrases", [])[:12]) or "–"))
    a("- **Architectures today:** " + (", ".join(f"{k} ({v})" for k, v in analysis.get("architectures", [])[:8]) or "–"))
    a("- **Threat models today:** " + (", ".join(f"{k} ({v})" for k, v in analysis.get("threat_models", [])[:6]) or "–"))
    a("- **Datasets mentioned:** " + (", ".join(f"{k} ({v})" for k, v in analysis.get("datasets", [])[:6]) or "–"))
    for c in analysis.get("clusters", [])[:4]:
        a(f"- **Cluster** ({c['papers']} papers): {', '.join(c['phrases'][:6])}")
    if analysis.get("limitations"):
        a("- **Stated limitations / future-work hooks:**")
        for h in analysis["limitations"][:4]:
            a(f"  - *{_md_escape_cell(h['title'][:80])}*: \"{h['hook'][:220]}\"")
    a("- **Ranked cross-domain gaps:**")
    for g in analysis.get("gaps", [])[:5]:
        a(f"  - {g['architecture']} × {g['domain']}: score {g['score']} "
          f"({g['arch_papers_today']} arch papers, {g['domain_papers_today']} domain papers, {g['intersection_papers_today']} at the intersection)")
    a("")
    a("## 9. Copy-Paste LaTeX Publication Outline")
    a("")
    a("```latex")
    a(latex_outline(plan, novelty, list(bib)))
    a("```")
    a("")
    a("## 10. BibTeX")
    a("")
    a("```bibtex")
    a("\n\n".join(bib.values()) or "% no entries today")
    a("```")
    a("")
    a("---")
    a(f"Machine-readable handoff: [`state/latest_plan.json`]({RAW_BASE}/state/latest_plan.json). "
      "Figures/tables → `scholar-viz`; prose refinement → `scholar-humanize`.")
    return "\n".join(L) + "\n"


def build_handoff(plan: dict, novelty: dict, top: list[dict], bib: dict[str, str]) -> dict:
    return {
        "schema": "scholar-radar/plan@1",
        "date": plan["date"], "title": plan["title"], "acronym": plan["acronym"], "venues": plan["venues"],
        "abstract": plan["abstract"], "abstract_sections": plan["abstract_sections"], "keywords": plan["keywords"],
        "gap": plan["gap"], "architecture": plan["architecture"], "second_architecture": plan["second_architecture"],
        "domain": plan["domain"], "coupled_domain": plan["coupled_domain"], "threat_models": plan["threat_models"],
        "problem_statement": plan["problem_statement"], "notation": plan["notation"], "pipeline": plan["pipeline"],
        "datasets": [{"name": n, "url": u, "note": t} for n, u, t in plan["datasets"]],
        "baselines": [{"name": n, "url": u} for n, u in plan["baselines"]],
        "metrics": plan["metrics"],
        "ablations": [dict(zip(["variant", "temporal_encoder", "spatial_mixer", "trust_head", "adversarial_curriculum"], r, strict=True)) for r in plan["ablations"]],
        "novelty": novelty,
        "top_papers": [{"id": p["id"], "title": p["title"], "url": p.get("url"), "doi": p.get("doi"),
                        "labs": p.get("labs", []), "code_links": p.get("code_links", []), "scores": p.get("scores", {})} for p in top],
        "handoff": {
            "scholar-viz": viz_recipes(plan),
            "scholar-humanize": {"target": "abstract, introduction, related work", **HUMANIZE_RULES},
        },
        "bibtex": bib,
        "llm": plan.get("llm", {"used": False, "provider": None}),
        "prose_check": {"cliche_violations": cliche_violations(plan["abstract"]),
                        "sentence_length_stdev": round(burstiness(plan["abstract"]), 2)},
    }
