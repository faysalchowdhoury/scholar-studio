# Scholar Radar Daily Brief: 2026-12-05

> 34 new works screened (openalex: 163, arxiv: 200, semantic_scholar: 100, crossref: 50, rss: 25). Profile: *ML for Smart & Sustainable Transportation and Grid-Interactive Cyber-Physical Systems*. Gap selected: **multimodal transformer × Smart & sustainable transportation** (gap score 4.8).

## 1. Working Title & Target Venues

**ECOSCAN: Attack-Aware Multimodal Forecasting with Diffusion Scenario Generation for Network Traffic under False Data Injection**

Target venues: IEEE T-ITS, KDD, NeurIPS, Transportation Research Part C, IEEE S&P, ACM CCS

## 2. Structured Abstract Draft

- **Background.** Road-network forecasting models are evaluated on a handful of small benchmarks and break when sensors churn, the graph changes, or the model must transfer to a new city.
- **Gap.** Recent multimodal transformer work is aimed at language and generic benchmarks, not at the sensor-level traffic state under attack. Today's crawl surfaced "Generalizing Multi-Modal Learning with Causal Complete Cause Discovery" (Amazon Science), which shows the multimodal transformer family moving fast. Of the 34 new papers we screened, none pairs multimodal transformers with network traffic.
- **Method.** We propose ECOSCAN. It couples a multimodal transformer fusing telemetry, maps and text, which aligns time series, road-graph tokens and operator notes in one attention space, with a conditional diffusion generator that samples realistic scenario trajectories conditioned on graph context. A residual-consistency head flags nodes whose readings stop agreeing with their graph neighbours, so the forecaster can down-weight them online. Training mixes clean data with false data injection and spoofing / sybil perturbations drawn from an explicit threat model.
- **Evaluation.** The protocol uses METR-LA / PEMS-BAY and LargeST, compares against iTransformer, Time-Series-Library and Chronos, and reports MAE / RMSE / MAPE at 15/30/60 min together with detection latency (ms).
- **Contribution.** If the hypothesis holds, operators get one model that forecasts and screens its own inputs. Short version: fewer silent failures. Code, attack scripts and splits will be public.

**Full paragraph:**

Road-network forecasting models are evaluated on a handful of small benchmarks and break when sensors churn, the graph changes, or the model must transfer to a new city. Recent multimodal transformer work is aimed at language and generic benchmarks, not at the sensor-level traffic state under attack. Today's crawl surfaced "Generalizing Multi-Modal Learning with Causal Complete Cause Discovery" (Amazon Science), which shows the multimodal transformer family moving fast. Of the 34 new papers we screened, none pairs multimodal transformers with network traffic. We propose ECOSCAN. It couples a multimodal transformer fusing telemetry, maps and text, which aligns time series, road-graph tokens and operator notes in one attention space, with a conditional diffusion generator that samples realistic scenario trajectories conditioned on graph context. A residual-consistency head flags nodes whose readings stop agreeing with their graph neighbours, so the forecaster can down-weight them online. Training mixes clean data with false data injection and spoofing / sybil perturbations drawn from an explicit threat model. The protocol uses METR-LA / PEMS-BAY and LargeST, compares against iTransformer, Time-Series-Library and Chronos, and reports MAE / RMSE / MAPE at 15/30/60 min together with detection latency (ms). If the hypothesis holds, operators get one model that forecasts and screens its own inputs. Short version: fewer silent failures. Code, attack scripts and splits will be public.

*Keywords:* multimodal transformer, diffusion model, network traffic, false data injection, robust forecasting, anomaly detection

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
2. Temporal encoder: multimodal transformer fusing telemetry, maps and text per node (aligns time series, road-graph tokens and operator notes in one attention space).
3. Spatial mixer: conditional diffusion generator (samples realistic scenario trajectories conditioned on graph context).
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

Reverse-literature check (live, query: `multimodal transformer diffusion model network traffic false data injection robust forecasting anomaly detection`, 15 candidates). Minimum novelty distance: **0.953** → clear.

| # | Closest Prior Work | What It Does | Stated Gap | Our Proposed Method | Novelty Distance |
|---|---|---|---|---|---|
| 1 | [Enhanced Solar Power Forecasting and Anomaly Detection Using Multimodal Data from Inverter](https://doi.org/10.17531/ein/242350) (2026) | Accurate photovoltaic power forecasting and anomaly detection are essential for decreasing energy losses, but non-stationarity from irradiance changes, sensor errors, shading, and inverter faults limits static approaches | No stated limitation; method uses multimodal transformer, physics-informed neural network | adds diffusion model, false data injection, spoofing / sybil; targets Smart & sustainable transportation; joint MMT+Diff forecasting with an online trust head trained against an explicit threat model | 0.953 |
| 2 | [TimeDiT: General-purpose Diffusion Transformers for Time Series Foundation Model](http://arxiv.org/abs/2409.02322) (2024) | Foundation models, particularly Large Language Models (LLMs), have revolutionized text and video processing, yet time series data presents distinct challenges for such approaches due to domain-specific features such as … | No stated limitation; method uses foundation model, large language model, transformer | adds diffusion model, multimodal transformer, false data injection; targets Smart & sustainable transportation; joint MMT+Diff forecasting with an online trust head trained against an explicit threat model | 0.955 |
| 3 | [Dual-Stream Time-Series Transformer-Based Encrypted Traffic Data Augmentation Framework](https://doi.org/10.3390/app15189879) (2025) | We propose a Transformer-based data augmentation framework with a time-series dual-stream architecture to address performance degradation in encrypted network traffic classification caused by class imbalance between att… | No stated limitation; method uses transformer | adds diffusion model, multimodal transformer, false data injection; targets Smart & sustainable transportation; joint MMT+Diff forecasting with an online trust head trained against an explicit threat model | 0.957 |

## 6. Datasets, Baselines, Metrics & Ablation Matrix

**Open datasets / simulators**

- [METR-LA / PEMS-BAY](https://github.com/liyaguang/DCRNN): loop-detector speed benchmarks
- [LargeST](https://github.com/liuxu77/LargeST): 8,600-sensor California benchmark
- [Eclipse SUMO](https://github.com/eclipse-sumo/sumo): counterfactual scenario generation
- [VeReMi / VeReMi Extension](https://veremi-dataset.github.io/): V2X misbehavior (position/speed falsification, Sybil, DoS)

**Open-source baselines**

- [iTransformer](https://github.com/thuml/iTransformer)
- [Time-Series-Library](https://github.com/thuml/Time-Series-Library)
- [Chronos](https://github.com/amazon-science/chronos-forecasting)

**Metrics:** MAE / RMSE / MAPE at 15/30/60 min; transfer error to unseen city; inference latency per graph; detection latency (ms)

| Variant | Temporal encoder | Spatial mixer | Trust head | Adversarial curriculum |
|---|---|---|---|---|
| Full model | ✓ | ✓ | ✓ | ✓ |
| - trust head | ✓ | ✓ | ✗ | ✓ |
| - adversarial curriculum | ✓ | ✓ | ✓ | ✗ |
| - Diff spatial mixer | ✓ | ✗ | ✓ | ✓ |
| MMT → Transformer encoder | ✗ | ✓ | ✓ | ✓ |

## 7. Today's Top Crawled Papers & Lab Releases

| # | Title | Authors & Lab/University | DOI / arXiv / Blog URL | Code | Why It Matters |
|---|---|---|---|---|---|
| 1 | Edge-dominant heterogeneous graph neural networks for intensive care unit length-of-stay prediction: a retrospective coh | Diba Aminshahidi, Hadi Zare, Soheila Molaei (University of Oxford) | [doi:10.21203/rs.3.rs-10982955/v1](https://doi.org/10.21203/rs.3.rs-10982955/v1) | – | From university of oxford; uses graph neural network (score 0.53). |
| 2 | Generalizing Multi-Modal Learning with Causal Complete Cause Discovery | Jingyao Wang, Wenwen Qiang, Jiahuan Zhou et al. (Amazon Science) | [doi:10.1109/tpami.2026.3760005](https://doi.org/10.1109/tpami.2026.3760005) | – | From amazon science; uses multimodal transformer (score 0.43). |
| 3 | Lens-MoRE: Unified Image Generation and Editing with Sparse-to-Dense Post-Training | Qinhong Yang, Yanchen Dong, Xiuyu Wu et al. (Microsoft Research) | [doi:10.48550/arxiv.2612.05807](https://arxiv.org/abs/2612.05807) | – | From microsoft research; uses mixture of experts, reinforcement learning (score 0.41). |
| 4 | Claim-Level Evaluation and Discriminative Verification for Chest X-Ray Report Generation | Levent Sensoy, Murat Şensoy (Amazon Science) | [doi:10.3390/diagnostics16234106](https://doi.org/10.3390/diagnostics16234106) | – | From amazon science; uses multimodal transformer (score 0.41). |
| 5 | A Secure, End-to-End Encrypted Protocol for Item Tracking via BLE Beacons | Avinatan Hassidim, David Lazarov, Yossi Matias et al. (Google Research) | [doi:10.48550/arxiv.2612.05430](https://arxiv.org/abs/2612.05430) | – | From google research (score 0.40). |
| 6 | Don't Roll the DiCE: Diffusion Certificates for Error Detection in Single-Shot Fringe Projection Profilometry | Rhys Evans, Siddhartha Mishra, Sam Van der Jeught (ETH Zurich) | [doi:10.48550/arxiv.2612.05368](https://arxiv.org/abs/2612.05368) | – | From eth zurich; uses diffusion model (score 0.40). |
| 7 | EvEgoIMU: Event-based Egocentric-Inertial 3D Human Motion Capture | Wataru Ikeda, Ryosuke Hori, Mariko Isogawa et al. (Stanford University) | [doi:10.48550/arxiv.2612.06320](https://arxiv.org/abs/2612.06320) | – | From stanford university; touches smart & sustainable transportation (score 0.39). |
| 8 | Joint statement from OpenAI and Anthropic on recent advances in cryptography |  (OpenAI) | [blog](https://openai.com/index/joint-statement-recent-advances-cryptography) | – | From openai; same-day lab release (score 0.39). |
| 9 | EditableWorlds: Editing Infinite Diffusion Worlds Without Retraining | Vardhan Dongre, Chirag Jitendra Chandnani, Songwen Chen et al. (UIUC) | [doi:10.48550/arxiv.2612.05581](https://arxiv.org/abs/2612.05581) | – | From uiuc; uses diffusion model (score 0.38). |
| 10 | Evaluating Enterprise Agents From the Traces They Leave | Lorenzo Antonelli, Negar Arabzadeh, Mert Cemri et al. (UC Berkeley) | [doi:10.48550/arxiv.2612.05459](https://arxiv.org/abs/2612.05459) | – | From uc berkeley; uses llm agent (score 0.38). |
| 11 | Sierra completes 3 months of work in 2 days with Codex |  (OpenAI) | [blog](https://openai.com/business/customer-stories/sierra-internal-ai-codex) | – | From openai; same-day lab release (score 0.38). |
| 12 | The Exponential Human — Seven Catastrophes AI Is Building. Seven Alternatives That Already Exist. And an Invitation. | quintilio menicocci, Claude (Anthropic) | [doi:10.5281/zenodo.24839044](https://doi.org/10.5281/zenodo.24839044) | – | From anthropic (score 0.37). |

## 8. Trend Radar

- **Emerging keyphrases:** learning, image, evaluation, single, detection, integration, human, generation, codex, optimization, joint, times
- **Architectures today:** multimodal transformer (3), reinforcement learning (2), diffusion model (2), llm agent (2), graph neural network (1), mixture of experts (1)
- **Threat models today:** –
- **Datasets mentioned:** –
- **Cluster** (31 papers): learning, image, evaluation, single, detection, integration
- **Stated limitations / future-work hooks:**
  - *Lens-MoRE: Unified Image Generation and Editing with Sparse-to-Dense Post-Traini*: "To further enhance both generation and editing, we investigate unified post-training, which remains challenging due to conflicting optimization objectives within shared parameters."
  - *Lens-MoRE: Unified Image Generation and Editing with Sparse-to-Dense Post-Traini*: "To address these limitations, we propose a unified post-training framework combining mixture-of-experts negative-aware fine-tuning (MoE-NFT) and MoE-guided on-policy distillation (MoRE-OPD)."
  - *EvEgoIMU: Event-based Egocentric-Inertial 3D Human Motion Capture*: "To address these limitations, we propose EvEgoIMU for a sensing setting that combines a body-facing monocular event camera with sparse body-worn IMUs for egocentric 3D full-body pose estimation."
  - *Nanosecond magnetic dynamics–enabled integration of neuron and dendrite function*: "Spiking neural networks (SNNs) promise ultralow-power inference, but practical deployment is limited by slow, energy-intensive neuron primitives and peripheral circuits for dendritic and leakage functions."
- **Ranked cross-domain gaps:**
  - multimodal transformer × Smart & sustainable transportation: score 4.8 (3 arch papers, 1 domain papers, 0 at the intersection)
  - multimodal transformer × EV charging-load forecasting & grid resilience: score 4.5 (3 arch papers, 0 domain papers, 0 at the intersection)
  - multimodal transformer × V2X / cyber-physical security: score 4.5 (3 arch papers, 0 domain papers, 0 at the intersection)
  - multimodal transformer × Predictive energy & emissions modeling: score 4.5 (3 arch papers, 0 domain papers, 0 at the intersection)
  - llm agent × Smart & sustainable transportation: score 3.6 (2 arch papers, 1 domain papers, 0 at the intersection)

## 9. Copy-Paste LaTeX Publication Outline

```latex
\documentclass[journal]{IEEEtran}
\usepackage{amsmath,amssymb,booktabs,graphicx,algorithm,algpseudocode,hyperref}
\title{ECOSCAN: Attack-Aware Multimodal Forecasting with Diffusion Scenario Generation for Network Traffic under False Data Injection}
\author{Author Names\thanks{Affiliations.}}
\begin{document}
\maketitle
\begin{abstract}
Road-network forecasting models are evaluated on a handful of small benchmarks and break when sensors churn, the graph changes, or the model must transfer to a new city. Recent multimodal transformer work is aimed at language and generic benchmarks, not at the sensor-level traffic state under attack. Today's crawl surfaced "Generalizing Multi-Modal Learning with Causal Complete Cause Discovery" (Amazon Science), which shows the multimodal transformer family moving fast. Of the 34 new papers we screened, none pairs multimodal transformers with network traffic. We propose ECOSCAN. It couples a multimodal transformer fusing telemetry, maps and text, which aligns time series, road-graph tokens and operator notes in one attention space, with a conditional diffusion generator that samples realistic scenario trajectories conditioned on graph context. A residual-consistency head flags nodes whose readings stop agreeing with their graph neighbours, so the forecaster can down-weight them online. Training mixes clean data with false data injection and spoofing / sybil perturbations drawn from an explicit threat model. The protocol uses METR-LA / PEMS-BAY and LargeST, compares against iTransformer, Time-Series-Library and Chronos, and reports MAE / RMSE / MAPE at 15/30/60 min together with detection latency (ms). If the hypothesis holds, operators get one model that forecasts and screens its own inputs. Short version: fewer silent failures. Code, attack scripts and splits will be public.
\end{abstract}
\begin{IEEEkeywords}
multimodal transformer, diffusion model, network traffic, false data injection, robust forecasting, anomaly detection
\end{IEEEkeywords}

\section{Introduction}
% Motivation: Smart \& sustainable transportation; gap: multimodal transformer x Smart \& sustainable transportation under attack.
% Contributions (3 bullets): model, trust head + threat model, open benchmark protocol.
Recent work \cite{aminshahidi2026edge,wang2026generalizing,yang2026lens,sensoy2026claim,hassidim2026secure} ...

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

\section{Method: ECOSCAN}
\begin{algorithm}[t]
\caption{ECOSCAN training loop}
\begin{algorithmic}[1]
  \State Ingest: windowed telemetry (sensor-level traffic state) + road/feeder graph snapshot G\_t.
  \State Temporal encoder: multimodal transformer fusing telemetry, maps and text per node (aligns time series, road-graph tokens and operator notes in one attention space).
  \State Spatial mixer: conditional diffusion generator (samples realistic scenario trajectories conditioned on graph context).
  \State Trust head: residual-consistency scorer s\_\omega comparing each node with its graph neighbours and its own forecast residual.
  \State Gated forecast: down-weight low-trust inputs; output multi-horizon quantiles.
  \State Adversarial curriculum: inner maximisation over false data injection, spoofing / sybil with budget \epsilon ramp.
  \State Operator report: forecast, flagged nodes, and an attribution trace per alert.
\end{algorithmic}
\end{algorithm}

\section{Experimental Setup}
% Datasets: METR-LA / PEMS-BAY; LargeST; Eclipse SUMO; VeReMi / VeReMi Extension
% Baselines: iTransformer; Time-Series-Library; Chronos
% Metrics: MAE / RMSE / MAPE at 15/30/60 min; transfer error to unseen city; inference latency per graph; detection latency (ms)

\begin{table}[t]
\centering
\caption{Closest prior work vs.\ ECOSCAN}
\begin{tabular}{p{2.6cm}p{2.6cm}p{2.6cm}}
\toprule
Prior work & What it does & Our difference \\
\midrule
    Enhanced Solar Power Forecasting and Anomaly Detection Using (2026) & Accurate photovoltaic power forecasting and anomaly detection are essential for decreasing & adds diffusion model, false data injection, spoofing / sybil; targets Smart \& sustainable  \\
    TimeDiT: General-purpose Diffusion Transformers for Time Ser (2024) & Foundation models, particularly Large Language Models (LLMs), have revolutionized text and & adds diffusion model, multimodal transformer, false data injection; targets Smart \& sustai \\
    Dual-Stream Time-Series Transformer-Based Encrypted Traffic  (2025) & We propose a Transformer-based data augmentation framework with a time-series dual-stream  & adds diffusion model, multimodal transformer, false data injection; targets Smart \& sustai \\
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
@article{aminshahidi2026edge,
  title = {{Edge-dominant heterogeneous graph neural networks for intensive care unit length-of-stay prediction: a retrospective cohort study using MIMIC-IV}},
  author = {Diba Aminshahidi and Hadi Zare and Soheila Molaei},
  year = {2026},
  journal = {Research Square},
  doi = {10.21203/rs.3.rs-10982955/v1},
  url = {https://doi.org/10.21203/rs.3.rs-10982955/v1}
}

@article{wang2026generalizing,
  title = {{Generalizing Multi-Modal Learning with Causal Complete Cause Discovery}},
  author = {Jingyao Wang and Wenwen Qiang and Jiahuan Zhou and Changwen Zheng and Hui Xiong and Gang Hua},
  year = {2026},
  journal = {IEEE Transactions on Pattern Analysis and Machine Intelligence},
  doi = {10.1109/tpami.2026.3760005},
  url = {https://doi.org/10.1109/tpami.2026.3760005}
}

@misc{yang2026lens,
  title = {{Lens-MoRE: Unified Image Generation and Editing with Sparse-to-Dense Post-Training}},
  author = {Qinhong Yang and Yanchen Dong and Xiuyu Wu and Sirui Zhang and Yunuo Chen and Jinjing Zhao and Dong Chen and Fangyun Wei and Tianyi Wei and Ziyu Wan and Dongdong Chen and Ji Li and others},
  year = {2026},
  eprint = {2612.05807},
  archivePrefix = {arXiv},
  howpublished = {arXiv},
  doi = {10.48550/arxiv.2612.05807},
  url = {https://arxiv.org/abs/2612.05807}
}

@article{sensoy2026claim,
  title = {{Claim-Level Evaluation and Discriminative Verification for Chest X-Ray Report Generation}},
  author = {Levent Sensoy and Murat Şensoy},
  year = {2026},
  journal = {Diagnostics},
  doi = {10.3390/diagnostics16234106},
  url = {https://doi.org/10.3390/diagnostics16234106}
}

@misc{hassidim2026secure,
  title = {{A Secure, End-to-End Encrypted Protocol for Item Tracking via BLE Beacons}},
  author = {Avinatan Hassidim and David Lazarov and Yossi Matias and Moti Yung},
  year = {2026},
  eprint = {2612.05430},
  archivePrefix = {arXiv},
  howpublished = {arXiv},
  doi = {10.48550/arxiv.2612.05430},
  url = {https://arxiv.org/abs/2612.05430}
}

@misc{evans2026roll,
  title = {{Don't Roll the DiCE: Diffusion Certificates for Error Detection in Single-Shot Fringe Projection Profilometry}},
  author = {Rhys Evans and Siddhartha Mishra and Sam Van der Jeught},
  year = {2026},
  eprint = {2612.05368},
  archivePrefix = {arXiv},
  howpublished = {arXiv},
  doi = {10.48550/arxiv.2612.05368},
  url = {https://arxiv.org/abs/2612.05368}
}

@misc{ikeda2026evegoimu,
  title = {{EvEgoIMU: Event-based Egocentric-Inertial 3D Human Motion Capture}},
  author = {Wataru Ikeda and Ryosuke Hori and Mariko Isogawa and Vladislav Golyanik},
  year = {2026},
  eprint = {2612.06320},
  archivePrefix = {arXiv},
  howpublished = {arXiv},
  doi = {10.48550/arxiv.2612.06320},
  url = {https://arxiv.org/abs/2612.06320}
}

@misc{anon2026joint,
  title = {{Joint statement from OpenAI and Anthropic on recent advances in cryptography}},
  author = {Anonymous},
  year = {2026},
  howpublished = {OpenAI blog},
  url = {https://openai.com/index/joint-statement-recent-advances-cryptography}
}

@misc{dongre2026editableworlds,
  title = {{EditableWorlds: Editing Infinite Diffusion Worlds Without Retraining}},
  author = {Vardhan Dongre and Chirag Jitendra Chandnani and Songwen Chen and Ryan A. Rossi and John Reid and Dilek Zeynep Hakkani-Tür},
  year = {2026},
  eprint = {2612.05581},
  archivePrefix = {arXiv},
  howpublished = {arXiv},
  doi = {10.48550/arxiv.2612.05581},
  url = {https://arxiv.org/abs/2612.05581}
}

@misc{antonelli2026evaluating,
  title = {{Evaluating Enterprise Agents From the Traces They Leave}},
  author = {Lorenzo Antonelli and Negar Arabzadeh and Mert Cemri and Andrea Ermellino and Emmanuele Lacavalla and Leonardo Martini and Andrea Rossi and Stella Rubini and Fabrizio Silvestri and Gabriele Tolomei and Fabian Triefenbach and Shuyi Yang},
  year = {2026},
  eprint = {2612.05459},
  archivePrefix = {arXiv},
  howpublished = {arXiv},
  doi = {10.48550/arxiv.2612.05459},
  url = {https://arxiv.org/abs/2612.05459}
}

@misc{anon2026sierra,
  title = {{Sierra completes 3 months of work in 2 days with Codex}},
  author = {Anonymous},
  year = {2026},
  howpublished = {OpenAI blog},
  url = {https://openai.com/business/customer-stories/sierra-internal-ai-codex}
}

@article{menicocci2026exponential,
  title = {{The Exponential Human — Seven Catastrophes AI Is Building. Seven Alternatives That Already Exist. And an Invitation.}},
  author = {quintilio menicocci and Claude},
  year = {2026},
  journal = {Zenodo (CERN European Organization for Nuclear Research)},
  doi = {10.5281/zenodo.24839044},
  url = {https://doi.org/10.5281/zenodo.24839044}
}

@article{peng2026enhanced,
  title = {{Enhanced Solar Power Forecasting and Anomaly Detection Using Multimodal Data from Inverter-Level Power Generation and Plant-Level Sensor Readings}},
  author = {Xiaojun Peng and Guoli You and Naigen Li and 孙彦萍 and Menglin Cui},
  year = {2026},
  journal = {Eksploatacja i Niezawodnosc - Maintenance and Reliability},
  doi = {10.17531/ein/242350},
  url = {https://doi.org/10.17531/ein/242350}
}

@misc{cao2024timedit,
  title = {{TimeDiT: General-purpose Diffusion Transformers for Time Series Foundation Model}},
  author = {Defu Cao and Wen Ye and Yizhou Zhang and Yan Liu},
  year = {2024},
  howpublished = {arXiv},
  doi = {10.48550/arxiv.2409.02322},
  url = {http://arxiv.org/abs/2409.02322}
}

@article{choi2025dual,
  title = {{Dual-Stream Time-Series Transformer-Based Encrypted Traffic Data Augmentation Framework}},
  author = {Daeho Choi and Yeog Kim and Changhoon Lee and Kiwook Sohn},
  year = {2025},
  journal = {Applied Sciences},
  doi = {10.3390/app15189879},
  url = {https://doi.org/10.3390/app15189879}
}
```

---
Machine-readable handoff: [`state/latest_plan.json`](https://raw.githubusercontent.com/faysalchowdhoury/scholar-radar/main/state/latest_plan.json). Figures/tables → `scholar-viz`; prose refinement → `scholar-humanize`.
