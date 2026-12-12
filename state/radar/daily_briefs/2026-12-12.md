# Scholar Radar Daily Brief: 2026-12-12

> 79 new works screened (openalex: 138, arxiv: 200, semantic_scholar: 100, crossref: 50, rss: 20). Profile: *ML for Smart & Sustainable Transportation and Grid-Interactive Cyber-Physical Systems*. Gap selected: **foundation model × Smart & sustainable transportation** (gap score 5.349).

## 1. Working Title & Target Venues

**ECOSCAN: Attack-Aware Foundation-Model Forecasting with Language-Model Context for Network Traffic under Prompt Injection**

Target venues: IEEE T-ITS, KDD, NeurIPS, Transportation Research Part C, IEEE S&P, ACM CCS

## 2. Structured Abstract Draft

- **Background.** Road-network forecasting models are evaluated on a handful of small benchmarks and break when sensors churn, the graph changes, or the model must transfer to a new city.
- **Gap.** Recent foundation model work is aimed at language and generic benchmarks, not at the sensor-level traffic state under attack. Today's crawl surfaced "ASAP-3R: Towards Training-Free Extreme Sparsity in Geometric Foundation Models" (Carnegie Mellon University), which shows the foundation model family moving fast. Of the 79 new papers we screened, none pairs foundation models with network traffic.
- **Method.** We propose ECOSCAN. It couples a pretrained time-series foundation model with lightweight adapters, which reuses a model pretrained on billions of time points and adapts it with a few thousand parameters, with an LLM-conditioned forecaster that conditions numeric forecasts on retrieved event descriptions. A residual-consistency head flags nodes whose readings stop agreeing with their graph neighbours, so the forecaster can down-weight them online. Training mixes clean data with prompt injection / jailbreak and intrusion perturbations drawn from an explicit threat model.
- **Evaluation.** The protocol uses METR-LA / PEMS-BAY and LargeST, compares against Chronos, TimesFM and Moirai (uni2ts), and reports MAE / RMSE / MAPE at 15/30/60 min together with detection latency (ms).
- **Contribution.** If the hypothesis holds, operators get one model that forecasts and screens its own inputs. Short version: fewer silent failures. Code, attack scripts and splits will be public.

**Full paragraph:**

Road-network forecasting models are evaluated on a handful of small benchmarks and break when sensors churn, the graph changes, or the model must transfer to a new city. Recent foundation model work is aimed at language and generic benchmarks, not at the sensor-level traffic state under attack. Today's crawl surfaced "ASAP-3R: Towards Training-Free Extreme Sparsity in Geometric Foundation Models" (Carnegie Mellon University), which shows the foundation model family moving fast. Of the 79 new papers we screened, none pairs foundation models with network traffic. We propose ECOSCAN. It couples a pretrained time-series foundation model with lightweight adapters, which reuses a model pretrained on billions of time points and adapts it with a few thousand parameters, with an LLM-conditioned forecaster that conditions numeric forecasts on retrieved event descriptions. A residual-consistency head flags nodes whose readings stop agreeing with their graph neighbours, so the forecaster can down-weight them online. Training mixes clean data with prompt injection / jailbreak and intrusion perturbations drawn from an explicit threat model. The protocol uses METR-LA / PEMS-BAY and LargeST, compares against Chronos, TimesFM and Moirai (uni2ts), and reports MAE / RMSE / MAPE at 15/30/60 min together with detection latency (ms). If the hypothesis holds, operators get one model that forecasts and screens its own inputs. Short version: fewer silent failures. Code, attack scripts and splits will be public.

*Keywords:* foundation model, large language model, network traffic, prompt injection, robust forecasting, anomaly detection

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
6. Adversarial curriculum: inner maximisation over prompt injection / jailbreak, intrusion with budget $\epsilon$ ramp.
7. Operator report: forecast, flagged nodes, and an attribution trace per alert.

```text
telemetry + G_t ──► temporal encoder ──► spatial mixer ──► trust head ──► gated quantile forecast
                          ▲                                   │
                          └──── adversarial curriculum ◄──────┘ (inner max over threat set Δ)
```

## 5. Novelty Differentiation Table

Reverse-literature check (live, query: `foundation model large language model network traffic prompt injection robust forecasting anomaly detection`, 14 candidates). Minimum novelty distance: **0.952** → clear.

| # | Closest Prior Work | What It Does | Stated Gap | Our Proposed Method | Novelty Distance |
|---|---|---|---|---|---|
| 1 | [An Empirical Evaluation of Prompt Injection Detection and Refusal-Usefulness Tradeoffs Usi](https://doi.org/10.63575/cia.2025.30205) (2025) | Prompt injection is a leading security risk for large language model (LLM) applications because adversaries can embed instructions that override system intent, exfiltrate hidden prompts, or trigger unsafe tool use | No stated limitation; method uses large language model, llm agent | adds foundation model, intrusion; targets Smart & sustainable transportation; joint TSFM+LLM forecasting with an online trust head trained against an explicit threat model | 0.952 |
| 2 | [A Survey of Deep Learning and Foundation Models for Time Series Forecasting](http://arxiv.org/abs/2401.13912) (2024) | Deep Learning has been successfully applied to many application domains, yet its advantages have been slow to emerge for time series forecasting | No stated limitation; method uses foundation model, graph neural network, large language model, transformer | adds intrusion, prompt injection / jailbreak; targets Smart & sustainable transportation; joint TSFM+LLM forecasting with an online trust head trained against an explicit threat model | 0.965 |
| 3 | [Large Language Model-Driven Federated Learning Framework for Adaptive Traffic Forecasting ](https://www.jaair.org/index.php/home/article/view/126) (2026) | Next-generation wireless networks will operate in highly dynamic, heterogeneous, and ultra-dense environments that demand real-time traffic forecasting for resource allocation, energy optimization, and quality-of-servic… | No stated limitation; method uses federated learning, large language model, multimodal transformer | adds foundation model, intrusion, prompt injection / jailbreak; targets Smart & sustainable transportation; joint TSFM+LLM forecasting with an online trust head trained against an explicit threat model | 0.966 |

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
| 1 | White shark optimizer with graph attention-aware fusion network approach for energy management of renewable energy sourc | Rajasekaran Stanislaus, Mary Beula Aron, Jeyasudha S et al. | [doi:10.1016/j.epsr.2026.114637](https://doi.org/10.1016/j.epsr.2026.114637) | – | Uses graph neural network; touches ev charging-load forecasting & grid resilience (score 0.56). |
| 2 | The impact of technology nonlinearities on capacity expansion models and a tractable linear formulation | Federica Iannucci, Ruaridh Macdonald (MIT, ETH Zurich) | [doi:10.48550/arxiv.2612.15343](https://arxiv.org/abs/2612.15343) | – | From mit, eth zurich; touches predictive energy & emissions modeling (score 0.56). |
| 3 | Easing power grid congestion |  (Google DeepMind) | [blog](https://deepmind.google/blog/canos-pst-and-canos-switch-easing-power-grid-congestion/) | – | From google deepmind; touches ev charging-load forecasting & grid resilience; same-day lab release (score 0.52). |
| 4 | Complex Problem Solving in Large Language Models: A Statistical Control Survey and Diagnostic Framework | Jiazhang Cai, Tao Wang, Ruidong Zhang et al. (Stanford University, Carnegie Mellon University) | [doi:10.21203/rs.3.rs-11052427/v1](https://doi.org/10.21203/rs.3.rs-11052427/v1) | – | From stanford university, carnegie mellon university; uses large language model; touches smart & sustainable transportation (score 0.51). |
| 5 | Frame Attention: Frame-Aware Sparse Attention for Efficient Video Diffusion | Jusen Du, Yuyang Zhao, Yu Cheng et al. (NVIDIA, MIT) | [arXiv:2612.16349](https://arxiv.org/abs/2612.16349) | [GitHub](https://github.com/JusenD/FrameAttention) | From nvidia, mit; uses transformer; code released (score 0.51). |
| 6 | Anomalous API Request Detection using LLM-Assisted Factorized Naive Bayes | Amir Mukeri, Ramesh Dhanalakota, Himanshu Gupta et al. (Microsoft Research) | [doi:10.48550/arxiv.2612.15320](https://arxiv.org/abs/2612.15320) | – | From microsoft research; uses large language model; touches v2x / cyber-physical security (score 0.50). |
| 7 | UNAGI: An Operational Framework for Measuring Developer Performance in Agentic Coding | Alexandra Savelieva, Dimitra Emmanouilidou, Billy Dickson et al. (Microsoft Research) | [arXiv:2612.16094](https://arxiv.org/abs/2612.16094) | – | From microsoft research; uses llm agent; touches predictive energy & emissions modeling (score 0.49). |
| 8 | Static Benchmarks Are Not Enough: The Need for Dynamic, Adversarial Evaluation of PHI-Handling Medical Agents | Harini Dandu, Varun Vankineni (Georgia Tech) | [doi:10.48550/arxiv.2612.15167](https://arxiv.org/abs/2612.15167) | – | From georgia tech; touches v2x / cyber-physical security; threat model: prompt injection / jailbreak (score 0.48). |
| 9 | Loom: Workflow-Aware Network Scheduling for Agentic LLM Pipelines | Mingyu Kang, Seoyun Yun (Stanford University) | [arXiv:2612.15709](https://arxiv.org/abs/2612.15709) | – | From stanford university; uses large language model, llm agent; touches smart & sustainable transportation (score 0.47). |
| 10 | OmniSG: Omni-modal Scene Graph Parser | Yue Zhang, Yixin Yan, Shengqiong Wu (University of Oxford) | [arXiv:2612.16466](https://arxiv.org/abs/2612.16466) | [GitHub](https://github.com/scene-graph/OmniSG) | From university of oxford; uses large language model, multimodal transformer; code released (score 0.47). |
| 11 | ASAP-3R: Towards Training-Free Extreme Sparsity in Geometric Foundation Models | Ryan Lu, Yuchen Zhang, Jianing Yang et al. (Carnegie Mellon University) | [doi:10.48550/arxiv.2612.14391](https://arxiv.org/abs/2612.14391) | – | From carnegie mellon university; uses foundation model; touches ev charging-load forecasting & grid resilience (score 0.47). |
| 12 | BAE: Machine Translation Evaluation Beyond Semantic Adequacy | Ching Wing Kwok, Yichen Lu, Yuxuan Wang et al. (Carnegie Mellon University, UIUC) | [arXiv:2612.15964](https://arxiv.org/abs/2612.15964) | [GitHub](https://github.com/SeleiXi/BAE) | From carnegie mellon university, uiuc; uses large language model; code released (score 0.47). |

## 8. Trend Radar

- **Emerging keyphrases:** learning, language, data, visual, agents, video, evidence, training, evaluation, research, reasoning, semantic
- **Architectures today:** large language model (26), multimodal transformer (14), llm agent (11), reinforcement learning (5), foundation model (2), diffusion model (2), graph neural network (1), transformer (1)
- **Threat models today:** prompt injection / jailbreak (2), intrusion (2)
- **Datasets mentioned:** SVG-Stack (1)
- **Cluster** (74 papers): learning, language, data, visual, agents, video
- **Stated limitations / future-work hooks:**
  - *Complex Problem Solving in Large Language Models: A Statistical Control Survey a*: "This perspective clarifies what current methods estimate and control, what remains uncontrolled, and why reliable validation, targeted recovery, calibrated uncertainty, and matched-budget evaluation are central open prob"
  - *BAE: Machine Translation Evaluation Beyond Semantic Adequacy*: "Evaluating overall translation quality beyond semantic adequacy remains challenging."
  - *A Kresling Origami Locomotor with Adaptive Control for Granular Terrain Mobility*: "To address this limitation, we develop a slip-aware adaptive control law that adjusts the locomotion gait in response to changing terrain conditions while exploiting the underlying mechanical properties of the Kresling m"
  - *A Benchmark for Zero-Shot Temporal Action Detection with Multimodal Large Langua*: "Although general-purpose multimodal large language models (MLLMs) can readily summarize video content, their ability to produce precise, event-level annotations directly remains underexplored."
- **Ranked cross-domain gaps:**
  - foundation model × Smart & sustainable transportation: score 5.349 (2 arch papers, 8 domain papers, 0 at the intersection)
  - multimodal transformer × Smart & sustainable transportation: score 5.349 (14 arch papers, 8 domain papers, 0 at the intersection)
  - foundation model × V2X / cyber-physical security: score 5.1 (2 arch papers, 4 domain papers, 0 at the intersection)
  - foundation model × Predictive energy & emissions modeling: score 5.1 (2 arch papers, 4 domain papers, 0 at the intersection)
  - multimodal transformer × EV charging-load forecasting & grid resilience: score 5.1 (14 arch papers, 4 domain papers, 0 at the intersection)

## 9. Copy-Paste LaTeX Publication Outline

```latex
\documentclass[journal]{IEEEtran}
\usepackage{amsmath,amssymb,booktabs,graphicx,algorithm,algpseudocode,hyperref}
\title{ECOSCAN: Attack-Aware Foundation-Model Forecasting with Language-Model Context for Network Traffic under Prompt Injection}
\author{Author Names\thanks{Affiliations.}}
\begin{document}
\maketitle
\begin{abstract}
Road-network forecasting models are evaluated on a handful of small benchmarks and break when sensors churn, the graph changes, or the model must transfer to a new city. Recent foundation model work is aimed at language and generic benchmarks, not at the sensor-level traffic state under attack. Today's crawl surfaced "ASAP-3R: Towards Training-Free Extreme Sparsity in Geometric Foundation Models" (Carnegie Mellon University), which shows the foundation model family moving fast. Of the 79 new papers we screened, none pairs foundation models with network traffic. We propose ECOSCAN. It couples a pretrained time-series foundation model with lightweight adapters, which reuses a model pretrained on billions of time points and adapts it with a few thousand parameters, with an LLM-conditioned forecaster that conditions numeric forecasts on retrieved event descriptions. A residual-consistency head flags nodes whose readings stop agreeing with their graph neighbours, so the forecaster can down-weight them online. Training mixes clean data with prompt injection / jailbreak and intrusion perturbations drawn from an explicit threat model. The protocol uses METR-LA / PEMS-BAY and LargeST, compares against Chronos, TimesFM and Moirai (uni2ts), and reports MAE / RMSE / MAPE at 15/30/60 min together with detection latency (ms). If the hypothesis holds, operators get one model that forecasts and screens its own inputs. Short version: fewer silent failures. Code, attack scripts and splits will be public.
\end{abstract}
\begin{IEEEkeywords}
foundation model, large language model, network traffic, prompt injection, robust forecasting, anomaly detection
\end{IEEEkeywords}

\section{Introduction}
% Motivation: Smart \& sustainable transportation; gap: foundation model x Smart \& sustainable transportation under attack.
% Contributions (3 bullets): model, trust head + threat model, open benchmark protocol.
Recent work \cite{stanislaus2027white,iannucci2026impact,anon2026easing,cai2026complex,du2026frame} ...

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
  \State Adversarial curriculum: inner maximisation over prompt injection / jailbreak, intrusion with budget \epsilon ramp.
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
    An Empirical Evaluation of Prompt Injection Detection and Re (2025) & Prompt injection is a leading security risk for large language model (LLM) applications be & adds foundation model, intrusion; targets Smart \& sustainable transportation; joint TSFM+L \\
    A Survey of Deep Learning and Foundation Models for Time Ser (2024) & Deep Learning has been successfully applied to many application domains, yet its advantage & adds intrusion, prompt injection / jailbreak; targets Smart \& sustainable transportation;  \\
    Large Language Model-Driven Federated Learning Framework for (2026) & Next-generation wireless networks will operate in highly dynamic, heterogeneous, and ultra & adds foundation model, intrusion, prompt injection / jailbreak; targets Smart \& sustainabl \\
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
@article{stanislaus2027white,
  title = {{White shark optimizer with graph attention-aware fusion network approach for energy management of renewable energy sources in the smart grid}},
  author = {Rajasekaran Stanislaus and Mary Beula Aron and Jeyasudha S and Muruganantham Balakrishnan},
  year = {2027},
  journal = {Electric Power Systems Research},
  doi = {10.1016/j.epsr.2026.114637},
  url = {https://doi.org/10.1016/j.epsr.2026.114637}
}

@misc{iannucci2026impact,
  title = {{The impact of technology nonlinearities on capacity expansion models and a tractable linear formulation}},
  author = {Federica Iannucci and Ruaridh Macdonald},
  year = {2026},
  eprint = {2612.15343},
  archivePrefix = {arXiv},
  howpublished = {arXiv},
  doi = {10.48550/arxiv.2612.15343},
  url = {https://arxiv.org/abs/2612.15343}
}

@misc{anon2026easing,
  title = {{Easing power grid congestion}},
  author = {Anonymous},
  year = {2026},
  howpublished = {Google DeepMind blog},
  url = {https://deepmind.google/blog/canos-pst-and-canos-switch-easing-power-grid-congestion/}
}

@article{cai2026complex,
  title = {{Complex Problem Solving in Large Language Models: A Statistical Control Survey and Diagnostic Framework}},
  author = {Jiazhang Cai and Tao Wang and Ruidong Zhang and Siyuan Li and Terry Ma and Luyang Fang and Haoran Lu and Huimin Cheng and Yingchuan Zhang and Shushan Wu and Rui Xie and Lin Tang and others},
  year = {2026},
  journal = {Research Square},
  doi = {10.21203/rs.3.rs-11052427/v1},
  url = {https://doi.org/10.21203/rs.3.rs-11052427/v1}
}

@misc{du2026frame,
  title = {{Frame Attention: Frame-Aware Sparse Attention for Efficient Video Diffusion}},
  author = {Jusen Du and Yuyang Zhao and Yu Cheng and Song Han and Han Cai},
  year = {2026},
  eprint = {2612.16349},
  archivePrefix = {arXiv},
  howpublished = {arXiv},
  url = {https://arxiv.org/abs/2612.16349}
}

@misc{mukeri2026anomalous,
  title = {{Anomalous API Request Detection using LLM-Assisted Factorized Naive Bayes}},
  author = {Amir Mukeri and Ramesh Dhanalakota and Himanshu Gupta and Rakesh Mishra},
  year = {2026},
  eprint = {2612.15320},
  archivePrefix = {arXiv},
  howpublished = {arXiv},
  doi = {10.48550/arxiv.2612.15320},
  url = {https://arxiv.org/abs/2612.15320}
}

@misc{savelieva2026unagi,
  title = {{UNAGI: An Operational Framework for Measuring Developer Performance in Agentic Coding}},
  author = {Alexandra Savelieva and Dimitra Emmanouilidou and Billy Dickson and Ivan Tashev},
  year = {2026},
  eprint = {2612.16094},
  archivePrefix = {arXiv},
  howpublished = {arXiv},
  url = {https://arxiv.org/abs/2612.16094}
}

@misc{dandu2026static,
  title = {{Static Benchmarks Are Not Enough: The Need for Dynamic, Adversarial Evaluation of PHI-Handling Medical Agents}},
  author = {Harini Dandu and Varun Vankineni},
  year = {2026},
  eprint = {2612.15167},
  archivePrefix = {arXiv},
  howpublished = {arXiv},
  doi = {10.48550/arxiv.2612.15167},
  url = {https://arxiv.org/abs/2612.15167}
}

@misc{kang2026loom,
  title = {{Loom: Workflow-Aware Network Scheduling for Agentic LLM Pipelines}},
  author = {Mingyu Kang and Seoyun Yun},
  year = {2026},
  eprint = {2612.15709},
  archivePrefix = {arXiv},
  howpublished = {arXiv},
  url = {https://arxiv.org/abs/2612.15709}
}

@misc{zhang2026omnisg,
  title = {{OmniSG: Omni-modal Scene Graph Parser}},
  author = {Yue Zhang and Yixin Yan and Shengqiong Wu},
  year = {2026},
  eprint = {2612.16466},
  archivePrefix = {arXiv},
  howpublished = {arXiv},
  url = {https://arxiv.org/abs/2612.16466}
}

@misc{lu2026asap,
  title = {{ASAP-3R: Towards Training-Free Extreme Sparsity in Geometric Foundation Models}},
  author = {Ryan Lu and Yuchen Zhang and Jianing Yang and Wenshan Wang and Joyce Chai and Sebastian Scherer},
  year = {2026},
  eprint = {2612.14391},
  archivePrefix = {arXiv},
  howpublished = {arXiv},
  doi = {10.48550/arxiv.2612.14391},
  url = {https://arxiv.org/abs/2612.14391}
}

@misc{kwok2026machine,
  title = {{BAE: Machine Translation Evaluation Beyond Semantic Adequacy}},
  author = {Ching Wing Kwok and Yichen Lu and Yuxuan Wang and Beining Zhang and Wei Dai and Jiaen Liu and Bo Li and Yixu Huang and Bingxi Zhao and Jie Min and Shucheng Fang and Chen Chen},
  year = {2026},
  eprint = {2612.15964},
  archivePrefix = {arXiv},
  howpublished = {arXiv},
  url = {https://arxiv.org/abs/2612.15964}
}

@article{brooks2025empirical,
  title = {{An Empirical Evaluation of Prompt Injection Detection and Refusal-Usefulness Tradeoffs Using the deepset/prompt-injections Dataset}},
  author = {Daniel Brooks and Samuel Turner},
  year = {2025},
  journal = {Journal of Computing Innovations and Applications},
  doi = {10.63575/cia.2025.30205},
  url = {https://doi.org/10.63575/cia.2025.30205}
}

@misc{miller2024survey,
  title = {{A Survey of Deep Learning and Foundation Models for Time Series Forecasting}},
  author = {John Arthur Miller and Mohammed Aldosari and Farah Saeed and Nasid Habib Barna and Subas Rana and Ismailcem Budak Arpinar},
  year = {2024},
  howpublished = {arXiv},
  doi = {10.48550/arxiv.2401.13912},
  url = {http://arxiv.org/abs/2401.13912}
}

@misc{phillips2026large,
  title = {{Large Language Model-Driven Federated Learning Framework for Adaptive Traffic Forecasting in Next-Generation Wireless Networks}},
  author = {Jerome C. Phillips and Arthur Ortega and Matteo M. Reed},
  year = {2026},
  howpublished = {Journal of Advanced Artificial Intelligence Research},
  url = {https://www.jaair.org/index.php/home/article/view/126}
}
```

---
Machine-readable handoff: [`state/latest_plan.json`](https://raw.githubusercontent.com/faysalchowdhoury/scholar-radar/main/state/latest_plan.json). Figures/tables → `scholar-viz`; prose refinement → `scholar-humanize`.
