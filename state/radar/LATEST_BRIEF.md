# Scholar Radar Daily Brief: 2026-12-23

> 318 new works screened (openalex: 167, arxiv: 200, semantic_scholar: 100, crossref: 50, rss: 13). Profile: *ML for Smart & Sustainable Transportation and Grid-Interactive Cyber-Physical Systems*. Gap selected: **foundation model × Smart & sustainable transportation** (gap score 6.275).

## 1. Working Title & Target Venues

**ECOSCAN: Attack-Aware Foundation-Model Forecasting with Language-Model Context for Network Traffic under Network Intrusions**

Target venues: IEEE T-ITS, KDD, NeurIPS, Transportation Research Part C, IEEE S&P, ACM CCS

## 2. Structured Abstract Draft

- **Background.** Road-network forecasting models are evaluated on a handful of small benchmarks and break when sensors churn, the graph changes, or the model must transfer to a new city.
- **Gap.** Recent foundation model work is aimed at language and generic benchmarks, not at the sensor-level traffic state under attack. Today's crawl surfaced "RADAR-Fuse: Beyond Ensemble Consensus via Disagreement-Aware Fusion of Pathology Foundation Models" (Stanford University), which shows the foundation model family moving fast. Of the 318 new papers we screened, none pairs foundation models with network traffic.
- **Method.** We propose ECOSCAN. It couples a pretrained time-series foundation model with lightweight adapters, which reuses a model pretrained on billions of time points and adapts it with a few thousand parameters, with an LLM-conditioned forecaster that conditions numeric forecasts on retrieved event descriptions. A residual-consistency head flags nodes whose readings stop agreeing with their graph neighbours, so the forecaster can down-weight them online. Training mixes clean data with intrusion and data poisoning / backdoor perturbations drawn from an explicit threat model.
- **Evaluation.** The protocol uses METR-LA / PEMS-BAY and LargeST, compares against Chronos, TimesFM and Moirai (uni2ts), and reports MAE / RMSE / MAPE at 15/30/60 min together with detection latency (ms).
- **Contribution.** If the hypothesis holds, operators get one model that forecasts and screens its own inputs. Short version: fewer silent failures. Code, attack scripts and splits will be public.

**Full paragraph:**

Road-network forecasting models are evaluated on a handful of small benchmarks and break when sensors churn, the graph changes, or the model must transfer to a new city. Recent foundation model work is aimed at language and generic benchmarks, not at the sensor-level traffic state under attack. Today's crawl surfaced "RADAR-Fuse: Beyond Ensemble Consensus via Disagreement-Aware Fusion of Pathology Foundation Models" (Stanford University), which shows the foundation model family moving fast. Of the 318 new papers we screened, none pairs foundation models with network traffic. We propose ECOSCAN. It couples a pretrained time-series foundation model with lightweight adapters, which reuses a model pretrained on billions of time points and adapts it with a few thousand parameters, with an LLM-conditioned forecaster that conditions numeric forecasts on retrieved event descriptions. A residual-consistency head flags nodes whose readings stop agreeing with their graph neighbours, so the forecaster can down-weight them online. Training mixes clean data with intrusion and data poisoning / backdoor perturbations drawn from an explicit threat model. The protocol uses METR-LA / PEMS-BAY and LargeST, compares against Chronos, TimesFM and Moirai (uni2ts), and reports MAE / RMSE / MAPE at 15/30/60 min together with detection latency (ms). If the hypothesis holds, operators get one model that forecasts and screens its own inputs. Short version: fewer silent failures. Code, attack scripts and splits will be public.

*Keywords:* foundation model, large language model, network traffic, intrusion, robust forecasting, anomaly detection

## 3. Problem Statement & Notation

Given a dynamic graph $G_t$ and a possibly manipulated history $\tilde{X}$, learn $f_\theta$ that forecasts sensor-level traffic state over horizon $H$ while producing per-node trust scores $s_\omega$, such that worst-case error under the threat set $\Delta$ stays within a factor $(1+\kappa)$ of clean error and detection latency stays below a safety budget $\tau$.

```latex
G_t = (\mathcal{V}, \mathcal{E}_t, \mathbf{A}_t)\ \text{dynamic graph of } N=|\mathcal{V}| \text{ nodes (stations / vehicles / sensors)}
\mathbf{X}_{t-L+1:t} \in \mathbb{R}^{N \times L \times F}\ \text{observed history},\ \mathbf{Y}_{t+1:t+H} \in \mathbb{R}^{N \times H}\ \text{targets}
\tilde{\mathbf{X}} = \mathbf{X} + \boldsymbol{\delta},\ \|\boldsymbol{\delta}\|_{p} \le \epsilon,\ \boldsymbol{\delta} \in \Delta_{\text{threat}}\ \text{(adversarial manipulation)}
f_\theta = h_\phi \circ g_\psi\ \text{with temporal encoder } g_\psi \text{ and graph mixer } h_\phi;\ s_\omega(\tilde{\mathbf{X}}) \in [0,1]^N\ \text{trust scores}
\min_\theta \ \mathbb{E}_{(\mathbf{X},\mathbf{Y})}\Big[\max_{\boldsymbol{\delta}\in\Delta}\ \ell\big(f_\theta(\tilde{\mathbf{X}} \odot s_\omega),\mathbf{Y}\big)\Big] + \lambda\, \mathcal{L}_{\text{detect}}(s_\omega)
```

## 4. Proposed System Architecture / Algorithm Pipeline

1. Ingest: windowed telemetry (sensor-level traffic state) + road/feeder graph snapshot $G_t$.
2. Temporal encoder: pretrained time-series foundation model with lightweight adapters per node (reuses a model pretrained on billions of time points and adapts it with a few thousand parameters).
3. Spatial mixer: LLM-conditioned forecaster (conditions numeric forecasts on retrieved event descriptions).
4. Trust head: residual-consistency scorer $s_\omega$ comparing each node with its graph neighbours and its own forecast residual.
5. Gated forecast: down-weight low-trust inputs; output multi-horizon quantiles.
6. Adversarial curriculum: inner maximisation over intrusion, data poisoning / backdoor with budget $\epsilon$ ramp.
7. Operator report: forecast, flagged nodes, and an attribution trace per alert.

```text
telemetry + G_t ──► temporal encoder ──► spatial mixer ──► trust head ──► gated quantile forecast
                          ▲                                   │
                          └──── adversarial curriculum ◄──────┘ (inner max over threat set Δ)
```

## 5. Novelty Differentiation Table

Reverse-literature check (live, query: `foundation model large language model network traffic intrusion robust forecasting anomaly detection`, 14 candidates). Minimum novelty distance: **0.945** → clear.

| # | Closest Prior Work | What It Does | Stated Gap | Our Proposed Method | Novelty Distance |
|---|---|---|---|---|---|
| 1 | [Time-Series Foundation Models for ISP Traffic Forecasting](https://doi.org/10.1109/noms69089.2026.11668147) (2026) | Accurate network-traffic forecasting enables proactive capacity planning and anomaly detection in Internet Service Provider (ISP) networks | No stated limitation; method uses foundation model | adds large language model, data poisoning / backdoor; targets Smart & sustainable transportation; joint TSFM+LLM forecasting with an online trust head trained against an explicit threat model | 0.945 |
| 2 | [Network traffic foundation models: A systematic review](https://doi.org/10.1016/j.comnet.2026.111998) (2026) | Network Traffic Foundation Models (NT-FMs) aim to enable a “train-once, adapt-anywhere” paradigm for automated traffic management, yet current research remains fragmented | Taken together, these findings indicate that NT-FM development is feasible but currently constrained by data scale and transfer limitations. | adds large language model, data poisoning / backdoor, intrusion; targets Smart & sustainable transportation; joint TSFM+LLM forecasting with an online trust head trained against an explicit threat model | 0.955 |
| 3 | [A parallel algorithm for network traffic anomaly detection based on Isolation Forest](https://doi.org/10.1177/1550147718814471) (2018) | With the rapid development of large-scale complex networks and proliferation of various social network applications, the amount of network traffic data generated is increasing tremendously, and efficient anomaly detecti… | No stated limitation; method uses a conventional pipeline | adds foundation model, large language model, data poisoning / backdoor; targets Smart & sustainable transportation; joint TSFM+LLM forecasting with an online trust head trained against an explicit threat model | 0.959 |

## 6. Datasets, Baselines, Metrics & Ablation Matrix

**Open datasets / simulators**

- [METR-LA / PEMS-BAY](https://github.com/liyaguang/DCRNN): loop-detector speed benchmarks
- [LargeST](https://github.com/liuxu77/LargeST): 8,600-sensor California benchmark
- [Eclipse SUMO](https://github.com/eclipse-sumo/sumo): counterfactual scenario generation
- [VeReMi / VeReMi Extension](https://veremi-dataset.github.io/): V2X misbehavior (position/speed falsification, Sybil, DoS)

**Open-source baselines**

- [Chronos](https://github.com/amazon-science/chronos-forecasting)
- [TimesFM](https://github.com/google-research/timesfm)
- [Moirai (uni2ts)](https://github.com/SalesforceAIResearch/uni2ts)
- [Time-Series-Library](https://github.com/thuml/Time-Series-Library)

**Metrics:** MAE / RMSE / MAPE at 15/30/60 min; transfer error to unseen city; inference latency per graph; detection latency (ms)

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
| 1 | IMP-act: JAX-Accelerated Multi-Agent Reinforcement Learning Benchmarks for Scaling Infrastructure Management Planning | Daniel Hettegger, Prateek Bhustali, Pablo G. Morato et al. (ETH Zurich) | [doi:10.48550/arxiv.2612.32677](https://arxiv.org/abs/2612.32677) | [GitHub](https://github.com/AI-for-Infrastructure-Management/imp-act) | From eth zurich; uses llm agent, reinforcement learning; touches smart & sustainable transportation; code released (score 0.62). |
| 2 | FDe-ST: Frequency-enhanced Disentangled Spatio-Temporal Model | Do Thanh Thai, Quang Tran Minh | [doi:10.1016/j.mlwa.2026.101086](https://www.semanticscholar.org/paper/b6b8f1d72644624eefbf7f1a1798f4ecc22c36aa) | – | Uses graph neural network; touches smart & sustainable transportation (score 0.53). |
| 3 | Reinforcement Learning to Rank Using Coarse-grained Rewards | Yiteng Tu, Zhichao Xu, Tao Yang et al. (Amazon Science) | [doi:10.1145/3862850](https://doi.org/10.1145/3862850) | [GitHub](https://github.com/StibiumT16/RLTR) | From amazon science; uses large language model, reinforcement learning; code released (score 0.53). |
| 4 | DMap: Efficient Dense Matching and Bundle Adjustment for Accurate 3D Reconstruction | Xudong Jiang, Philipp Lindenberger, Paul-Edouard Sarlin et al. (Google Research, Microsoft Research) | [doi:10.48550/arxiv.2612.35478](https://arxiv.org/abs/2612.35478) | [GitHub](https://github.com/cvg/dmap) | From google research, microsoft research; touches ev charging-load forecasting & grid resilience; code released (score 0.51). |
| 5 | Advancing urban electric vehicle charging infrastructure through integrated accessibility and charging-activity resilien | Seung-Jun Choi, Hye-Kyung Lee, Kijin Seong | [doi:10.1016/j.trip.2026.102455](https://www.semanticscholar.org/paper/f195ff6ace90e7c79550e823cacb3f9a35f8c6ab) | – | Touches ev charging-load forecasting & grid resilience (score 0.51). |
| 6 | HILT: Hazard-Informed Localized Teaching for Safer Language Models | Bowen Wei, Han Xie, Jianfeng He et al. (Amazon Science) | [arXiv:2612.35995](https://arxiv.org/abs/2612.35995) | – | From amazon science; uses large language model; touches v2x / cyber-physical security (score 0.48). |
| 7 | ETHOGRAM: Clustering Tool-Use Traces by Executable Behavior | Harsh Amin, Evren Yortucboylu, Vishaal Kapoor et al. (Amazon Science) | [arXiv:2612.35583](https://arxiv.org/abs/2612.35583) | – | From amazon science; uses large language model, llm agent; touches smart & sustainable transportation (score 0.48). |
| 8 | Do World Models Help Vision Language Models Anticipate Driving Risks | Han Qi, Wenhao Ding, Shuhong Zheng et al. (NVIDIA, Stanford University) | [doi:10.48550/arxiv.2612.34715](https://arxiv.org/abs/2612.34715) | – | From nvidia, stanford university; uses large language model, multimodal transformer; touches v2x / cyber-physical security (score 0.48). |
| 9 | Which Memories Are Worth Consolidating? Selective Memory Consolidation for Language Model Agents | Yurui Chang, Zhengyuan Shen, Han Xie et al. (Amazon Science) | [doi:10.48550/arxiv.2612.33999](https://arxiv.org/abs/2612.33999) | – | From amazon science; uses large language model, reinforcement learning; touches smart & sustainable transportation (score 0.48). |
| 10 | Multi-Partner Project: SustainML - A Framework for Sustainable Machine Learning | Daniel Geißler, Raul Sanchez-Mateos Lizano, Bo Zhou et al. (IBM Research) | [doi:10.48550/arxiv.2612.34433](https://arxiv.org/abs/2612.34433) | – | From ibm research; touches predictive energy & emissions modeling (score 0.46). |
| 11 | Counterfactual Ground Truth for Credit Assignment in Agent Trajectories | Michael R. Glass, Shankar Subramanian, Gaetano Rossiello et al. (IBM Research) | [arXiv:2612.35807](https://arxiv.org/abs/2612.35807) | – | From ibm research; uses large language model, llm agent; touches smart & sustainable transportation (score 0.46). |
| 12 | Plato's Key: The Shared Geometry of Language Models | Vivien Cheng, Jerry Liu, Stuart H. Sul et al. (Stanford University) | [doi:10.48550/arxiv.2612.33762](https://arxiv.org/abs/2612.33762) | – | From stanford university; uses large language model; touches smart & sustainable transportation (score 0.45). |

## 8. Trend Radar

- **Emerging keyphrases:** learning, language, agents, data, training, reasoning, accuracy, systems, inference, evidence, evaluation, points
- **Architectures today:** large language model (117), llm agent (41), multimodal transformer (25), reinforcement learning (19), transformer (17), foundation model (11), diffusion model (6), retrieval-augmented generation (6)
- **Threat models today:** intrusion (13), data poisoning / backdoor (3), prompt injection / jailbreak (2), spoofing / sybil (1), privacy inference (1)
- **Datasets mentioned:** FLORES-200 (1), CIC-IDS2017 (1), Reasoning Strategies (1), BasketEvent (1), DexYCB HOI (1), CEC2022 (1)
- **Cluster** (304 papers): learning, language, agents, data, training, reasoning
- **Stated limitations / future-work hooks:**
  - *IMP-act: JAX-Accelerated Multi-Agent Reinforcement Learning Benchmarks for Scali*: "To further examine the limitations exhibited by MARL policies, we introduce a budget-aware action-selection strategy that prioritizes local maintenance actions when the cost of a proposed joint action exceeds the availab"
  - *FDe-ST: Frequency-enhanced Disentangled Spatio-Temporal Model*: "To address these limitations, this paper proposes the Frequency-enhanced Disentangled Spatio-Temporal Model (FDe-ST)."
  - *Reinforcement Learning to Rank Using Coarse-grained Rewards*: "Although supervised LTR methods based on fine-grained relevance labels (e.g., document-level annotations) have achieved significant success, their reliance on costly and potentially biased annotations limits scalability "
  - *DMap: Efficient Dense Matching and Bundle Adjustment for Accurate 3D Reconstruct*: "Conversely, classical optimization achieves sub-pixel precision but fails to scale to dense correspondences and relies on heuristic, discrete track building."
- **Ranked cross-domain gaps:**
  - foundation model × Smart & sustainable transportation: score 6.275 (11 arch papers, 35 domain papers, 0 at the intersection)
  - foundation model × V2X / cyber-physical security: score 6.087 (11 arch papers, 28 domain papers, 0 at the intersection)
  - foundation model × EV charging-load forecasting & grid resilience: score 5.539 (11 arch papers, 12 domain papers, 0 at the intersection)
  - multimodal transformer × EV charging-load forecasting & grid resilience: score 5.539 (25 arch papers, 12 domain papers, 0 at the intersection)
  - foundation model × Predictive energy & emissions modeling: score 5.294 (11 arch papers, 7 domain papers, 0 at the intersection)

## 9. Copy-Paste LaTeX Publication Outline

```latex
\documentclass[journal]{IEEEtran}
\usepackage{amsmath,amssymb,booktabs,graphicx,algorithm,algpseudocode,hyperref}
\title{ECOSCAN: Attack-Aware Foundation-Model Forecasting with Language-Model Context for Network Traffic under Network Intrusions}
\author{Author Names\thanks{Affiliations.}}
\begin{document}
\maketitle
\begin{abstract}
Road-network forecasting models are evaluated on a handful of small benchmarks and break when sensors churn, the graph changes, or the model must transfer to a new city. Recent foundation model work is aimed at language and generic benchmarks, not at the sensor-level traffic state under attack. Today's crawl surfaced "RADAR-Fuse: Beyond Ensemble Consensus via Disagreement-Aware Fusion of Pathology Foundation Models" (Stanford University), which shows the foundation model family moving fast. Of the 318 new papers we screened, none pairs foundation models with network traffic. We propose ECOSCAN. It couples a pretrained time-series foundation model with lightweight adapters, which reuses a model pretrained on billions of time points and adapts it with a few thousand parameters, with an LLM-conditioned forecaster that conditions numeric forecasts on retrieved event descriptions. A residual-consistency head flags nodes whose readings stop agreeing with their graph neighbours, so the forecaster can down-weight them online. Training mixes clean data with intrusion and data poisoning / backdoor perturbations drawn from an explicit threat model. The protocol uses METR-LA / PEMS-BAY and LargeST, compares against Chronos, TimesFM and Moirai (uni2ts), and reports MAE / RMSE / MAPE at 15/30/60 min together with detection latency (ms). If the hypothesis holds, operators get one model that forecasts and screens its own inputs. Short version: fewer silent failures. Code, attack scripts and splits will be public.
\end{abstract}
\begin{IEEEkeywords}
foundation model, large language model, network traffic, intrusion, robust forecasting, anomaly detection
\end{IEEEkeywords}

\section{Introduction}
% Motivation: Smart \& sustainable transportation; gap: foundation model x Smart \& sustainable transportation under attack.
% Contributions (3 bullets): model, trust head + threat model, open benchmark protocol.
Recent work \cite{hettegger2026accelerated,thai2027frequency,tu2026reinforcement,jiang2026dmap,choi2027advancing} ...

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

\section{Method: ECOSCAN}
\begin{algorithm}[t]
\caption{ECOSCAN training loop}
\begin{algorithmic}[1]
  \State Ingest: windowed telemetry (sensor-level traffic state) + road/feeder graph snapshot G\_t.
  \State Temporal encoder: pretrained time-series foundation model with lightweight adapters per node (reuses a model pretrained on billions of time points and adapts it with a few thousand parameters).
  \State Spatial mixer: LLM-conditioned forecaster (conditions numeric forecasts on retrieved event descriptions).
  \State Trust head: residual-consistency scorer s\_\omega comparing each node with its graph neighbours and its own forecast residual.
  \State Gated forecast: down-weight low-trust inputs; output multi-horizon quantiles.
  \State Adversarial curriculum: inner maximisation over intrusion, data poisoning / backdoor with budget \epsilon ramp.
  \State Operator report: forecast, flagged nodes, and an attribution trace per alert.
\end{algorithmic}
\end{algorithm}

\section{Experimental Setup}
% Datasets: METR-LA / PEMS-BAY; LargeST; Eclipse SUMO; VeReMi / VeReMi Extension
% Baselines: Chronos; TimesFM; Moirai (uni2ts); Time-Series-Library
% Metrics: MAE / RMSE / MAPE at 15/30/60 min; transfer error to unseen city; inference latency per graph; detection latency (ms)

\begin{table}[t]
\centering
\caption{Closest prior work vs.\ ECOSCAN}
\begin{tabular}{p{2.6cm}p{2.6cm}p{2.6cm}}
\toprule
Prior work & What it does & Our difference \\
\midrule
    Time-Series Foundation Models for ISP Traffic Forecasting (2026) & Accurate network-traffic forecasting enables proactive capacity planning and anomaly detec & adds large language model, data poisoning / backdoor; targets Smart \& sustainable transpor \\
    Network traffic foundation models: A systematic review (2026) & Network Traffic Foundation Models (NT-FMs) aim to enable a “train-once, adapt-anywhere” pa & adds large language model, data poisoning / backdoor, intrusion; targets Smart \& sustainab \\
    A parallel algorithm for network traffic anomaly detection b (2018) & With the rapid development of large-scale complex networks and proliferation of various so & adds foundation model, large language model, data poisoning / backdoor; targets Smart \& su \\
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
@misc{hettegger2026accelerated,
  title = {{IMP-act: JAX-Accelerated Multi-Agent Reinforcement Learning Benchmarks for Scaling Infrastructure Management Planning}},
  author = {Daniel Hettegger and Prateek Bhustali and Pablo G. Morato and Ziead Metwally and Daniel Koutas and Giacomo Arcieri and Nandar Hlaing and Ashmita Bhattacharya and Dániel Straub and Konstantinos G. Papakonstantinou and Charalampos P. Andriotis},
  year = {2026},
  eprint = {2612.32677},
  archivePrefix = {arXiv},
  howpublished = {arXiv},
  doi = {10.48550/arxiv.2612.32677},
  url = {https://arxiv.org/abs/2612.32677}
}

@article{thai2027frequency,
  title = {{FDe-ST: Frequency-enhanced Disentangled Spatio-Temporal Model}},
  author = {Do Thanh Thai and Quang Tran Minh},
  year = {2027},
  journal = {Machine Learning with Applications},
  doi = {10.1016/j.mlwa.2026.101086},
  url = {https://www.semanticscholar.org/paper/b6b8f1d72644624eefbf7f1a1798f4ecc22c36aa}
}

@article{tu2026reinforcement,
  title = {{Reinforcement Learning to Rank Using Coarse-grained Rewards}},
  author = {Yiteng Tu and Zhichao Xu and Tao Yang and Weihang Su and Yujia Zhou and Yiqun Liu and Qingyao Ai},
  year = {2026},
  journal = {ACM Transactions on Information Systems},
  doi = {10.1145/3862850},
  url = {https://doi.org/10.1145/3862850}
}

@misc{jiang2026dmap,
  title = {{DMap: Efficient Dense Matching and Bundle Adjustment for Accurate 3D Reconstruction}},
  author = {Xudong Jiang and Philipp Lindenberger and Paul-Edouard Sarlin and Silvano Galliani and Christoph Vogel and Sunghwan Hong and Marc Pollefeys},
  year = {2026},
  eprint = {2612.35478},
  archivePrefix = {arXiv},
  howpublished = {arXiv},
  doi = {10.48550/arxiv.2612.35478},
  url = {https://arxiv.org/abs/2612.35478}
}

@article{choi2027advancing,
  title = {{Advancing urban electric vehicle charging infrastructure through integrated accessibility and charging-activity resilience}},
  author = {Seung-Jun Choi and Hye-Kyung Lee and Kijin Seong},
  year = {2027},
  journal = {Transportation Research Interdisciplinary Perspectives},
  doi = {10.1016/j.trip.2026.102455},
  url = {https://www.semanticscholar.org/paper/f195ff6ace90e7c79550e823cacb3f9a35f8c6ab}
}

@misc{wei2026hilt,
  title = {{HILT: Hazard-Informed Localized Teaching for Safer Language Models}},
  author = {Bowen Wei and Han Xie and Jianfeng He and Soumya Sanyal and Eti Rastogi and Yunyi Zhang and Zheng Qi and Jonathan Wu},
  year = {2026},
  eprint = {2612.35995},
  archivePrefix = {arXiv},
  howpublished = {arXiv},
  url = {https://arxiv.org/abs/2612.35995}
}

@misc{amin2026ethogram,
  title = {{ETHOGRAM: Clustering Tool-Use Traces by Executable Behavior}},
  author = {Harsh Amin and Evren Yortucboylu and Vishaal Kapoor and Sarthak Ahuja and Mariam Dundua and Neda Kordjazi and Rebecca Steinert},
  year = {2026},
  eprint = {2612.35583},
  archivePrefix = {arXiv},
  howpublished = {arXiv},
  url = {https://arxiv.org/abs/2612.35583}
}

@misc{qi2026world,
  title = {{Do World Models Help Vision Language Models Anticipate Driving Risks}},
  author = {Han Qi and Wenhao Ding and Shuhong Zheng and Chaowei Xiao and Xinshuo Weng and Boris Ivanovic and Marco Pavone and Heng Yang and Sushant Veer},
  year = {2026},
  eprint = {2612.34715},
  archivePrefix = {arXiv},
  howpublished = {arXiv},
  doi = {10.48550/arxiv.2612.34715},
  url = {https://arxiv.org/abs/2612.34715}
}

@misc{chang2026which,
  title = {{Which Memories Are Worth Consolidating? Selective Memory Consolidation for Language Model Agents}},
  author = {Yurui Chang and Zhengyuan Shen and Han Xie and Yunyi Zhang and Soumya Sanyal and Zheng Qi and Harper Hua and Eti Rastogi and Sheng Guan and Shuai Wang and Jonathan Wu},
  year = {2026},
  eprint = {2612.33999},
  archivePrefix = {arXiv},
  howpublished = {arXiv},
  doi = {10.48550/arxiv.2612.33999},
  url = {https://arxiv.org/abs/2612.33999}
}

@misc{geiler2026multi,
  title = {{Multi-Partner Project: SustainML - A Framework for Sustainable Machine Learning}},
  author = {Daniel Geißler and Raul Sanchez-Mateos Lizano and Bo Zhou and Mengxi Liu and Paul Lukowicz and Jaime Losa and Vladimir Rybalkin and Mohamed Moursi and Christian Weis and Eya Ben Chaaben and Janin Koch and Bob Pepin and others},
  year = {2026},
  eprint = {2612.34433},
  archivePrefix = {arXiv},
  howpublished = {arXiv},
  doi = {10.48550/arxiv.2612.34433},
  url = {https://arxiv.org/abs/2612.34433}
}

@misc{glass2026counterfactual,
  title = {{Counterfactual Ground Truth for Credit Assignment in Agent Trajectories}},
  author = {Michael R. Glass and Shankar Subramanian and Gaetano Rossiello and Kavitha Srinivas and Michael Katz},
  year = {2026},
  eprint = {2612.35807},
  archivePrefix = {arXiv},
  howpublished = {arXiv},
  url = {https://arxiv.org/abs/2612.35807}
}

@misc{cheng2026plato,
  title = {{Plato's Key: The Shared Geometry of Language Models}},
  author = {Vivien Cheng and Jerry Liu and Stuart H. Sul and Yasa Baig and Morris Yau and Christopher Ré},
  year = {2026},
  eprint = {2612.33762},
  archivePrefix = {arXiv},
  howpublished = {arXiv},
  doi = {10.48550/arxiv.2612.33762},
  url = {https://arxiv.org/abs/2612.33762}
}

@article{liu2026time,
  title = {{Time-Series Foundation Models for ISP Traffic Forecasting}},
  author = {Fan Liu and Behrooz Farkiani and Patrick Crowley},
  year = {2026},
  journal = {IEEE/IFIP Network Operations and Management Symposium (NOMS)},
  doi = {10.1109/noms69089.2026.11668147},
  url = {https://doi.org/10.1109/noms69089.2026.11668147}
}

@article{prezjove2026network,
  title = {{Network traffic foundation models: A systematic review}},
  author = {Rubén Pérez-Jove and Cristian Robert Munteanu and Julián Dorado and Alejandro Pazos and José M. Vázquez-Naya},
  year = {2026},
  journal = {Computer Networks},
  doi = {10.1016/j.comnet.2026.111998},
  url = {https://doi.org/10.1016/j.comnet.2026.111998}
}

@article{tao2018parallel,
  title = {{A parallel algorithm for network traffic anomaly detection based on Isolation Forest}},
  author = {Xiaoling Tao and Yang Peng and Feng Zhao and Peichao Zhao and Yong Wang},
  year = {2018},
  journal = {International Journal of Distributed Sensor Networks},
  doi = {10.1177/1550147718814471},
  url = {https://doi.org/10.1177/1550147718814471}
}
```

---
Machine-readable handoff: [`state/latest_plan.json`](https://raw.githubusercontent.com/faysalchowdhoury/scholar-radar/main/state/latest_plan.json). Figures/tables → `scholar-viz`; prose refinement → `scholar-humanize`.
