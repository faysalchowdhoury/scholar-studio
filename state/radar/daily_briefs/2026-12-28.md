# Scholar Radar Daily Brief: 2026-12-28

> 4 new works screened (openalex: 27, arxiv: 0, semantic_scholar: 100, crossref: 50, rss: 2). Profile: *ML for Smart & Sustainable Transportation and Grid-Interactive Cyber-Physical Systems*. Gap selected: **llm agent × EV charging-load forecasting & grid resilience** (gap score 3.3).

## 1. Working Title & Target Venues

**TRACE-EV: Attack-Aware Agentic Forecasting with Language-Model Context for EV Charging Load under False Data Injection**

Target venues: IEEE Transactions on Smart Grid, IEEE T-ITS, Applied Energy, Nature Energy, IEEE S&P, ACM CCS

## 2. Structured Abstract Draft

- **Background.** Public charging demand is bursty, spatially coupled through the road network, and increasingly sets the peak on distribution feeders. Operators need multi-horizon forecasts that stay usable when telemetry is missing or manipulated.
- **Gap.** Recent llm agent work is aimed at language and generic benchmarks, not at the station-level charging demand under attack. Today's crawl surfaced "Astryx: Building a Design System With the Community" (Meta FAIR), which shows the llm agent family moving fast. Of the four new papers we screened, none pairs llm agents with EV charging load.
- **Method.** We propose TRACE-EV. It couples a tool-using LLM agent for operator triage, which calls forecasting and detection tools, then explains its decision trace to an operator, with an LLM-conditioned forecaster that conditions numeric forecasts on retrieved event descriptions. A residual-consistency head flags nodes whose readings stop agreeing with their graph neighbours, so the forecaster can down-weight them online. Training mixes clean data with false data injection and spoofing / sybil perturbations drawn from an explicit threat model.
- **Evaluation.** The protocol uses ACN-Data (Caltech Adaptive Charging Network) and UrbanEV (Shenzhen, 1,682 stations), compares against Time-Series-Library and ART, and reports MAE / RMSE / MAPE at 15-min, 1-h, 24-h horizons together with detection latency (ms).
- **Contribution.** If the hypothesis holds, operators get one model that forecasts and screens its own inputs. Short version: fewer silent failures. Code, attack scripts and splits will be public.

**Full paragraph:**

Public charging demand is bursty, spatially coupled through the road network, and increasingly sets the peak on distribution feeders. Operators need multi-horizon forecasts that stay usable when telemetry is missing or manipulated. Recent llm agent work is aimed at language and generic benchmarks, not at the station-level charging demand under attack. Today's crawl surfaced "Astryx: Building a Design System With the Community" (Meta FAIR), which shows the llm agent family moving fast. Of the four new papers we screened, none pairs llm agents with EV charging load. We propose TRACE-EV. It couples a tool-using LLM agent for operator triage, which calls forecasting and detection tools, then explains its decision trace to an operator, with an LLM-conditioned forecaster that conditions numeric forecasts on retrieved event descriptions. A residual-consistency head flags nodes whose readings stop agreeing with their graph neighbours, so the forecaster can down-weight them online. Training mixes clean data with false data injection and spoofing / sybil perturbations drawn from an explicit threat model. The protocol uses ACN-Data (Caltech Adaptive Charging Network) and UrbanEV (Shenzhen, 1,682 stations), compares against Time-Series-Library and ART, and reports MAE / RMSE / MAPE at 15-min, 1-h, 24-h horizons together with detection latency (ms). If the hypothesis holds, operators get one model that forecasts and screens its own inputs. Short version: fewer silent failures. Code, attack scripts and splits will be public.

*Keywords:* llm agent, large language model, EV charging load, false data injection, robust forecasting, anomaly detection

## 3. Problem Statement & Notation

Given a dynamic graph $G_t$ and a possibly manipulated history $\tilde{X}$, learn $f_\theta$ that forecasts station-level charging demand over horizon $H$ while producing per-node trust scores $s_\omega$, such that worst-case error under the threat set $\Delta$ stays within a factor $(1+\kappa)$ of clean error and detection latency stays below a safety budget $\tau$.

```latex
G_t = (\mathcal{V}, \mathcal{E}_t, \mathbf{A}_t)\ \text{dynamic graph of } N=|\mathcal{V}| \text{ nodes (stations / vehicles / sensors)}
\mathbf{X}_{t-L+1:t} \in \mathbb{R}^{N \times L \times F}\ \text{observed history},\ \mathbf{Y}_{t+1:t+H} \in \mathbb{R}^{N \times H}\ \text{targets}
\tilde{\mathbf{X}} = \mathbf{X} + \boldsymbol{\delta},\ \|\boldsymbol{\delta}\|_{p} \le \epsilon,\ \boldsymbol{\delta} \in \Delta_{\text{threat}}\ \text{(adversarial manipulation)}
f_\theta = h_\phi \circ g_\psi\ \text{with temporal encoder } g_\psi \text{ and graph mixer } h_\phi;\ s_\omega(\tilde{\mathbf{X}}) \in [0,1]^N\ \text{trust scores}
\min_\theta \ \mathbb{E}_{(\mathbf{X},\mathbf{Y})}\Big[\max_{\boldsymbol{\delta}\in\Delta}\ \ell\big(f_\theta(\tilde{\mathbf{X}} \odot s_\omega),\mathbf{Y}\big)\Big] + \lambda\, \mathcal{L}_{\text{detect}}(s_\omega)
```

## 4. Proposed System Architecture / Algorithm Pipeline

1. Ingest: windowed telemetry (station-level charging demand) + road/feeder graph snapshot $G_t$.
2. Temporal encoder: tool-using LLM agent for operator triage per node (calls forecasting and detection tools, then explains its decision trace to an operator).
3. Spatial mixer: LLM-conditioned forecaster (conditions numeric forecasts on retrieved event descriptions).
4. Trust head: residual-consistency scorer $s_\omega$ comparing each node with its graph neighbours and its own forecast residual.
5. Gated forecast: down-weight low-trust inputs; output multi-horizon quantiles.
6. Adversarial curriculum: inner maximisation over false data injection, spoofing / sybil with budget $\epsilon$ ramp.
7. Operator report: forecast, flagged nodes, and an attribution trace per alert.

```text
telemetry + G_t ──► temporal encoder ──► spatial mixer ──► trust head ──► gated quantile forecast
                          ▲                                   │
                          └──── adversarial curriculum ◄──────┘ (inner max over threat set Δ)
```

## 5. Novelty Differentiation Table

Reverse-literature check (live, query: `llm agent large language model EV charging load false data injection robust forecasting anomaly detection`, 15 candidates). Minimum novelty distance: **0.945** → clear.

| # | Closest Prior Work | What It Does | Stated Gap | Our Proposed Method | Novelty Distance |
|---|---|---|---|---|---|
| 1 | [LLM-Powered Agentic AI Approach to Securing EV Charging Systems Against Cyber Threats](https://doi.org/10.1109/wowmom65615.2025.00053) (2025) | Electric vehicle (EV) charging systems are increasingly vulnerable to both cyber and physical attacks, posing significant risks to grid stability and operational security | Traditional machine learning (ML) models have demonstrated promise in intrusion and anomaly detection, however, their effectiveness is often limited by the lack of diverse real-world attack datasets, making them less re… | adds false data injection, spoofing / sybil; joint Agent+LLM forecasting with an online trust head trained against an explicit threat model | 0.945 |
| 2 | [Agent-driven anomaly detection in smart energy management systems: Taxonomy, evidence, and](https://doi.org/10.1016/j.egyai.2026.100851) (2026) | Smart energy management systems are shifting from passive monitoring toward proactive and increasingly autonomous operation, which makes timely anomaly detection essential to their security and resilience | No stated limitation; method uses federated learning, llm agent | adds large language model, false data injection, spoofing / sybil; joint Agent+LLM forecasting with an online trust head trained against an explicit threat model | 0.965 |
| 3 | [A comprehensive review on AIoT applications for intelligent EV charging/discharging ecosys](https://doi.org/10.1016/j.ecmx.2025.101088) (2025) | As a prompt solution to air pollution, global warming, and fossil fuel shortages, electric vehicle (EV) penetration has been massively increasing | No stated limitation; method uses a conventional pipeline | adds large language model, llm agent, false data injection; joint Agent+LLM forecasting with an online trust head trained against an explicit threat model | 0.966 |

## 6. Datasets, Baselines, Metrics & Ablation Matrix

**Open datasets / simulators**

- [ACN-Data (Caltech Adaptive Charging Network)](https://ev.caltech.edu/dataset): session-level charging records
- [UrbanEV (Shenzhen, 1,682 stations)](https://github.com/IntelligentSystemsLab/UrbanEV): city-scale occupancy/volume time series
- [Open Power System Data - time series](https://data.open-power-system-data.org/time_series/): system load & renewables for grid coupling
- [pandapower (feeder simulation)](https://github.com/e2nIEE/pandapower): distribution-grid impact studies
- [VeReMi / VeReMi Extension](https://veremi-dataset.github.io/): V2X misbehavior (position/speed falsification, Sybil, DoS)

**Open-source baselines**

- [Time-Series-Library](https://github.com/thuml/Time-Series-Library)
- [ART](https://github.com/Trusted-AI/adversarial-robustness-toolbox)
- [Chronos](https://github.com/amazon-science/chronos-forecasting)

**Metrics:** MAE / RMSE / MAPE at 15-min, 1-h, 24-h horizons; CRPS for probabilistic forecasts; peak-hour error; feeder overload hours avoided (simulated); detection latency (ms)

| Variant | Temporal encoder | Spatial mixer | Trust head | Adversarial curriculum |
|---|---|---|---|---|
| Full model | ✓ | ✓ | ✓ | ✓ |
| - trust head | ✓ | ✓ | ✗ | ✓ |
| - adversarial curriculum | ✓ | ✓ | ✓ | ✗ |
| - LLM spatial mixer | ✓ | ✗ | ✓ | ✓ |
| Agent → Transformer encoder | ✗ | ✓ | ✓ | ✓ |

## 7. Today's Top Crawled Papers & Lab Releases

| # | Title | Authors & Lab/University | DOI / arXiv / Blog URL | Code | Why It Matters |
|---|---|---|---|---|---|
| 1 | Astryx: Building a Design System With the Community |  (Meta FAIR) | [blog](https://engineering.fb.com/2026/12/28/open-source/astryx-building-a-design-system-with-the-community/) | [GitHub](https://github.com/meta/astryx) | From meta fair; uses llm agent; code released; same-day lab release (score 0.64). |
| 2 | Will This Query Get Faster? Precision-First Prediction of the Benefit of Expression-Level Cardinality Feedback | Jyoti Leeka (Microsoft Research) | [doi:10.5281/zenodo.25673924](https://doi.org/10.5281/zenodo.25673924) | – | From microsoft research (score 0.42). |
| 3 | The Orchestration Trap: How Lost Capacity Collapses Prefix-Cached LLM Fleets | FNU Tabish (Microsoft Research) | [doi:10.5281/zenodo.25677009](https://doi.org/10.5281/zenodo.25677009) | – | From microsoft research; uses large language model, llm agent (score 0.41). |
| 4 | Non-Interactive Classical Verification of QMA in the Plain Model | Alper Çakan (Carnegie Mellon University) | [paper](https://hexagonmath.org/2612.09610) | – | From carnegie mellon university (score 0.32). |

## 8. Trend Radar

- **Emerging keyphrases:** system, runs, ai agents, open, fleet, eight, outcome, test, assumption, features, learned, lessons
- **Architectures today:** llm agent (2), large language model (1)
- **Threat models today:** –
- **Datasets mentioned:** –
- **Cluster** (3 papers): runs, fleet, outcome, test, assumption, known
- **Cluster** (2 papers): system, eight, features, learned, lessons
- **Cluster** (2 papers): ai agents, open
- **Ranked cross-domain gaps:**
  - llm agent × EV charging-load forecasting & grid resilience: score 3.3 (2 arch papers, 0 domain papers, 0 at the intersection)
  - llm agent × V2X / cyber-physical security: score 3.3 (2 arch papers, 0 domain papers, 0 at the intersection)
  - llm agent × Predictive energy & emissions modeling: score 3.3 (2 arch papers, 0 domain papers, 0 at the intersection)
  - llm agent × Smart & sustainable transportation: score 3.3 (2 arch papers, 0 domain papers, 0 at the intersection)
  - large language model × EV charging-load forecasting & grid resilience: score 2.08 (1 arch papers, 0 domain papers, 0 at the intersection)

## 9. Copy-Paste LaTeX Publication Outline

```latex
\documentclass[journal]{IEEEtran}
\usepackage{amsmath,amssymb,booktabs,graphicx,algorithm,algpseudocode,hyperref}
\title{TRACE-EV: Attack-Aware Agentic Forecasting with Language-Model Context for EV Charging Load under False Data Injection}
\author{Author Names\thanks{Affiliations.}}
\begin{document}
\maketitle
\begin{abstract}
Public charging demand is bursty, spatially coupled through the road network, and increasingly sets the peak on distribution feeders. Operators need multi-horizon forecasts that stay usable when telemetry is missing or manipulated. Recent llm agent work is aimed at language and generic benchmarks, not at the station-level charging demand under attack. Today's crawl surfaced "Astryx: Building a Design System With the Community" (Meta FAIR), which shows the llm agent family moving fast. Of the four new papers we screened, none pairs llm agents with EV charging load. We propose TRACE-EV. It couples a tool-using LLM agent for operator triage, which calls forecasting and detection tools, then explains its decision trace to an operator, with an LLM-conditioned forecaster that conditions numeric forecasts on retrieved event descriptions. A residual-consistency head flags nodes whose readings stop agreeing with their graph neighbours, so the forecaster can down-weight them online. Training mixes clean data with false data injection and spoofing / sybil perturbations drawn from an explicit threat model. The protocol uses ACN-Data (Caltech Adaptive Charging Network) and UrbanEV (Shenzhen, 1,682 stations), compares against Time-Series-Library and ART, and reports MAE / RMSE / MAPE at 15-min, 1-h, 24-h horizons together with detection latency (ms). If the hypothesis holds, operators get one model that forecasts and screens its own inputs. Short version: fewer silent failures. Code, attack scripts and splits will be public.
\end{abstract}
\begin{IEEEkeywords}
llm agent, large language model, EV charging load, false data injection, robust forecasting, anomaly detection
\end{IEEEkeywords}

\section{Introduction}
% Motivation: EV charging-load forecasting \& grid resilience; gap: llm agent x EV charging-load forecasting \& grid resilience under attack.
% Contributions (3 bullets): model, trust head + threat model, open benchmark protocol.
Recent work \cite{anon2026astryx,leeka2026will,tabish2026orchestration,akan2026interactive,honnalli2025powered} ...

\section{Related Work}
\subsection{Llm Agent for Forecasting}
\subsection{Attacks and Defenses in V2X / cyber-physical security}

\section{Problem Formulation}
\begin{align}
  G_t = (\mathcal{V}, \mathcal{E}_t, \mathbf{A}_t)\ \text{dynamic graph of } N=|\mathcal{V}| \text{ nodes (stations / vehicles / sensors)} \\
  \mathbf{X}_{t-L+1:t} \in \mathbb{R}^{N \times L \times F}\ \text{observed history},\ \mathbf{Y}_{t+1:t+H} \in \mathbb{R}^{N \times H}\ \text{targets} \\
  \tilde{\mathbf{X}} = \mathbf{X} + \boldsymbol{\delta},\ \|\boldsymbol{\delta}\|_{p} \le \epsilon,\ \boldsymbol{\delta} \in \Delta_{\text{threat}}\ \text{(adversarial manipulation)} \\
  f_\theta = h_\phi \circ g_\psi\ \text{with temporal encoder } g_\psi \text{ and graph mixer } h_\phi;\ s_\omega(\tilde{\mathbf{X}}) \in [0,1]^N\ \text{trust scores} \\
  \min_\theta \ \mathbb{E}_{(\mathbf{X},\mathbf{Y})}\Big[\max_{\boldsymbol{\delta}\in\Delta}\ \ell\big(f_\theta(\tilde{\mathbf{X}} \odot s_\omega),\mathbf{Y}\big)\Big] + \lambda\, \mathcal{L}_{\text{detect}}(s_\omega) \\
\end{align}

\section{Method: TRACE-EV}
\begin{algorithm}[t]
\caption{TRACE-EV training loop}
\begin{algorithmic}[1]
  \State Ingest: windowed telemetry (station-level charging demand) + road/feeder graph snapshot G\_t.
  \State Temporal encoder: tool-using LLM agent for operator triage per node (calls forecasting and detection tools, then explains its decision trace to an operator).
  \State Spatial mixer: LLM-conditioned forecaster (conditions numeric forecasts on retrieved event descriptions).
  \State Trust head: residual-consistency scorer s\_\omega comparing each node with its graph neighbours and its own forecast residual.
  \State Gated forecast: down-weight low-trust inputs; output multi-horizon quantiles.
  \State Adversarial curriculum: inner maximisation over false data injection, spoofing / sybil with budget \epsilon ramp.
  \State Operator report: forecast, flagged nodes, and an attribution trace per alert.
\end{algorithmic}
\end{algorithm}

\section{Experimental Setup}
% Datasets: ACN-Data (Caltech Adaptive Charging Network); UrbanEV (Shenzhen, 1,682 stations); Open Power System Data - time series; pandapower (feeder simulation); VeReMi / VeReMi Extension
% Baselines: Time-Series-Library; ART; Chronos
% Metrics: MAE / RMSE / MAPE at 15-min, 1-h, 24-h horizons; CRPS for probabilistic forecasts; peak-hour error; feeder overload hours avoided (simulated); detection latency (ms)

\begin{table}[t]
\centering
\caption{Closest prior work vs.\ TRACE-EV}
\begin{tabular}{p{2.6cm}p{2.6cm}p{2.6cm}}
\toprule
Prior work & What it does & Our difference \\
\midrule
    LLM-Powered Agentic AI Approach to Securing EV Charging Syst (2025) & Electric vehicle (EV) charging systems are increasingly vulnerable to both cyber and physi & adds false data injection, spoofing / sybil; joint Agent+LLM forecasting with an online tr \\
    Agent-driven anomaly detection in smart energy management sy (2026) & Smart energy management systems are shifting from passive monitoring toward proactive and  & adds large language model, false data injection, spoofing / sybil; joint Agent+LLM forecas \\
    A comprehensive review on AIoT applications for intelligent  (2025) & As a prompt solution to air pollution, global warming, and fossil fuel shortages, electric & adds large language model, llm agent, false data injection; joint Agent+LLM forecasting wi \\
\bottomrule
\end{tabular}
\end{table}

\section{Results}
\subsection{Clean Accuracy}
\subsection{Robustness Under Attack}
\subsection{Ablations}

\section{Discussion and Limitations}
\section{Conclusion}
\bibliographystyle{IEEEtran}
\bibliography{refs}
\end{document}
```

## 10. BibTeX

```bibtex
@misc{anon2026astryx,
  title = {{Astryx: Building a Design System With the Community}},
  author = {Anonymous},
  year = {2026},
  howpublished = {Meta FAIR blog},
  url = {https://engineering.fb.com/2026/12/28/open-source/astryx-building-a-design-system-with-the-community/}
}

@article{leeka2026will,
  title = {{Will This Query Get Faster? Precision-First Prediction of the Benefit of Expression-Level Cardinality Feedback}},
  author = {Jyoti Leeka},
  year = {2026},
  journal = {Zenodo (CERN European Organization for Nuclear Research)},
  doi = {10.5281/zenodo.25673924},
  url = {https://doi.org/10.5281/zenodo.25673924}
}

@article{tabish2026orchestration,
  title = {{The Orchestration Trap: How Lost Capacity Collapses Prefix-Cached LLM Fleets}},
  author = {FNU Tabish},
  year = {2026},
  journal = {Zenodo (CERN European Organization for Nuclear Research)},
  doi = {10.5281/zenodo.25677009},
  url = {https://doi.org/10.5281/zenodo.25677009}
}

@misc{akan2026interactive,
  title = {{Non-Interactive Classical Verification of QMA in the Plain Model}},
  author = {Alper Çakan},
  year = {2026},
  howpublished = {Hexagon},
  url = {https://hexagonmath.org/2612.09610}
}

@article{honnalli2025powered,
  title = {{LLM-Powered Agentic AI Approach to Securing EV Charging Systems Against Cyber Threats}},
  author = {Ritesh Honnalli and Junaid Farooq},
  year = {2025},
  journal = {IEEE International Symposium on a World of Wireless, Mobile and Multimedia Networks (WoWMoM)},
  doi = {10.1109/wowmom65615.2025.00053},
  url = {https://doi.org/10.1109/wowmom65615.2025.00053}
}

@article{shen2026agent,
  title = {{Agent-driven anomaly detection in smart energy management systems: Taxonomy, evidence, and a deployment roadmap}},
  author = {Gang Shen and Yudong Liu and Zhiyin Yan and Dong Xiao and Guangyao Chen and Yonghong Tian},
  year = {2026},
  journal = {Energy and AI},
  doi = {10.1016/j.egyai.2026.100851},
  url = {https://doi.org/10.1016/j.egyai.2026.100851}
}

@article{tightiz2025comprehensive,
  title = {{A comprehensive review on AIoT applications for intelligent EV charging/discharging ecosystem}},
  author = {Lilia Tightiz and Lien Minh Dang and Joon Yoo and Sanjeevikumar Padmanaban},
  year = {2025},
  journal = {Energy Conversion and Management: X},
  doi = {10.1016/j.ecmx.2025.101088},
  url = {https://doi.org/10.1016/j.ecmx.2025.101088}
}
```

---
Machine-readable handoff: [`state/latest_plan.json`](https://raw.githubusercontent.com/faysalchowdhoury/scholar-radar/main/state/latest_plan.json). Figures/tables → `scholar-viz`; prose refinement → `scholar-humanize`.
