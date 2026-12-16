# Scholar Radar Daily Brief: 2026-12-16

> 112 new works screened (openalex: 164, arxiv: 200, semantic_scholar: 100, crossref: 50, rss: 29). Profile: *ML for Smart & Sustainable Transportation and Grid-Interactive Cyber-Physical Systems*. Gap selected: **foundation model × EV charging-load forecasting & grid resilience** (gap score 5.495).

## 1. Working Title & Target Venues

**SAFEFLOW: Attack-Aware Foundation-Model Forecasting with Language-Model Context for EV Charging Load under Network Intrusions**

Target venues: IEEE Transactions on Smart Grid, IEEE T-ITS, Applied Energy, Nature Energy, IEEE S&P, ACM CCS

## 2. Structured Abstract Draft

- **Background.** Public charging demand is bursty, spatially coupled through the road network, and increasingly sets the peak on distribution feeders. Operators need multi-horizon forecasts that stay usable when telemetry is missing or manipulated.
- **Gap.** Recent foundation model work is aimed at language and generic benchmarks, not at the station-level charging demand under attack. Today's crawl surfaced "Multimodal foundation models for energy policy: A critical review" (Georgia Tech), which shows the foundation model family moving fast. Of the 112 new papers we screened, none pairs foundation models with EV charging load.
- **Method.** We propose SAFEFLOW. It couples a pretrained time-series foundation model with lightweight adapters, which reuses a model pretrained on billions of time points and adapts it with a few thousand parameters, with an LLM-conditioned forecaster that conditions numeric forecasts on retrieved event descriptions. A residual-consistency head flags nodes whose readings stop agreeing with their graph neighbours, so the forecaster can down-weight them online. Training mixes clean data with intrusion and prompt injection / jailbreak perturbations drawn from an explicit threat model.
- **Evaluation.** The protocol uses ACN-Data (Caltech Adaptive Charging Network) and UrbanEV (Shenzhen, 1,682 stations), compares against Chronos, TimesFM and Moirai (uni2ts), and reports MAE / RMSE / MAPE at 15-min, 1-h, 24-h horizons together with detection latency (ms).
- **Contribution.** If the hypothesis holds, operators get one model that forecasts and screens its own inputs. Short version: fewer silent failures. Code, attack scripts and splits will be public.

**Full paragraph:**

Public charging demand is bursty, spatially coupled through the road network, and increasingly sets the peak on distribution feeders. Operators need multi-horizon forecasts that stay usable when telemetry is missing or manipulated. Recent foundation model work is aimed at language and generic benchmarks, not at the station-level charging demand under attack. Today's crawl surfaced "Multimodal foundation models for energy policy: A critical review" (Georgia Tech), which shows the foundation model family moving fast. Of the 112 new papers we screened, none pairs foundation models with EV charging load. We propose SAFEFLOW. It couples a pretrained time-series foundation model with lightweight adapters, which reuses a model pretrained on billions of time points and adapts it with a few thousand parameters, with an LLM-conditioned forecaster that conditions numeric forecasts on retrieved event descriptions. A residual-consistency head flags nodes whose readings stop agreeing with their graph neighbours, so the forecaster can down-weight them online. Training mixes clean data with intrusion and prompt injection / jailbreak perturbations drawn from an explicit threat model. The protocol uses ACN-Data (Caltech Adaptive Charging Network) and UrbanEV (Shenzhen, 1,682 stations), compares against Chronos, TimesFM and Moirai (uni2ts), and reports MAE / RMSE / MAPE at 15-min, 1-h, 24-h horizons together with detection latency (ms). If the hypothesis holds, operators get one model that forecasts and screens its own inputs. Short version: fewer silent failures. Code, attack scripts and splits will be public.

*Keywords:* foundation model, large language model, EV charging load, intrusion, robust forecasting, anomaly detection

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
3. Spatial mixer: LLM-conditioned forecaster (conditions numeric forecasts on retrieved event descriptions).
4. Trust head: residual-consistency scorer $s_\omega$ comparing each node with its graph neighbours and its own forecast residual.
5. Gated forecast: down-weight low-trust inputs; output multi-horizon quantiles.
6. Adversarial curriculum: inner maximisation over intrusion, prompt injection / jailbreak with budget $\epsilon$ ramp.
7. Operator report: forecast, flagged nodes, and an attribution trace per alert.

```text
telemetry + G_t ──► temporal encoder ──► spatial mixer ──► trust head ──► gated quantile forecast
                          ▲                                   │
                          └──── adversarial curriculum ◄──────┘ (inner max over threat set Δ)
```

## 5. Novelty Differentiation Table

Reverse-literature check (live, query: `foundation model large language model EV charging load intrusion robust forecasting anomaly detection`, 14 candidates). Minimum novelty distance: **0.946** → clear.

| # | Closest Prior Work | What It Does | Stated Gap | Our Proposed Method | Novelty Distance |
|---|---|---|---|---|---|
| 1 | [An Anomaly-Aware, Q-Learning Framework for Real-Time Scheduling in Multi-Station EV Chargi](https://doi.org/10.3390/electronics15112494) (2026) | Electric vehicle (EV) charging networks face major operational challenges, including demand uncertainty, peak-load congestion, and anomalous charging behavior, particularly in multi-station environments | No stated limitation; method uses reinforcement learning | adds foundation model, large language model, prompt injection / jailbreak; joint TSFM+LLM forecasting with an online trust head trained against an explicit threat model | 0.946 |
| 2 | [Review on smart grid load forecasting for smart energy management using machine learning a](https://doi.org/10.1016/j.egyr.2024.09.056) (2024) | This review offers an in-depth examination of Deep Learning (DL) and Machine Learning (ML) techniques for smart grid load forecasting, emphasizing language precision, methodological rigor, and the exploration of novel c… | The methodology section systematically compares these techniques against traditional forecasting methods using performance metrics such as MAPE, RMSE , and MSE , ensuring a comprehensive assessment of their accuracy and… | adds foundation model, large language model, intrusion; joint TSFM+LLM forecasting with an online trust head trained against an explicit threat model | 0.954 |
| 3 | [Adaptive model poisoning detection in federated learning for EV charging networks: a block](https://doi.org/10.1186/s43067-026-00401-6) (2026) | The rapid expansion of electric vehicle charging infrastructure necessitates collaborative machine learning approaches to detect cyber threats across distributed networks while preserving operator privacy | No stated limitation; method uses federated learning | adds foundation model, large language model, prompt injection / jailbreak; joint TSFM+LLM forecasting with an online trust head trained against an explicit threat model | 0.963 |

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

**Metrics:** MAE / RMSE / MAPE at 15-min, 1-h, 24-h horizons; CRPS for probabilistic forecasts; peak-hour error; feeder overload hours avoided (simulated); detection latency (ms)

| Variant | Temporal encoder | Spatial mixer | Trust head | Adversarial curriculum |
|---|---|---|---|---|
| Full model | ✓ | ✓ | ✓ | ✓ |
| - trust head | ✓ | ✓ | ✗ | ✓ |
| - adversarial curriculum | ✓ | ✓ | ✓ | ✗ |
| - LLM spatial mixer | ✓ | ✗ | ✓ | ✓ |
| TSFM → Transformer encoder | ✗ | ✓ | ✓ | ✓ |

## 7. Today's Top Crawled Papers & Lab Releases

| # | Title | Authors & Lab/University | DOI / arXiv / Blog URL | Code | Why It Matters |
|---|---|---|---|---|---|
| 1 | Arc-Flow-Based Cost Propagation in Constraint Programming for Electric Vehicle Charging Scheduling | Daniel Yamín, Willem‐Jan van Hoeve (Carnegie Mellon University) | [doi:10.48550/arxiv.2612.22320](https://arxiv.org/abs/2612.22320) | – | From carnegie mellon university; touches ev charging-load forecasting & grid resilience (score 0.60). |
| 2 | Med-SeNaTra: Content-Adaptive Grouping for Generalizable Medical Image Segmentation | Luca Drole, Emin Sadikhov, Ender Konukoğlu et al. (ETH Zurich) | [doi:10.48550/arxiv.2612.22310](https://arxiv.org/abs/2612.22310) | [GitHub](https://github.com/lucadrole/Med-SeNaTra) | From eth zurich; uses transformer; touches ev charging-load forecasting & grid resilience; code released (score 0.54). |
| 3 | Playing the Long Game: Adversarial Self-Play for Multi-Turn Safety | Mickel Liu, Arman Serikuly Zharmagambetov, Liwei Jiang et al. (University of Washington) | [arXiv:2612.23707](https://arxiv.org/abs/2612.23707) | – | From university of washington; uses large language model, llm agent; touches v2x / cyber-physical security; threat model: prompt injection / jailbreak (score 0.53). |
| 4 | Attention: Demystifying the Foundations of Transformers for Statisticians and Data Scientists | Edric Tam, Barbara Elizabeth Engelhardt (Stanford University) | [arXiv:2612.23450](https://arxiv.org/abs/2612.23450) | – | From stanford university; uses transformer; touches predictive energy & emissions modeling (score 0.49). |
| 5 | Critical Overview of Electrical Power System Characteristics in Nigeria: Performance, Challenges and Modernisation Imper | P. Ogunboyo, E. S. Magi | [doi:10.4028/p-5ljesq](https://www.semanticscholar.org/paper/b6b768f7ad6d018179852dbf8f39fe5ba0a73401) | – | Touches ev charging-load forecasting & grid resilience (score 0.48). |
| 6 | Collective Robot Learning through Shared Motor Experience | Zhekai Duan, Kevin Ziyang Xie, Xiangyu Wen et al. (NVIDIA) | [doi:10.48550/arxiv.2612.22644](https://arxiv.org/abs/2612.22644) | – | From nvidia; uses multimodal transformer, federated learning; touches smart & sustainable transportation (score 0.47). |
| 7 | Risk-aware capacity planning and phase-change-material storage for maintaining reliability at low cost in fully renewabl | Yuanbei F. Fan, Muyan Jiang, Daniel J. Sambor et al. (Stanford University, UC Berkeley) | [doi:10.1017/etr.2026.10023](https://doi.org/10.1017/etr.2026.10023) | – | From stanford university, uc berkeley; touches predictive energy & emissions modeling (score 0.47). |
| 8 | Knowing How Far Is Not Knowing Which Way: Robotics Progress Ranking Model for Test-Time Steering | WenQi WANG, Runze Li, Sergio Arnaud et al. (Google Research, Google DeepMind) | [arXiv:2612.23627](https://arxiv.org/abs/2612.23627) | – | From google research, google deepmind; uses large language model, multimodal transformer; touches smart & sustainable transportation (score 0.47). |
| 9 | Thanks for Failing: Better Test-Time Search from Wrong Attempts | Zirui Wang, Shishir G. Patil, Han Zhang et al. (Meta FAIR, UC Berkeley) | [doi:10.48550/arxiv.2612.21487](https://arxiv.org/abs/2612.21487) | – | From meta fair, uc berkeley; uses large language model, reinforcement learning; touches smart & sustainable transportation (score 0.47). |
| 10 | Multimodal foundation models for energy policy: A critical review | Md Meftahul Ferdaus, Md Rasel Sarkar, Tanmoy Dam et al. (Georgia Tech) | [doi:10.1016/j.rser.2026.117772](https://doi.org/10.1016/j.rser.2026.117772) | – | From georgia tech; uses foundation model, multimodal transformer (score 0.47). |
| 11 | Meteorological data provenance in photovoltaic–battery energy storage electric vehicle charging station planning: Partic | Yosoon Choi, S. Bhakta | [doi:10.1016/j.engappai.2026.116961](https://www.semanticscholar.org/paper/09916db6cd34361b74b0ac692dc6d8e66675a546) | – | Touches ev charging-load forecasting & grid resilience (score 0.46). |
| 12 | SEE-Attn: Simple, Effective, and Efficient Attention for MiniMax-H3 Video Generation | Yunfeng Wu, Liwei Xu, Jun Sun et al. (Carnegie Mellon University) | [doi:10.48550/arxiv.2612.22110](https://arxiv.org/abs/2612.22110) | – | From carnegie mellon university; uses transformer, diffusion model; touches ev charging-load forecasting & grid resilience (score 0.46). |

## 8. Trend Radar

- **Emerging keyphrases:** learning, data, training, agents, visual, video, language, policy, energy, system, accuracy, human
- **Architectures today:** large language model (29), llm agent (18), multimodal transformer (13), transformer (9), reinforcement learning (9), foundation model (6), diffusion model (5), federated learning (2)
- **Threat models today:** intrusion (3), prompt injection / jailbreak (1), privacy inference (1)
- **Datasets mentioned:** EDA (1), Bench2Drive (1), ImPress (1)
- **Cluster** (101 papers): learning, data, training, agents, visual, video
- **Stated limitations / future-work hooks:**
  - *Collective Robot Learning through Shared Motor Experience*: "Deploying generalist vision-language-action (VLA) policies across diverse environments continually generates valuable robot data, from policy rollouts to newly collected demonstrations, yet this experience is largely was"
  - *Risk-aware capacity planning and phase-change-material storage for maintaining r*: "Remote areas often depend on diesel fuel’s costly supply chains for electricity generation."
  - *Thanks for Failing: Better Test-Time Search from Wrong Attempts*: "On the four mathematics benchmarks, it also increases answer diversity, measured by the fraction of unique answers, by 5.9pp; on problems that all three methods fail to solve, this diversity advantage grows to 7.3pp."
  - *PhysAgentGym: Physical-Law Verifiers for Training Small Code-Reasoning Agents*: "However, in domains governed by closed-form physical laws, whether the laws themselves can serve as automatic verifiers remains unclear."
- **Ranked cross-domain gaps:**
  - foundation model × EV charging-load forecasting & grid resilience: score 5.495 (6 arch papers, 11 domain papers, 0 at the intersection)
  - multimodal transformer × EV charging-load forecasting & grid resilience: score 5.495 (13 arch papers, 11 domain papers, 0 at the intersection)
  - foundation model × Smart & sustainable transportation: score 5.4 (6 arch papers, 9 domain papers, 0 at the intersection)
  - foundation model × V2X / cyber-physical security: score 5.235 (6 arch papers, 6 domain papers, 0 at the intersection)
  - multimodal transformer × V2X / cyber-physical security: score 5.235 (13 arch papers, 6 domain papers, 0 at the intersection)

## 9. Copy-Paste LaTeX Publication Outline

```latex
\documentclass[journal]{IEEEtran}
\usepackage{amsmath,amssymb,booktabs,graphicx,algorithm,algpseudocode,hyperref}
\title{SAFEFLOW: Attack-Aware Foundation-Model Forecasting with Language-Model Context for EV Charging Load under Network Intrusions}
\author{Author Names\thanks{Affiliations.}}
\begin{document}
\maketitle
\begin{abstract}
Public charging demand is bursty, spatially coupled through the road network, and increasingly sets the peak on distribution feeders. Operators need multi-horizon forecasts that stay usable when telemetry is missing or manipulated. Recent foundation model work is aimed at language and generic benchmarks, not at the station-level charging demand under attack. Today's crawl surfaced "Multimodal foundation models for energy policy: A critical review" (Georgia Tech), which shows the foundation model family moving fast. Of the 112 new papers we screened, none pairs foundation models with EV charging load. We propose SAFEFLOW. It couples a pretrained time-series foundation model with lightweight adapters, which reuses a model pretrained on billions of time points and adapts it with a few thousand parameters, with an LLM-conditioned forecaster that conditions numeric forecasts on retrieved event descriptions. A residual-consistency head flags nodes whose readings stop agreeing with their graph neighbours, so the forecaster can down-weight them online. Training mixes clean data with intrusion and prompt injection / jailbreak perturbations drawn from an explicit threat model. The protocol uses ACN-Data (Caltech Adaptive Charging Network) and UrbanEV (Shenzhen, 1,682 stations), compares against Chronos, TimesFM and Moirai (uni2ts), and reports MAE / RMSE / MAPE at 15-min, 1-h, 24-h horizons together with detection latency (ms). If the hypothesis holds, operators get one model that forecasts and screens its own inputs. Short version: fewer silent failures. Code, attack scripts and splits will be public.
\end{abstract}
\begin{IEEEkeywords}
foundation model, large language model, EV charging load, intrusion, robust forecasting, anomaly detection
\end{IEEEkeywords}

\section{Introduction}
% Motivation: EV charging-load forecasting \& grid resilience; gap: foundation model x EV charging-load forecasting \& grid resilience under attack.
% Contributions (3 bullets): model, trust head + threat model, open benchmark protocol.
Recent work \cite{yamn2026flow,drole2026senatra,liu2026playing,tam2026attention,ogunboyo2027critical} ...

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

\section{Method: SAFEFLOW}
\begin{algorithm}[t]
\caption{SAFEFLOW training loop}
\begin{algorithmic}[1]
  \State Ingest: windowed telemetry (station-level charging demand) + road/feeder graph snapshot G\_t.
  \State Temporal encoder: pretrained time-series foundation model with lightweight adapters per node (reuses a model pretrained on billions of time points and adapts it with a few thousand parameters).
  \State Spatial mixer: LLM-conditioned forecaster (conditions numeric forecasts on retrieved event descriptions).
  \State Trust head: residual-consistency scorer s\_\omega comparing each node with its graph neighbours and its own forecast residual.
  \State Gated forecast: down-weight low-trust inputs; output multi-horizon quantiles.
  \State Adversarial curriculum: inner maximisation over intrusion, prompt injection / jailbreak with budget \epsilon ramp.
  \State Operator report: forecast, flagged nodes, and an attribution trace per alert.
\end{algorithmic}
\end{algorithm}

\section{Experimental Setup}
% Datasets: ACN-Data (Caltech Adaptive Charging Network); UrbanEV (Shenzhen, 1,682 stations); Open Power System Data - time series; pandapower (feeder simulation); VeReMi / VeReMi Extension
% Baselines: Chronos; TimesFM; Moirai (uni2ts); Time-Series-Library
% Metrics: MAE / RMSE / MAPE at 15-min, 1-h, 24-h horizons; CRPS for probabilistic forecasts; peak-hour error; feeder overload hours avoided (simulated); detection latency (ms)

\begin{table}[t]
\centering
\caption{Closest prior work vs.\ SAFEFLOW}
\begin{tabular}{p{2.6cm}p{2.6cm}p{2.6cm}}
\toprule
Prior work & What it does & Our difference \\
\midrule
    An Anomaly-Aware, Q-Learning Framework for Real-Time Schedul (2026) & Electric vehicle (EV) charging networks face major operational challenges, including deman & adds foundation model, large language model, prompt injection / jailbreak; joint TSFM+LLM  \\
    Review on smart grid load forecasting for smart energy manag (2024) & This review offers an in-depth examination of Deep Learning (DL) and Machine Learning (ML) & adds foundation model, large language model, intrusion; joint TSFM+LLM forecasting with an \\
    Adaptive model poisoning detection in federated learning for (2026) & The rapid expansion of electric vehicle charging infrastructure necessitates collaborative & adds foundation model, large language model, prompt injection / jailbreak; joint TSFM+LLM  \\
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
@misc{yamn2026flow,
  title = {{Arc-Flow-Based Cost Propagation in Constraint Programming for Electric Vehicle Charging Scheduling}},
  author = {Daniel Yamín and Willem‐Jan van Hoeve},
  year = {2026},
  eprint = {2612.22320},
  archivePrefix = {arXiv},
  howpublished = {arXiv},
  doi = {10.48550/arxiv.2612.22320},
  url = {https://arxiv.org/abs/2612.22320}
}

@misc{drole2026senatra,
  title = {{Med-SeNaTra: Content-Adaptive Grouping for Generalizable Medical Image Segmentation}},
  author = {Luca Drole and Emin Sadikhov and Ender Konukoğlu and Ertunç Erdil},
  year = {2026},
  eprint = {2612.22310},
  archivePrefix = {arXiv},
  howpublished = {arXiv},
  doi = {10.48550/arxiv.2612.22310},
  url = {https://arxiv.org/abs/2612.22310}
}

@misc{liu2026playing,
  title = {{Playing the Long Game: Adversarial Self-Play for Multi-Turn Safety}},
  author = {Mickel Liu and Arman Serikuly Zharmagambetov and Liwei Jiang and Jacqueline He and Luke Zettlemoyer and Natasha Jaques},
  year = {2026},
  eprint = {2612.23707},
  archivePrefix = {arXiv},
  howpublished = {arXiv},
  url = {https://arxiv.org/abs/2612.23707}
}

@misc{tam2026attention,
  title = {{Attention: Demystifying the Foundations of Transformers for Statisticians and Data Scientists}},
  author = {Edric Tam and Barbara Elizabeth Engelhardt},
  year = {2026},
  eprint = {2612.23450},
  archivePrefix = {arXiv},
  howpublished = {arXiv},
  url = {https://arxiv.org/abs/2612.23450}
}

@article{ogunboyo2027critical,
  title = {{Critical Overview of Electrical Power System Characteristics in Nigeria: Performance, Challenges and Modernisation Imperatives}},
  author = {P. Ogunboyo and E. S. Magi},
  year = {2027},
  journal = {Advanced Engineering Forum},
  doi = {10.4028/p-5ljesq},
  url = {https://www.semanticscholar.org/paper/b6b768f7ad6d018179852dbf8f39fe5ba0a73401}
}

@misc{duan2026collective,
  title = {{Collective Robot Learning through Shared Motor Experience}},
  author = {Zhekai Duan and Kevin Ziyang Xie and Xiangyu Wen and Shikai Geng and Ziyue Xu and Ramana Rao Kompella and Gaowen Liu and Chris Xiaoxuan Lu},
  year = {2026},
  eprint = {2612.22644},
  archivePrefix = {arXiv},
  howpublished = {arXiv},
  doi = {10.48550/arxiv.2612.22644},
  url = {https://arxiv.org/abs/2612.22644}
}

@article{fan2026risk,
  title = {{Risk-aware capacity planning and phase-change-material storage for maintaining reliability at low cost in fully renewable islanded microgrids}},
  author = {Yuanbei F. Fan and Muyan Jiang and Daniel J. Sambor and Andreas Mühlbauer and Jill G. Ferguson and Spencer Dutton and Mark Z. Jacobson},
  year = {2026},
  journal = {Cambridge Prisms Energy Transitions},
  doi = {10.1017/etr.2026.10023},
  url = {https://doi.org/10.1017/etr.2026.10023}
}

@misc{wang2026knowing,
  title = {{Knowing How Far Is Not Knowing Which Way: Robotics Progress Ranking Model for Test-Time Steering}},
  author = {WenQi WANG and Runze Li and Sergio Arnaud and Yuwen Tan and Yunhan Zhao and Yilin Wang and Franziska Meier and Yuchi Liu and Kate Saenko and Boqing Gong},
  year = {2026},
  eprint = {2612.23627},
  archivePrefix = {arXiv},
  howpublished = {arXiv},
  url = {https://arxiv.org/abs/2612.23627}
}

@misc{wang2026thanks,
  title = {{Thanks for Failing: Better Test-Time Search from Wrong Attempts}},
  author = {Zirui Wang and Shishir G. Patil and Han Zhang and Wen Ye and Shixing Yu and Yichuan Wang and Qiuyang Mang and Tianyi Jin and Junwei Yu and Jiaxin Ge and Qi Qi and Vishrav Chaudhary and others},
  year = {2026},
  eprint = {2612.21487},
  archivePrefix = {arXiv},
  howpublished = {arXiv},
  doi = {10.48550/arxiv.2612.21487},
  url = {https://arxiv.org/abs/2612.21487}
}

@article{ferdaus2026multimodal,
  title = {{Multimodal foundation models for energy policy: A critical review}},
  author = {Md Meftahul Ferdaus and Md Rasel Sarkar and Tanmoy Dam and Moslem Uddin and Sreenatha Gopalarao Anavatti},
  year = {2026},
  journal = {Renewable and Sustainable Energy Reviews},
  doi = {10.1016/j.rser.2026.117772},
  url = {https://doi.org/10.1016/j.rser.2026.117772}
}

@article{choi2027meteorological,
  title = {{Meteorological data provenance in photovoltaic–battery energy storage electric vehicle charging station planning: Particle swarm optimized deep learning and techno-economic assessment}},
  author = {Yosoon Choi and S. Bhakta},
  year = {2027},
  journal = {Engineering applications of artificial intelligence},
  doi = {10.1016/j.engappai.2026.116961},
  url = {https://www.semanticscholar.org/paper/09916db6cd34361b74b0ac692dc6d8e66675a546}
}

@misc{wu2026attn,
  title = {{SEE-Attn: Simple, Effective, and Efficient Attention for MiniMax-H3 Video Generation}},
  author = {Yunfeng Wu and Liwei Xu and Jun Sun and Liang Dong and Jinxi Li and Zijun Huang and Junyu Yu and Jing Wang and Wangli Lan and Songhua Liu},
  year = {2026},
  eprint = {2612.22110},
  archivePrefix = {arXiv},
  howpublished = {arXiv},
  doi = {10.48550/arxiv.2612.22110},
  url = {https://arxiv.org/abs/2612.22110}
}

@article{hossen2026anomaly,
  title = {{An Anomaly-Aware, Q-Learning Framework for Real-Time Scheduling in Multi-Station EV Charging Networks}},
  author = {Md Sabbir Hossen and Gobbi Ramasamy and Ngu Eng Eng and Marran Al Qwaid},
  year = {2026},
  journal = {Electronics},
  doi = {10.3390/electronics15112494},
  url = {https://doi.org/10.3390/electronics15112494}
}

@article{biswal2024review,
  title = {{Review on smart grid load forecasting for smart energy management using machine learning and deep learning techniques}},
  author = {Biswajit Biswal and Subhasish Deb and Subir Datta and Taha Selim Ustun and Ümit Cali},
  year = {2024},
  journal = {Energy Reports},
  doi = {10.1016/j.egyr.2024.09.056},
  url = {https://doi.org/10.1016/j.egyr.2024.09.056}
}

@article{rahmati2026adaptive,
  title = {{Adaptive model poisoning detection in federated learning for EV charging networks: a blockchain-anchored explainable AI approach}},
  author = {Milad Rahmati and Nasrin Rahmati},
  year = {2026},
  journal = {Journal of Electrical Systems and Information Technology},
  doi = {10.1186/s43067-026-00401-6},
  url = {https://doi.org/10.1186/s43067-026-00401-6}
}
```

---
Machine-readable handoff: [`state/latest_plan.json`](https://raw.githubusercontent.com/faysalchowdhoury/scholar-radar/main/state/latest_plan.json). Figures/tables → `scholar-viz`; prose refinement → `scholar-humanize`.
