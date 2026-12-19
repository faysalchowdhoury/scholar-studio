# Scholar Radar Daily Brief: 2026-12-19

> 33 new works screened (openalex: 78, arxiv: 200, semantic_scholar: 100, crossref: 50, rss: 27). Profile: *ML for Smart & Sustainable Transportation and Grid-Interactive Cyber-Physical Systems*. Gap selected: **foundation model × EV charging-load forecasting & grid resilience** (gap score 4.264).

## 1. Working Title & Target Venues

**VOLTSCAN: Attack-Aware Foundation-Model Forecasting with Agentic Triage for EV Charging Load under Network Intrusions**

Target venues: IEEE Transactions on Smart Grid, IEEE T-ITS, Applied Energy, Nature Energy, IEEE S&P, ACM CCS

## 2. Structured Abstract Draft

- **Background.** Public charging demand is bursty, spatially coupled through the road network, and increasingly sets the peak on distribution feeders. Operators need multi-horizon forecasts that stay usable when telemetry is missing or manipulated.
- **Gap.** Recent foundation model work is aimed at language and generic benchmarks, not at the station-level charging demand under attack. Today's crawl surfaced "PanicleDiff: A Diffusion Cross-Attention-Guided rice panicle segmentation framework based on foundation models", which shows the foundation model family moving fast. Of the 33 new papers we screened, none pairs foundation models with EV charging load.
- **Method.** We propose VOLTSCAN. It couples a pretrained time-series foundation model with lightweight adapters, which reuses a model pretrained on billions of time points and adapts it with a few thousand parameters, with a tool-using LLM agent for operator triage that calls forecasting and detection tools, then explains its decision trace to an operator. A residual-consistency head flags nodes whose readings stop agreeing with their graph neighbours, so the forecaster can down-weight them online. Training mixes clean data with intrusion and adversarial examples perturbations drawn from an explicit threat model.
- **Evaluation.** The protocol uses ACN-Data (Caltech Adaptive Charging Network) and UrbanEV (Shenzhen, 1,682 stations), compares against Chronos, TimesFM and Moirai (uni2ts), and reports MAE / RMSE / MAPE at 15-min, 1-h, 24-h horizons together with detection latency (ms).
- **Contribution.** If the hypothesis holds, operators get one model that forecasts and screens its own inputs. Short version: fewer silent failures. Code, attack scripts and splits will be public.

**Full paragraph:**

Public charging demand is bursty, spatially coupled through the road network, and increasingly sets the peak on distribution feeders. Operators need multi-horizon forecasts that stay usable when telemetry is missing or manipulated. Recent foundation model work is aimed at language and generic benchmarks, not at the station-level charging demand under attack. Today's crawl surfaced "PanicleDiff: A Diffusion Cross-Attention-Guided rice panicle segmentation framework based on foundation models", which shows the foundation model family moving fast. Of the 33 new papers we screened, none pairs foundation models with EV charging load. We propose VOLTSCAN. It couples a pretrained time-series foundation model with lightweight adapters, which reuses a model pretrained on billions of time points and adapts it with a few thousand parameters, with a tool-using LLM agent for operator triage that calls forecasting and detection tools, then explains its decision trace to an operator. A residual-consistency head flags nodes whose readings stop agreeing with their graph neighbours, so the forecaster can down-weight them online. Training mixes clean data with intrusion and adversarial examples perturbations drawn from an explicit threat model. The protocol uses ACN-Data (Caltech Adaptive Charging Network) and UrbanEV (Shenzhen, 1,682 stations), compares against Chronos, TimesFM and Moirai (uni2ts), and reports MAE / RMSE / MAPE at 15-min, 1-h, 24-h horizons together with detection latency (ms). If the hypothesis holds, operators get one model that forecasts and screens its own inputs. Short version: fewer silent failures. Code, attack scripts and splits will be public.

*Keywords:* foundation model, llm agent, EV charging load, intrusion, robust forecasting, anomaly detection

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
2. Temporal encoder: pretrained time-series foundation model with lightweight adapters per node (reuses a model pretrained on billions of time points and adapts it with a few thousand parameters).
3. Spatial mixer: tool-using LLM agent for operator triage (calls forecasting and detection tools, then explains its decision trace to an operator).
4. Trust head: residual-consistency scorer $s_\omega$ comparing each node with its graph neighbours and its own forecast residual.
5. Gated forecast: down-weight low-trust inputs; output multi-horizon quantiles.
6. Adversarial curriculum: inner maximisation over intrusion, adversarial examples with budget $\epsilon$ ramp.
7. Operator report: forecast, flagged nodes, and an attribution trace per alert.

```text
telemetry + G_t ──► temporal encoder ──► spatial mixer ──► trust head ──► gated quantile forecast
                          ▲                                   │
                          └──── adversarial curriculum ◄──────┘ (inner max over threat set Δ)
```

## 5. Novelty Differentiation Table

Reverse-literature check (live, query: `foundation model llm agent EV charging load intrusion robust forecasting anomaly detection`, 14 candidates). Minimum novelty distance: **0.962** → clear.

| # | Closest Prior Work | What It Does | Stated Gap | Our Proposed Method | Novelty Distance |
|---|---|---|---|---|---|
| 1 | [Investigation of generative artificial intelligence for sustainable smart grids](https://escholarship.mcgill.ca/concern/theses/7m01bs28s) (2025) | The increasing demand for sustainable energy solutions has driven the transition from traditional power grids to smart grids, which integrate real-time monitoring, artificial intelligence, and advanced control mechanism… | No stated limitation; method uses diffusion model, foundation model, large language model | adds llm agent, adversarial examples; joint TSFM+Agent forecasting with an online trust head trained against an explicit threat model | 0.962 |
| 2 | [A comprehensive review on AIoT applications for intelligent EV charging/discharging ecosys](https://doi.org/10.1016/j.ecmx.2025.101088) (2025) | As a prompt solution to air pollution, global warming, and fossil fuel shortages, electric vehicle (EV) penetration has been massively increasing | No stated limitation; method uses a conventional pipeline | adds foundation model, llm agent, adversarial examples; joint TSFM+Agent forecasting with an online trust head trained against an explicit threat model | 0.966 |
| 3 | [Artificial Intelligence in the Energy Sector: A Review of Common Applications](https://doi.org/10.5281/zenodo.22995420) (2026) | Artificial intelligence (AI) is increasingly being applied across the energy sector to support forecasting, diagnosis, optimization, control, and system planning | No stated limitation; method uses federated learning, foundation model, graph neural network, physics-informed neural network | adds llm agent, adversarial examples; joint TSFM+Agent forecasting with an online trust head trained against an explicit threat model | 0.969 |

## 6. Datasets, Baselines, Metrics & Ablation Matrix

**Open datasets / simulators**

- [ACN-Data (Caltech Adaptive Charging Network)](https://ev.caltech.edu/dataset): session-level charging records
- [UrbanEV (Shenzhen, 1,682 stations)](https://github.com/IntelligentSystemsLab/UrbanEV): city-scale occupancy/volume time series
- [Open Power System Data - time series](https://data.open-power-system-data.org/time_series/): system load & renewables for grid coupling
- [pandapower (feeder simulation)](https://github.com/e2nIEE/pandapower): distribution-grid impact studies
- [VeReMi / VeReMi Extension](https://veremi-dataset.github.io/): V2X misbehavior (position/speed falsification, Sybil, DoS)

**Open-source baselines**

- [Chronos](https://github.com/amazon-science/chronos-forecasting)
- [TimesFM](https://github.com/google-research/timesfm)
- [Moirai (uni2ts)](https://github.com/SalesforceAIResearch/uni2ts)
- [Time-Series-Library](https://github.com/thuml/Time-Series-Library)
- [ART](https://github.com/Trusted-AI/adversarial-robustness-toolbox)

**Metrics:** MAE / RMSE / MAPE at 15-min, 1-h, 24-h horizons; CRPS for probabilistic forecasts; peak-hour error; feeder overload hours avoided (simulated); detection latency (ms)

| Variant | Temporal encoder | Spatial mixer | Trust head | Adversarial curriculum |
|---|---|---|---|---|
| Full model | ✓ | ✓ | ✓ | ✓ |
| - trust head | ✓ | ✓ | ✗ | ✓ |
| - adversarial curriculum | ✓ | ✓ | ✓ | ✗ |
| - Agent spatial mixer | ✓ | ✗ | ✓ | ✓ |
| TSFM → Transformer encoder | ✗ | ✓ | ✓ | ✓ |

## 7. Today's Top Crawled Papers & Lab Releases

| # | Title | Authors & Lab/University | DOI / arXiv / Blog URL | Code | Why It Matters |
|---|---|---|---|---|---|
| 1 | Optimal siting of electric vehicle charging stations in distribution network considering charging station owner decision | L. Pham, T. Nguyen, V. A. Nguyen et al. | [doi:10.1016/j.nxener.2026.101280](https://www.semanticscholar.org/paper/b5cc25e65e4b9c9c63a63bbe45a5f06b685fff93) | – | Touches ev charging-load forecasting & grid resilience (score 0.54). |
| 2 | Multi-agent reinforcement learning-based integrated consumption minimization strategy for cooperative control of eco-dri | Nuo Lei, Hao Zhang, Hanchen Deng et al. (Carnegie Mellon University) | [doi:10.1016/j.energy.2026.143469](https://doi.org/10.1016/j.energy.2026.143469) | – | From carnegie mellon university; uses llm agent, reinforcement learning; touches predictive energy & emissions modeling (score 0.50). |
| 3 | Learning-based tracking perimeter control for two-region macroscopic traffic dynamics | Can Chen, Yunping Huang, Hongwei Zhang et al. (MIT) | [doi:10.1080/21680566.2026.2777473](https://doi.org/10.1080/21680566.2026.2777473) | – | From mit; touches smart & sustainable transportation (score 0.50). |
| 4 | A two-phase adversarially robust learning-based tracking in non-zero sum dynamical games | Varkey M. John, Kyriakos G. Vamvoudakis (Georgia Tech) | [doi:10.1016/j.automatica.2026.113410](https://doi.org/10.1016/j.automatica.2026.113410) | – | From georgia tech; uses reinforcement learning; touches v2x / cyber-physical security; threat model: adversarial examples (score 0.49). |
| 5 | Integration of Grid-to-Vehicle, Vehicle-to-Grid, and Vehicle-for-Grid charging in smart grids: A review with insights fo | Mohamed Mezouari, Ahmed Gaga, Elmostafa Atify et al. | [doi:10.1016/j.est.2026.126318](https://www.semanticscholar.org/paper/c79876f8ebc6e91a218a60029417aeec55c41a06) | – | Touches ev charging-load forecasting & grid resilience (score 0.48). |
| 6 | Demand-responsive energy management system for a standalone photovoltaic-integrated battery energy storage system for el | Agrima Chandra, P. Gaur, Anuradha Tomar | [doi:10.1016/j.est.2026.126302](https://www.semanticscholar.org/paper/d72703ac77236e4b9463a844261d44fedb723cf8) | – | Touches ev charging-load forecasting & grid resilience (score 0.47). |
| 7 | HYBRID TRANSFORMER–REINFORCEMENT LEARNING ARCHITECTURE FOR INTELLIGENT FUNCTION SCHEDULING IN SERVERLESS COMPUTING | Srikanth Madishetti, Venkata Ramireddy Koteru, Veera Venkata Sunil Kumar Seelam et al. (Amazon Science) | [doi:10.30574/ijsra.2026.21.3.2140](https://doi.org/10.30574/ijsra.2026.21.3.2140) | – | From amazon science; uses transformer, reinforcement learning (score 0.46). |
| 8 | An Interpretable AI Framework for Smart Meter Energy Theft Detection with Real-Time Dashboard | Muhamad Absar | [doi:10.4028/p-ldc8h9](https://www.semanticscholar.org/paper/6dbca42380a2e7d93aa89095dfe062b82ad57c9c) | – | Touches ev charging-load forecasting & grid resilience (score 0.44). |
| 9 | Catching attacks that do not matter: Detection accuracy versus operational harm in smart grid energy management: A struc | Theyab R. Alsenani, Sulman Shahzad | [doi:10.1016/j.apenergy.2026.129484](https://www.semanticscholar.org/paper/bb9577aa1c8c26cb4a99e2b8d73191a238b358c8) | – | Touches ev charging-load forecasting & grid resilience (score 0.43). |
| 10 | A dual-perspective framework for diagnosing the equity of electric vehicle charging infrastructure access in high-densit | Xu-Teng Lu, Henry J. X. Liu, M. Sing | [doi:10.1016/j.tra.2026.105407](https://www.semanticscholar.org/paper/879bd615953ce62180d449aed099772f8dd37a5f) | – | Touches ev charging-load forecasting & grid resilience (score 0.41). |
| 11 | Automated synthesis of work–heat‐integrated distillation systems using Bayesian optimization | Chaitanya Vuppanapalli, Dominic C.Y. Foo (MIT) | [doi:10.1002/aic.70795](https://doi.org/10.1002/aic.70795) | – | From mit; touches predictive energy & emissions modeling (score 0.40). |
| 12 | Why Europe’s search data sharing mandate puts users’ privacy at risk |  (Google Research) | [blog](https://research.google/blog/why-europes-search-data-sharing-mandate-puts-users-privacy-at-risk/) | – | From google research; same-day lab release (score 0.40). |

## 8. Trend Radar

- **Emerging keyphrases:** energy management, charging, electric vehicle, detection, learning-based, network, smart, generative, integration, system, integrated, review
- **Architectures today:** reinforcement learning (3), foundation model (2), llm agent (1), transformer (1), multimodal transformer (1), federated learning (1), temporal graph network (1)
- **Threat models today:** intrusion (2), adversarial examples (1), privacy inference (1)
- **Datasets mentioned:** SPC (1), N-BaIoT (1), COCO-format (1)
- **Cluster** (26 papers): energy management, charging, electric vehicle, detection, learning-based, network
- **Cluster** (3 papers): proof
- **Stated limitations / future-work hooks:**
  - *SML: improving colorectal polyp detection accuracy via multi-scale annotations*: "Although the medical domain provides a strong validation of its effectiveness, the proposed method remains broadly applicable to other visual domains such as agriculture, autonomous driving, and industrial inspection, wh"
  - *Three-dimensional perovskite integration for monolithic vertically stacked optoe*: "Yet, such integration has remained limited by the lack of fabrication approaches that support multilayer patterning and reliable vertical interconnects to read-out electronics."
  - *DynEST: Dynamic and Scalable Construction of Edge-Independent Spanning Trees*: "Classical methods based on Even-Tarjan st -numbering [ 11 ] and the Itai-Rodeh construction [ 18 ] efficiently generate ESTs for static graphs but require costly reconstruction when graph topology changes frequently."
  - *DynEST: Dynamic and Scalable Construction of Edge-Independent Spanning Trees*: "These results show that DynEST substantially reduces redundant computation while preserving both routing quality and scalability for large-scale evolving graphs."
- **Ranked cross-domain gaps:**
  - foundation model × EV charging-load forecasting & grid resilience: score 4.264 (2 arch papers, 7 domain papers, 0 at the intersection)
  - foundation model × V2X / cyber-physical security: score 4.141 (2 arch papers, 5 domain papers, 0 at the intersection)
  - foundation model × Predictive energy & emissions modeling: score 4.07 (2 arch papers, 4 domain papers, 0 at the intersection)
  - foundation model × Smart & sustainable transportation: score 3.99 (2 arch papers, 3 domain papers, 0 at the intersection)
  - multimodal transformer × EV charging-load forecasting & grid resilience: score 3.877 (1 arch papers, 7 domain papers, 0 at the intersection)

## 9. Copy-Paste LaTeX Publication Outline

```latex
\documentclass[journal]{IEEEtran}
\usepackage{amsmath,amssymb,booktabs,graphicx,algorithm,algpseudocode,hyperref}
\title{VOLTSCAN: Attack-Aware Foundation-Model Forecasting with Agentic Triage for EV Charging Load under Network Intrusions}
\author{Author Names\thanks{Affiliations.}}
\begin{document}
\maketitle
\begin{abstract}
Public charging demand is bursty, spatially coupled through the road network, and increasingly sets the peak on distribution feeders. Operators need multi-horizon forecasts that stay usable when telemetry is missing or manipulated. Recent foundation model work is aimed at language and generic benchmarks, not at the station-level charging demand under attack. Today's crawl surfaced "PanicleDiff: A Diffusion Cross-Attention-Guided rice panicle segmentation framework based on foundation models", which shows the foundation model family moving fast. Of the 33 new papers we screened, none pairs foundation models with EV charging load. We propose VOLTSCAN. It couples a pretrained time-series foundation model with lightweight adapters, which reuses a model pretrained on billions of time points and adapts it with a few thousand parameters, with a tool-using LLM agent for operator triage that calls forecasting and detection tools, then explains its decision trace to an operator. A residual-consistency head flags nodes whose readings stop agreeing with their graph neighbours, so the forecaster can down-weight them online. Training mixes clean data with intrusion and adversarial examples perturbations drawn from an explicit threat model. The protocol uses ACN-Data (Caltech Adaptive Charging Network) and UrbanEV (Shenzhen, 1,682 stations), compares against Chronos, TimesFM and Moirai (uni2ts), and reports MAE / RMSE / MAPE at 15-min, 1-h, 24-h horizons together with detection latency (ms). If the hypothesis holds, operators get one model that forecasts and screens its own inputs. Short version: fewer silent failures. Code, attack scripts and splits will be public.
\end{abstract}
\begin{IEEEkeywords}
foundation model, llm agent, EV charging load, intrusion, robust forecasting, anomaly detection
\end{IEEEkeywords}

\section{Introduction}
% Motivation: EV charging-load forecasting \& grid resilience; gap: foundation model x EV charging-load forecasting \& grid resilience under attack.
% Contributions (3 bullets): model, trust head + threat model, open benchmark protocol.
Recent work \cite{pham2027optimal,lei2026multi,chen2026learning,john2026phase,mezouari2027integration} ...

\section{Related Work}
\subsection{Foundation Model for Forecasting}
\subsection{Attacks and Defenses in V2X / cyber-physical security}

\section{Problem Formulation}
\begin{align}
  G_t = (\mathcal{V}, \mathcal{E}_t, \mathbf{A}_t)\ \text{dynamic graph of } N=|\mathcal{V}| \text{ nodes (stations / vehicles / sensors)} \\
  \mathbf{X}_{t-L+1:t} \in \mathbb{R}^{N \times L \times F}\ \text{observed history},\ \mathbf{Y}_{t+1:t+H} \in \mathbb{R}^{N \times H}\ \text{targets} \\
  \tilde{\mathbf{X}} = \mathbf{X} + \boldsymbol{\delta},\ \|\boldsymbol{\delta}\|_{p} \le \epsilon,\ \boldsymbol{\delta} \in \Delta_{\text{threat}}\ \text{(adversarial manipulation)} \\
  f_\theta = h_\phi \circ g_\psi\ \text{with temporal encoder } g_\psi \text{ and graph mixer } h_\phi;\ s_\omega(\tilde{\mathbf{X}}) \in [0,1]^N\ \text{trust scores} \\
  \min_\theta \ \mathbb{E}_{(\mathbf{X},\mathbf{Y})}\Big[\max_{\boldsymbol{\delta}\in\Delta}\ \ell\big(f_\theta(\tilde{\mathbf{X}} \odot s_\omega),\mathbf{Y}\big)\Big] + \lambda\, \mathcal{L}_{\text{detect}}(s_\omega) \\
\end{align}

\section{Method: VOLTSCAN}
\begin{algorithm}[t]
\caption{VOLTSCAN training loop}
\begin{algorithmic}[1]
  \State Ingest: windowed telemetry (station-level charging demand) + road/feeder graph snapshot G\_t.
  \State Temporal encoder: pretrained time-series foundation model with lightweight adapters per node (reuses a model pretrained on billions of time points and adapts it with a few thousand parameters).
  \State Spatial mixer: tool-using LLM agent for operator triage (calls forecasting and detection tools, then explains its decision trace to an operator).
  \State Trust head: residual-consistency scorer s\_\omega comparing each node with its graph neighbours and its own forecast residual.
  \State Gated forecast: down-weight low-trust inputs; output multi-horizon quantiles.
  \State Adversarial curriculum: inner maximisation over intrusion, adversarial examples with budget \epsilon ramp.
  \State Operator report: forecast, flagged nodes, and an attribution trace per alert.
\end{algorithmic}
\end{algorithm}

\section{Experimental Setup}
% Datasets: ACN-Data (Caltech Adaptive Charging Network); UrbanEV (Shenzhen, 1,682 stations); Open Power System Data - time series; pandapower (feeder simulation); VeReMi / VeReMi Extension
% Baselines: Chronos; TimesFM; Moirai (uni2ts); Time-Series-Library; ART
% Metrics: MAE / RMSE / MAPE at 15-min, 1-h, 24-h horizons; CRPS for probabilistic forecasts; peak-hour error; feeder overload hours avoided (simulated); detection latency (ms)

\begin{table}[t]
\centering
\caption{Closest prior work vs.\ VOLTSCAN}
\begin{tabular}{p{2.6cm}p{2.6cm}p{2.6cm}}
\toprule
Prior work & What it does & Our difference \\
\midrule
    Investigation of generative artificial intelligence for sust (2025) & The increasing demand for sustainable energy solutions has driven the transition from trad & adds llm agent, adversarial examples; joint TSFM+Agent forecasting with an online trust he \\
    A comprehensive review on AIoT applications for intelligent  (2025) & As a prompt solution to air pollution, global warming, and fossil fuel shortages, electric & adds foundation model, llm agent, adversarial examples; joint TSFM+Agent forecasting with  \\
    Artificial Intelligence in the Energy Sector: A Review of Co (2026) & Artificial intelligence (AI) is increasingly being applied across the energy sector to sup & adds llm agent, adversarial examples; joint TSFM+Agent forecasting with an online trust he \\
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
@article{pham2027optimal,
  title = {{Optimal siting of electric vehicle charging stations in distribution network considering charging station owner decision index using elk herd optimizer}},
  author = {L. Pham and T. Nguyen and V. A. Nguyen and Q. Nguyen and Chi Trung Truong},
  year = {2027},
  journal = {Next Energy},
  doi = {10.1016/j.nxener.2026.101280},
  url = {https://www.semanticscholar.org/paper/b5cc25e65e4b9c9c63a63bbe45a5f06b685fff93}
}

@article{lei2026multi,
  title = {{Multi-agent reinforcement learning-based integrated consumption minimization strategy for cooperative control of eco-driving and energy management}},
  author = {Nuo Lei and Hao Zhang and Hanchen Deng and Xu Zhou and Bingbing Li and Boli Chen},
  year = {2026},
  journal = {Energy},
  doi = {10.1016/j.energy.2026.143469},
  url = {https://doi.org/10.1016/j.energy.2026.143469}
}

@article{chen2026learning,
  title = {{Learning-based tracking perimeter control for two-region macroscopic traffic dynamics}},
  author = {Can Chen and Yunping Huang and Hongwei Zhang and Shimin Wang and Martin Guay and Shu‐Chien Hsu and Renxin Zhong},
  year = {2026},
  journal = {Transportmetrica B: Transport Dynamics},
  doi = {10.1080/21680566.2026.2777473},
  url = {https://doi.org/10.1080/21680566.2026.2777473}
}

@article{john2026phase,
  title = {{A two-phase adversarially robust learning-based tracking in non-zero sum dynamical games}},
  author = {Varkey M. John and Kyriakos G. Vamvoudakis},
  year = {2026},
  journal = {Automatica},
  doi = {10.1016/j.automatica.2026.113410},
  url = {https://doi.org/10.1016/j.automatica.2026.113410}
}

@article{mezouari2027integration,
  title = {{Integration of Grid-to-Vehicle, Vehicle-to-Grid, and Vehicle-for-Grid charging in smart grids: A review with insights for Morocco}},
  author = {Mohamed Mezouari and Ahmed Gaga and Elmostafa Atify and Insafe Nour and Meriem Megrini},
  year = {2027},
  journal = {Journal of Energy Storage},
  doi = {10.1016/j.est.2026.126318},
  url = {https://www.semanticscholar.org/paper/c79876f8ebc6e91a218a60029417aeec55c41a06}
}

@article{chandra2027demand,
  title = {{Demand-responsive energy management system for a standalone photovoltaic-integrated battery energy storage system for electric vehicle charging stations}},
  author = {Agrima Chandra and P. Gaur and Anuradha Tomar},
  year = {2027},
  journal = {Journal of Energy Storage},
  doi = {10.1016/j.est.2026.126302},
  url = {https://www.semanticscholar.org/paper/d72703ac77236e4b9463a844261d44fedb723cf8}
}

@article{madishetti2026hybrid,
  title = {{HYBRID TRANSFORMER–REINFORCEMENT LEARNING ARCHITECTURE FOR INTELLIGENT FUNCTION SCHEDULING IN SERVERLESS COMPUTING}},
  author = {Srikanth Madishetti and Venkata Ramireddy Koteru and Veera Venkata Sunil Kumar Seelam and Krishna Vamsi Koppula},
  year = {2026},
  journal = {International Journal of Science and Research Archive},
  doi = {10.30574/ijsra.2026.21.3.2140},
  url = {https://doi.org/10.30574/ijsra.2026.21.3.2140}
}

@article{absar2027interpretable,
  title = {{An Interpretable AI Framework for Smart Meter Energy Theft Detection with Real-Time Dashboard}},
  author = {Muhamad Absar},
  year = {2027},
  journal = {Engineering Headway},
  doi = {10.4028/p-ldc8h9},
  url = {https://www.semanticscholar.org/paper/6dbca42380a2e7d93aa89095dfe062b82ad57c9c}
}

@article{alsenani2027catching,
  title = {{Catching attacks that do not matter: Detection accuracy versus operational harm in smart grid energy management: A structured review and an experimental test}},
  author = {Theyab R. Alsenani and Sulman Shahzad},
  year = {2027},
  journal = {Applied Energy},
  doi = {10.1016/j.apenergy.2026.129484},
  url = {https://www.semanticscholar.org/paper/bb9577aa1c8c26cb4a99e2b8d73191a238b358c8}
}

@article{lu2027dual,
  title = {{A dual-perspective framework for diagnosing the equity of electric vehicle charging infrastructure access in high-density cities}},
  author = {Xu-Teng Lu and Henry J. X. Liu and M. Sing},
  year = {2027},
  journal = {Transportation Research Part A: Policy and Practice},
  doi = {10.1016/j.tra.2026.105407},
  url = {https://www.semanticscholar.org/paper/879bd615953ce62180d449aed099772f8dd37a5f}
}

@article{vuppanapalli2026automated,
  title = {{Automated synthesis of work–heat‐integrated distillation systems using Bayesian optimization}},
  author = {Chaitanya Vuppanapalli and Dominic C.Y. Foo},
  year = {2026},
  journal = {AIChE Journal},
  doi = {10.1002/aic.70795},
  url = {https://doi.org/10.1002/aic.70795}
}

@misc{anon2026europe,
  title = {{Why Europe’s search data sharing mandate puts users’ privacy at risk}},
  author = {Anonymous},
  year = {2026},
  howpublished = {Google Research blog},
  url = {https://research.google/blog/why-europes-search-data-sharing-mandate-puts-users-privacy-at-risk/}
}

@article{sun2025investigation,
  title = {{Investigation of generative artificial intelligence for sustainable smart grids}},
  author = {Xijuan Sun},
  year = {2025},
  journal = {eScholarship@McGill (McGill)},
  doi = {10.82308/3215},
  url = {https://escholarship.mcgill.ca/concern/theses/7m01bs28s}
}

@article{tightiz2025comprehensive,
  title = {{A comprehensive review on AIoT applications for intelligent EV charging/discharging ecosystem}},
  author = {Lilia Tightiz and Lien Minh Dang and Joon Yoo and Sanjeevikumar Padmanaban},
  year = {2025},
  journal = {Energy Conversion and Management: X},
  doi = {10.1016/j.ecmx.2025.101088},
  url = {https://doi.org/10.1016/j.ecmx.2025.101088}
}

@article{ghimire2026artificial,
  title = {{Artificial Intelligence in the Energy Sector: A Review of Common Applications}},
  author = {Bibek Ghimire},
  year = {2026},
  journal = {Zenodo (CERN European Organization for Nuclear Research)},
  doi = {10.5281/zenodo.22995420},
  url = {https://doi.org/10.5281/zenodo.22995420}
}
```

---
Machine-readable handoff: [`state/latest_plan.json`](https://raw.githubusercontent.com/faysalchowdhoury/scholar-radar/main/state/latest_plan.json). Figures/tables → `scholar-viz`; prose refinement → `scholar-humanize`.
