# Scholar Radar Daily Brief: 2026-12-24

> 237 new works screened (openalex: 196, arxiv: 200, semantic_scholar: 100, crossref: 50, rss: 14). Profile: *ML for Smart & Sustainable Transportation and Grid-Interactive Cyber-Physical Systems*. Gap selected: **multimodal transformer × EV charging-load forecasting & grid resilience** (gap score 5.7).

## 1. Working Title & Target Venues

**TRACE-EV: Attack-Aware Multimodal Forecasting with Language-Model Context for EV Charging Load under Data Poisoning and Backdoors**

Target venues: IEEE Transactions on Smart Grid, IEEE T-ITS, Applied Energy, Nature Energy, IEEE S&P, ACM CCS

## 2. Structured Abstract Draft

- **Background.** Public charging demand is bursty, spatially coupled through the road network, and increasingly sets the peak on distribution feeders. Operators need multi-horizon forecasts that stay usable when telemetry is missing or manipulated.
- **Gap.** Recent multimodal transformer work is aimed at language and generic benchmarks, not at the station-level charging demand under attack. Today's crawl surfaced "BikeZ-ETH: Multi-modal trajectory data and empirical analysis of urban traffic flow properties" (ETH Zurich), which shows the multimodal transformer family moving fast. Of the 237 new papers we screened, none pairs multimodal transformers with EV charging load.
- **Method.** We propose TRACE-EV. It couples a multimodal transformer fusing telemetry, maps and text, which aligns time series, road-graph tokens and operator notes in one attention space, with an LLM-conditioned forecaster that conditions numeric forecasts on retrieved event descriptions. A residual-consistency head flags nodes whose readings stop agreeing with their graph neighbours, so the forecaster can down-weight them online. Training mixes clean data with data poisoning / backdoor and privacy inference perturbations drawn from an explicit threat model.
- **Evaluation.** The protocol uses ACN-Data (Caltech Adaptive Charging Network) and UrbanEV (Shenzhen, 1,682 stations), compares against iTransformer, Time-Series-Library and Chronos, and reports MAE / RMSE / MAPE at 15-min, 1-h, 24-h horizons together with detection latency (ms).
- **Contribution.** If the hypothesis holds, operators get one model that forecasts and screens its own inputs. Short version: fewer silent failures. Code, attack scripts and splits will be public.

**Full paragraph:**

Public charging demand is bursty, spatially coupled through the road network, and increasingly sets the peak on distribution feeders. Operators need multi-horizon forecasts that stay usable when telemetry is missing or manipulated. Recent multimodal transformer work is aimed at language and generic benchmarks, not at the station-level charging demand under attack. Today's crawl surfaced "BikeZ-ETH: Multi-modal trajectory data and empirical analysis of urban traffic flow properties" (ETH Zurich), which shows the multimodal transformer family moving fast. Of the 237 new papers we screened, none pairs multimodal transformers with EV charging load. We propose TRACE-EV. It couples a multimodal transformer fusing telemetry, maps and text, which aligns time series, road-graph tokens and operator notes in one attention space, with an LLM-conditioned forecaster that conditions numeric forecasts on retrieved event descriptions. A residual-consistency head flags nodes whose readings stop agreeing with their graph neighbours, so the forecaster can down-weight them online. Training mixes clean data with data poisoning / backdoor and privacy inference perturbations drawn from an explicit threat model. The protocol uses ACN-Data (Caltech Adaptive Charging Network) and UrbanEV (Shenzhen, 1,682 stations), compares against iTransformer, Time-Series-Library and Chronos, and reports MAE / RMSE / MAPE at 15-min, 1-h, 24-h horizons together with detection latency (ms). If the hypothesis holds, operators get one model that forecasts and screens its own inputs. Short version: fewer silent failures. Code, attack scripts and splits will be public.

*Keywords:* multimodal transformer, large language model, EV charging load, data poisoning, robust forecasting, anomaly detection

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
2. Temporal encoder: multimodal transformer fusing telemetry, maps and text per node (aligns time series, road-graph tokens and operator notes in one attention space).
3. Spatial mixer: LLM-conditioned forecaster (conditions numeric forecasts on retrieved event descriptions).
4. Trust head: residual-consistency scorer $s_\omega$ comparing each node with its graph neighbours and its own forecast residual.
5. Gated forecast: down-weight low-trust inputs; output multi-horizon quantiles.
6. Adversarial curriculum: inner maximisation over data poisoning / backdoor, privacy inference with budget $\epsilon$ ramp.
7. Operator report: forecast, flagged nodes, and an attribution trace per alert.

```text
telemetry + G_t ──► temporal encoder ──► spatial mixer ──► trust head ──► gated quantile forecast
                          ▲                                   │
                          └──── adversarial curriculum ◄──────┘ (inner max over threat set Δ)
```

## 5. Novelty Differentiation Table

Reverse-literature check (live, query: `multimodal transformer large language model EV charging load data poisoning robust forecasting anomaly detection`, 15 candidates). Minimum novelty distance: **0.94** → clear.

| # | Closest Prior Work | What It Does | Stated Gap | Our Proposed Method | Novelty Distance |
|---|---|---|---|---|---|
| 1 | [Models for Forecasting Electric Vehicle Charging Demand—A Review](https://doi.org/10.3390/en19215219) (2026) | The rapid expansion of electric vehicles (EVs) introduces highly dynamic, unpredictable load profiles that threaten power grid stability and complicate operation across distribution systems and battery swapping faciliti… | No stated limitation; method uses large language model | adds multimodal transformer, data poisoning / backdoor, privacy inference; joint MMT+LLM forecasting with an online trust head trained against an explicit threat model | 0.94 |
| 2 | [Mind the Intention: Task-Aware Backdoor Attacks for Forecast-Driven Distribution Network O](https://arxiv.org/abs/2606.21846) (2026) | Accurate distributed energy resources (DERs) forecasting is critical for downstream optimal operations | No stated limitation; method uses a conventional pipeline | adds large language model, multimodal transformer, privacy inference; joint MMT+LLM forecasting with an online trust head trained against an explicit threat model | 0.959 |
| 3 | [Federated Learning at the Edge for Smart City Sensing Systems](https://spectrum.library.concordia.ca/id/eprint/996478/1/Abdel%20Sater_PhD_S2026.pdf) (2025) | The proliferation of Internet of Things sensors in smart buildings and Internet of Vehicles networks generates privacy-sensitive time series data at unprecedented scales, posing significant challenges for traditional le… | No stated limitation; method uses federated learning, large language model | adds multimodal transformer, data poisoning / backdoor, privacy inference; joint MMT+LLM forecasting with an online trust head trained against an explicit threat model | 0.966 |

## 6. Datasets, Baselines, Metrics & Ablation Matrix

**Open datasets / simulators**

- [ACN-Data (Caltech Adaptive Charging Network)](https://ev.caltech.edu/dataset): session-level charging records
- [UrbanEV (Shenzhen, 1,682 stations)](https://github.com/IntelligentSystemsLab/UrbanEV): city-scale occupancy/volume time series
- [Open Power System Data - time series](https://data.open-power-system-data.org/time_series/): system load & renewables for grid coupling
- [pandapower (feeder simulation)](https://github.com/e2nIEE/pandapower): distribution-grid impact studies
- [VeReMi / VeReMi Extension](https://veremi-dataset.github.io/): V2X misbehavior (position/speed falsification, Sybil, DoS)

**Open-source baselines**

- [iTransformer](https://github.com/thuml/iTransformer)
- [Time-Series-Library](https://github.com/thuml/Time-Series-Library)
- [Chronos](https://github.com/amazon-science/chronos-forecasting)

**Metrics:** MAE / RMSE / MAPE at 15-min, 1-h, 24-h horizons; CRPS for probabilistic forecasts; peak-hour error; feeder overload hours avoided (simulated); detection latency (ms)

| Variant | Temporal encoder | Spatial mixer | Trust head | Adversarial curriculum |
|---|---|---|---|---|
| Full model | ✓ | ✓ | ✓ | ✓ |
| - trust head | ✓ | ✓ | ✗ | ✓ |
| - adversarial curriculum | ✓ | ✓ | ✓ | ✗ |
| - LLM spatial mixer | ✓ | ✗ | ✓ | ✓ |
| MMT → Transformer encoder | ✗ | ✓ | ✓ | ✓ |

## 7. Today's Top Crawled Papers & Lab Releases

| # | Title | Authors & Lab/University | DOI / arXiv / Blog URL | Code | Why It Matters |
|---|---|---|---|---|---|
| 1 | BikeZ-ETH: Multi-modal trajectory data and empirical analysis of urban traffic flow properties | Shaimaa K. El-Baklish, Ying-Chuan Ni, Thomas Ramseier et al. (ETH Zurich) | [doi:10.21203/rs.3.rs-12019324/v1](https://doi.org/10.21203/rs.3.rs-12019324/v1) | – | From eth zurich; uses multimodal transformer; touches smart & sustainable transportation (score 0.56). |
| 2 | CooperTrace: Cooperative Multi-Modal End-to-End Motion Prediction via V2X Communication | Bo Wu, Dylan Wong, Jerry Zheng Li et al. (Georgia Tech) | [doi:10.48550/arxiv.2612.37560](https://arxiv.org/abs/2612.37560) | – | From georgia tech; uses llm agent, multimodal transformer; touches v2x / cyber-physical security (score 0.54). |
| 3 | Verifiable Disclosure Necessity for Tool-Using Agents via Zero-Knowledge Proofs | Mohammad M Maheri, Alberto Centelles, Hamed Haddadi et al. (University of Oxford) | [arXiv:2612.38128](https://arxiv.org/abs/2612.38128) | – | From university of oxford; uses large language model; touches v2x / cyber-physical security; threat model: data poisoning / backdoor (score 0.52). |
| 4 | KnowDiff: Knowledge-regulated dual-stream diffusion for robust battery prognostics | Zhengyi Kwan, Weidong Zhang, Aik Beng Ng et al. (NVIDIA) | [doi:10.1016/j.energy.2026.143547](https://doi.org/10.1016/j.energy.2026.143547) | – | From nvidia; touches predictive energy & emissions modeling (score 0.49). |
| 5 | Acoustic Emission to Provide Early Warning Detection of Lithium-Ion Battery Thermal Runaway | Arthur Fordham, Inez Kesuma, Thomas R. Dore et al. (University of Oxford) | [doi:10.1149/1945-7111/aed2e6](https://doi.org/10.1149/1945-7111/aed2e6) | – | From university of oxford; touches predictive energy & emissions modeling (score 0.49). |
| 6 | Cross-Scenario Power System Trajectory Prediction With Hierarchical Neural Structured Differential Equations | Weicheng Liu, Di Liu, Zhanhe Li et al. | [arXiv:2612.38551](https://arxiv.org/abs/2612.38551) | – | Uses graph neural network; touches ev charging-load forecasting & grid resilience (score 0.48). |
| 7 | EgoUniVerse: Unified Egocentric World Modeling via Video-Like Embodied Representations | Kyungwon Cho, Byungjun Kim, Shengze Wang et al. (NVIDIA) | [doi:10.48550/arxiv.2612.37754](https://arxiv.org/abs/2612.37754) | – | From nvidia; uses transformer; touches smart & sustainable transportation (score 0.48). |
| 8 | When Geographic Priors Become Bias: Causal Steering in Remote-Sensing VLMs | Roie Kazoom, George Leifman, Genady Beryozkin (Google Research) | [doi:10.48550/arxiv.2612.36839](https://arxiv.org/abs/2612.36839) | – | From google research; uses large language model, multimodal transformer; touches smart & sustainable transportation (score 0.47). |
| 9 | Show Me the Maths: How Calliope Makes Energy System Models Transparent and Understandable | Bryn Pickering, Ivan Ruiz Manuel, Antonio De Padova et al. (University of Cambridge) | [arXiv:2612.38533](https://arxiv.org/abs/2612.38533) | – | From university of cambridge; uses large language model; touches predictive energy & emissions modeling (score 0.46). |
| 10 | Agent-Guided Reinforcement Learning for Robot Policy Improvement | Weijun Dong, Carl Qi, Mingyuan Zhang et al. (University of Washington) | [arXiv:2612.38679](https://arxiv.org/abs/2612.38679) | – | From university of washington; uses foundation model, reinforcement learning; touches smart & sustainable transportation (score 0.46). |
| 11 | S3C2 Summit 2026-02: Industry Secure Supply Chain Summit | Ranindya Paramitha, Michel Cukier, William Enck et al. (Carnegie Mellon University) | [doi:10.48550/arxiv.2612.37007](https://arxiv.org/abs/2612.37007) | – | From carnegie mellon university; uses large language model; touches v2x / cyber-physical security (score 0.45). |
| 12 | Fast Machine Learning for Science: A Roadmap | Javier Duarte, Ryan Kastner, Thea Aarrestad et al. (NVIDIA, MIT) | [doi:10.48550/arxiv.2612.37467](https://arxiv.org/abs/2612.37467) | – | From nvidia, mit; uses foundation model (score 0.44). |

## 8. Trend Radar

- **Emerging keyphrases:** learning, language, training, agents, data, accuracy, reasoning, policy, points, control, time, benchmark
- **Architectures today:** large language model (79), llm agent (28), multimodal transformer (21), reinforcement learning (20), transformer (11), foundation model (10), retrieval-augmented generation (6), diffusion model (3)
- **Threat models today:** data poisoning / backdoor (4), privacy inference (2), intrusion (2), adversarial examples (1), prompt injection / jailbreak (1)
- **Datasets mentioned:** BikeZ-ETH (1), Japanese (1), TiB (1), Euler (1), Burmese NER (1), BioASQ 13b (1)
- **Cluster** (233 papers): learning, language, training, agents, data, accuracy
- **Stated limitations / future-work hooks:**
  - *Agent-Guided Reinforcement Learning for Robot Policy Improvement*: "Reinforcement learning (RL) over generalist robot policies is a promising path to advance robotic manipulation, but it is bottlenecked by low sample efficiency: the RL learner must discover how to correct its own subopti"
  - *Agent-Guided Reinforcement Learning for Robot Policy Improvement*: "Meanwhile, modern foundation models can provide rich priors over both successful behaviors and counterfactual actions, supplying exactly the knowledge that the RL algorithm itself lacks."
  - *Reversal Blocking: Which Steps Must Stay in a Transformer's Chain of Thought?*: "In the non-looped Transformers we inspect, most exact arithmetic emerges only in the final quarter of layers; in the two looped Transformers we analyze, it either completes after all loops end or fails to enter a reusabl"
  - *With Secret Steps, Thou Walkest: Privacy-Aware Continual Gait Recognition with T*: "Moreover, under four different adversarial scenarios with increasing levels of access, membership inference performance remains close to chance when the attacker lacks the task-specific components or possesses those of a"
- **Ranked cross-domain gaps:**
  - multimodal transformer × EV charging-load forecasting & grid resilience: score 5.7 (21 arch papers, 16 domain papers, 0 at the intersection)
  - foundation model × EV charging-load forecasting & grid resilience: score 5.7 (10 arch papers, 16 domain papers, 0 at the intersection)
  - foundation model × V2X / cyber-physical security: score 5.7 (10 arch papers, 16 domain papers, 0 at the intersection)
  - foundation model × Predictive energy & emissions modeling: score 5.349 (10 arch papers, 8 domain papers, 0 at the intersection)
  - state space model × Smart & sustainable transportation: score 5.216 (2 arch papers, 36 domain papers, 0 at the intersection)

## 9. Copy-Paste LaTeX Publication Outline

```latex
\documentclass[journal]{IEEEtran}
\usepackage{amsmath,amssymb,booktabs,graphicx,algorithm,algpseudocode,hyperref}
\title{TRACE-EV: Attack-Aware Multimodal Forecasting with Language-Model Context for EV Charging Load under Data Poisoning and Backdoors}
\author{Author Names\thanks{Affiliations.}}
\begin{document}
\maketitle
\begin{abstract}
Public charging demand is bursty, spatially coupled through the road network, and increasingly sets the peak on distribution feeders. Operators need multi-horizon forecasts that stay usable when telemetry is missing or manipulated. Recent multimodal transformer work is aimed at language and generic benchmarks, not at the station-level charging demand under attack. Today's crawl surfaced "BikeZ-ETH: Multi-modal trajectory data and empirical analysis of urban traffic flow properties" (ETH Zurich), which shows the multimodal transformer family moving fast. Of the 237 new papers we screened, none pairs multimodal transformers with EV charging load. We propose TRACE-EV. It couples a multimodal transformer fusing telemetry, maps and text, which aligns time series, road-graph tokens and operator notes in one attention space, with an LLM-conditioned forecaster that conditions numeric forecasts on retrieved event descriptions. A residual-consistency head flags nodes whose readings stop agreeing with their graph neighbours, so the forecaster can down-weight them online. Training mixes clean data with data poisoning / backdoor and privacy inference perturbations drawn from an explicit threat model. The protocol uses ACN-Data (Caltech Adaptive Charging Network) and UrbanEV (Shenzhen, 1,682 stations), compares against iTransformer, Time-Series-Library and Chronos, and reports MAE / RMSE / MAPE at 15-min, 1-h, 24-h horizons together with detection latency (ms). If the hypothesis holds, operators get one model that forecasts and screens its own inputs. Short version: fewer silent failures. Code, attack scripts and splits will be public.
\end{abstract}
\begin{IEEEkeywords}
multimodal transformer, large language model, EV charging load, data poisoning, robust forecasting, anomaly detection
\end{IEEEkeywords}

\section{Introduction}
% Motivation: EV charging-load forecasting \& grid resilience; gap: multimodal transformer x EV charging-load forecasting \& grid resilience under attack.
% Contributions (3 bullets): model, trust head + threat model, open benchmark protocol.
Recent work \cite{elbaklish2026bikez,wu2026coopertrace,maheri2026verifiable,kwan2026knowdiff,fordham2026acoustic} ...

\section{Related Work}
\subsection{Multimodal Transformer for Forecasting}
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
  \State Temporal encoder: multimodal transformer fusing telemetry, maps and text per node (aligns time series, road-graph tokens and operator notes in one attention space).
  \State Spatial mixer: LLM-conditioned forecaster (conditions numeric forecasts on retrieved event descriptions).
  \State Trust head: residual-consistency scorer s\_\omega comparing each node with its graph neighbours and its own forecast residual.
  \State Gated forecast: down-weight low-trust inputs; output multi-horizon quantiles.
  \State Adversarial curriculum: inner maximisation over data poisoning / backdoor, privacy inference with budget \epsilon ramp.
  \State Operator report: forecast, flagged nodes, and an attribution trace per alert.
\end{algorithmic}
\end{algorithm}

\section{Experimental Setup}
% Datasets: ACN-Data (Caltech Adaptive Charging Network); UrbanEV (Shenzhen, 1,682 stations); Open Power System Data - time series; pandapower (feeder simulation); VeReMi / VeReMi Extension
% Baselines: iTransformer; Time-Series-Library; Chronos
% Metrics: MAE / RMSE / MAPE at 15-min, 1-h, 24-h horizons; CRPS for probabilistic forecasts; peak-hour error; feeder overload hours avoided (simulated); detection latency (ms)

\begin{table}[t]
\centering
\caption{Closest prior work vs.\ TRACE-EV}
\begin{tabular}{p{2.6cm}p{2.6cm}p{2.6cm}}
\toprule
Prior work & What it does & Our difference \\
\midrule
    Models for Forecasting Electric Vehicle Charging Demand—A Re (2026) & The rapid expansion of electric vehicles (EVs) introduces highly dynamic, unpredictable lo & adds multimodal transformer, data poisoning / backdoor, privacy inference; joint MMT+LLM f \\
    Mind the Intention: Task-Aware Backdoor Attacks for Forecast (2026) & Accurate distributed energy resources (DERs) forecasting is critical for downstream optima & adds large language model, multimodal transformer, privacy inference; joint MMT+LLM foreca \\
    Federated Learning at the Edge for Smart City Sensing System (2025) & The proliferation of Internet of Things sensors in smart buildings and Internet of Vehicle & adds multimodal transformer, data poisoning / backdoor, privacy inference; joint MMT+LLM f \\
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
@article{elbaklish2026bikez,
  title = {{BikeZ-ETH: Multi-modal trajectory data and empirical analysis of urban traffic flow properties}},
  author = {Shaimaa K. El-Baklish and Ying-Chuan Ni and Thomas Ramseier and Kevin Riehl and Anastasios Kouvelas and Michail A. Makridis},
  year = {2026},
  journal = {Research Square},
  doi = {10.21203/rs.3.rs-12019324/v1},
  url = {https://doi.org/10.21203/rs.3.rs-12019324/v1}
}

@misc{wu2026coopertrace,
  title = {{CooperTrace: Cooperative Multi-Modal End-to-End Motion Prediction via V2X Communication}},
  author = {Bo Wu and Dylan Wong and Jerry Zheng Li and Jiachen Li and Hang Qiu},
  year = {2026},
  eprint = {2612.37560},
  archivePrefix = {arXiv},
  howpublished = {arXiv},
  doi = {10.48550/arxiv.2612.37560},
  url = {https://arxiv.org/abs/2612.37560}
}

@misc{maheri2026verifiable,
  title = {{Verifiable Disclosure Necessity for Tool-Using Agents via Zero-Knowledge Proofs}},
  author = {Mohammad M Maheri and Alberto Centelles and Hamed Haddadi and Alex Davidson},
  year = {2026},
  eprint = {2612.38128},
  archivePrefix = {arXiv},
  howpublished = {arXiv},
  url = {https://arxiv.org/abs/2612.38128}
}

@article{kwan2026knowdiff,
  title = {{KnowDiff: Knowledge-regulated dual-stream diffusion for robust battery prognostics}},
  author = {Zhengyi Kwan and Weidong Zhang and Aik Beng Ng and Zhengkui Wang and Simon Chong Wee See},
  year = {2026},
  journal = {Energy},
  doi = {10.1016/j.energy.2026.143547},
  url = {https://doi.org/10.1016/j.energy.2026.143547}
}

@article{fordham2026acoustic,
  title = {{Acoustic Emission to Provide Early Warning Detection of Lithium-Ion Battery Thermal Runaway}},
  author = {Arthur Fordham and Inez Kesuma and Thomas R. Dore and Charlie Kirchner-Burles and Isabel Christine Antony and Xiaoxia Guo and Julia S. Weaving and Mark Buckwell and Jian Peng and Pranay Gandharapu and Joshua H. Cruddos and Lara Rasha and others},
  year = {2026},
  journal = {Journal of The Electrochemical Society},
  doi = {10.1149/1945-7111/aed2e6},
  url = {https://doi.org/10.1149/1945-7111/aed2e6}
}

@misc{liu2026cross,
  title = {{Cross-Scenario Power System Trajectory Prediction With Hierarchical Neural Structured Differential Equations}},
  author = {Weicheng Liu and Di Liu and Zhanhe Li and Mengkai Hu and Chao Lu},
  year = {2026},
  eprint = {2612.38551},
  archivePrefix = {arXiv},
  howpublished = {arXiv eess.SY},
  url = {https://arxiv.org/abs/2612.38551}
}

@misc{cho2026egouniverse,
  title = {{EgoUniVerse: Unified Egocentric World Modeling via Video-Like Embodied Representations}},
  author = {Kyungwon Cho and Byungjun Kim and Shengze Wang and Taeksoo Kim and Hyunsoo Cha and Alex Trevithick and Shalini De Mello and Hanbyul Joo},
  year = {2026},
  eprint = {2612.37754},
  archivePrefix = {arXiv},
  howpublished = {arXiv},
  doi = {10.48550/arxiv.2612.37754},
  url = {https://arxiv.org/abs/2612.37754}
}

@misc{kazoom2026when,
  title = {{When Geographic Priors Become Bias: Causal Steering in Remote-Sensing VLMs}},
  author = {Roie Kazoom and George Leifman and Genady Beryozkin},
  year = {2026},
  eprint = {2612.36839},
  archivePrefix = {arXiv},
  howpublished = {arXiv},
  doi = {10.48550/arxiv.2612.36839},
  url = {https://arxiv.org/abs/2612.36839}
}

@misc{pickering2026show,
  title = {{Show Me the Maths: How Calliope Makes Energy System Models Transparent and Understandable}},
  author = {Bryn Pickering and Ivan Ruiz Manuel and Antonio De Padova and Stefan Pfenninger},
  year = {2026},
  eprint = {2612.38533},
  archivePrefix = {arXiv},
  howpublished = {arXiv},
  url = {https://arxiv.org/abs/2612.38533}
}

@misc{dong2026agent,
  title = {{Agent-Guided Reinforcement Learning for Robot Policy Improvement}},
  author = {Weijun Dong and Carl Qi and Mingyuan Zhang and Manikantan Nambi and Lillian J. Ratliff and Jeroen Vanbaar and Dylan Randle and Jose Augusto Lima Barreiros},
  year = {2026},
  eprint = {2612.38679},
  archivePrefix = {arXiv},
  howpublished = {arXiv},
  url = {https://arxiv.org/abs/2612.38679}
}

@misc{paramitha2026summit,
  title = {{S3C2 Summit 2026-02: Industry Secure Supply Chain Summit}},
  author = {Ranindya Paramitha and Michel Cukier and William Enck and Christian Kästner and Alexandros Kapravelos and Dominik Wermke and Laurie Williams},
  year = {2026},
  eprint = {2612.37007},
  archivePrefix = {arXiv},
  howpublished = {arXiv},
  doi = {10.48550/arxiv.2612.37007},
  url = {https://arxiv.org/abs/2612.37007}
}

@misc{duarte2026fast,
  title = {{Fast Machine Learning for Science: A Roadmap}},
  author = {Javier Duarte and Ryan Kastner and Thea Aarrestad and Gert Cauwenberghs and Yuan-Tang Chou and Philip Harris and Tae Min Hong and Maira Khan and Zepeng Li and Mia Liu and Yue Ma and Benedikt Maier and others},
  year = {2026},
  eprint = {2612.37467},
  archivePrefix = {arXiv},
  howpublished = {arXiv},
  doi = {10.48550/arxiv.2612.37467},
  url = {https://arxiv.org/abs/2612.37467}
}

@article{bielecki2026models,
  title = {{Models for Forecasting Electric Vehicle Charging Demand—A Review}},
  author = {Andrzej Bielecki and Marzena Bielecka and Igor Wojnicki and Przemysław Bielecki},
  year = {2026},
  journal = {Energies},
  doi = {10.3390/en19215219},
  url = {https://doi.org/10.3390/en19215219}
}

@misc{chen2026mind,
  title = {{Mind the Intention: Task-Aware Backdoor Attacks for Forecast-Driven Distribution Network Operations}},
  author = {Yuxuan Chen and Haipeng Xie and Yichi Zhang and Shuo Dai and Zhaohong Bie},
  year = {2026},
  howpublished = {arXiv},
  doi = {10.48550/arxiv.2606.21846},
  url = {https://arxiv.org/abs/2606.21846}
}

@misc{abdelsater2025federated,
  title = {{Federated Learning at the Edge for Smart City Sensing Systems}},
  author = {Raed Abdel-Sater},
  year = {2025},
  howpublished = {Spectrum Research Repository (Concordia University)},
  url = {https://spectrum.library.concordia.ca/id/eprint/996478/1/Abdel%20Sater_PhD_S2026.pdf}
}
```

---
Machine-readable handoff: [`state/latest_plan.json`](https://raw.githubusercontent.com/faysalchowdhoury/scholar-radar/main/state/latest_plan.json). Figures/tables → `scholar-viz`; prose refinement → `scholar-humanize`.
