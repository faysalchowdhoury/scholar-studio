# Scholar Radar Daily Brief: 2027-01-01

> 228 new works screened (openalex: 189, arxiv: 200, semantic_scholar: 100, crossref: 50, rss: 0). Profile: *ML for Smart & Sustainable Transportation and Grid-Interactive Cyber-Physical Systems*. Gap selected: **foundation model × Smart & sustainable transportation** (gap score 5.97).

## 1. Working Title & Target Venues

**FLOWSENTRY: Attack-Aware Foundation-Model Forecasting with Language-Model Context for Network Traffic under Spoofing and Sybil Attacks**

Target venues: IEEE T-ITS, KDD, NeurIPS, Transportation Research Part C, IEEE S&P, ACM CCS

## 2. Structured Abstract Draft

- **Background.** Road-network forecasting models are evaluated on a handful of small benchmarks and break when sensors churn, the graph changes, or the model must transfer to a new city.
- **Gap.** Recent foundation model work is aimed at language and generic benchmarks, not at the sensor-level traffic state under attack. Today's crawl surfaced "A robust deep scale-aware feature learning system for enhanced background subtraction" (Microsoft Research), which shows the foundation model family moving fast. Of the 228 new papers we screened, none pairs foundation models with network traffic.
- **Method.** We propose FLOWSENTRY. It couples a pretrained time-series foundation model with lightweight adapters, which reuses a model pretrained on billions of time points and adapts it with a few thousand parameters, with an LLM-conditioned forecaster that conditions numeric forecasts on retrieved event descriptions. A residual-consistency head flags nodes whose readings stop agreeing with their graph neighbours, so the forecaster can down-weight them online. Training mixes clean data with spoofing / sybil and adversarial examples perturbations drawn from an explicit threat model.
- **Evaluation.** The protocol uses METR-LA / PEMS-BAY and LargeST, compares against Chronos, TimesFM and Moirai (uni2ts), and reports MAE / RMSE / MAPE at 15/30/60 min together with detection latency (ms).
- **Contribution.** If the hypothesis holds, operators get one model that forecasts and screens its own inputs. Short version: fewer silent failures. Code, attack scripts and splits will be public.

**Full paragraph:**

Road-network forecasting models are evaluated on a handful of small benchmarks and break when sensors churn, the graph changes, or the model must transfer to a new city. Recent foundation model work is aimed at language and generic benchmarks, not at the sensor-level traffic state under attack. Today's crawl surfaced "A robust deep scale-aware feature learning system for enhanced background subtraction" (Microsoft Research), which shows the foundation model family moving fast. Of the 228 new papers we screened, none pairs foundation models with network traffic. We propose FLOWSENTRY. It couples a pretrained time-series foundation model with lightweight adapters, which reuses a model pretrained on billions of time points and adapts it with a few thousand parameters, with an LLM-conditioned forecaster that conditions numeric forecasts on retrieved event descriptions. A residual-consistency head flags nodes whose readings stop agreeing with their graph neighbours, so the forecaster can down-weight them online. Training mixes clean data with spoofing / sybil and adversarial examples perturbations drawn from an explicit threat model. The protocol uses METR-LA / PEMS-BAY and LargeST, compares against Chronos, TimesFM and Moirai (uni2ts), and reports MAE / RMSE / MAPE at 15/30/60 min together with detection latency (ms). If the hypothesis holds, operators get one model that forecasts and screens its own inputs. Short version: fewer silent failures. Code, attack scripts and splits will be public.

*Keywords:* foundation model, large language model, network traffic, spoofing, robust forecasting, anomaly detection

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
6. Adversarial curriculum: inner maximisation over spoofing / sybil, adversarial examples with budget $\epsilon$ ramp.
7. Operator report: forecast, flagged nodes, and an attribution trace per alert.

```text
telemetry + G_t ──► temporal encoder ──► spatial mixer ──► trust head ──► gated quantile forecast
                          ▲                                   │
                          └──── adversarial curriculum ◄──────┘ (inner max over threat set Δ)
```

## 5. Novelty Differentiation Table

Reverse-literature check (live, query: `foundation model large language model network traffic spoofing robust forecasting anomaly detection`, 13 candidates). Minimum novelty distance: **0.951** → clear.

| # | Closest Prior Work | What It Does | Stated Gap | Our Proposed Method | Novelty Distance |
|---|---|---|---|---|---|
| 1 | [Network traffic foundation models: A systematic review](https://doi.org/10.1016/j.comnet.2026.111998) (2026) | Network Traffic Foundation Models (NT-FMs) aim to enable a “train-once, adapt-anywhere” paradigm for automated traffic management, yet current research remains fragmented | Taken together, these findings indicate that NT-FM development is feasible but currently constrained by data scale and transfer limitations. | adds large language model, adversarial examples, spoofing / sybil; targets Smart & sustainable transportation; joint TSFM+LLM forecasting with an online trust head trained against an explicit threat model | 0.951 |
| 2 | [Representation Learning for Content-Sensitive Anomaly Detection in Industrial Networks](http://arxiv.org/abs/2205.08953) (2022) | Using a convGRU-based autoencoder, this thesis proposes a framework to learn spatial-temporal aspects of raw network traffic in an unsupervised and protocol-agnostic manner | No stated limitation; method uses a conventional pipeline | adds foundation model, large language model, adversarial examples; targets Smart & sustainable transportation; joint TSFM+LLM forecasting with an online trust head trained against an explicit threat model | 0.96 |
| 3 | [LLM-Driven Cross-Flow Modeling for Network Attack Traffic Detection](https://doi.org/10.32604/cmes.2026.083972) (2026) | In Future Mobile Internet and convergence application scenarios, existing network attack traffic detection methods are insufficient in characterizing cross-flow correlations and structural dependencies during the attack… | No stated limitation; method uses large language model, transformer | adds foundation model, adversarial examples, spoofing / sybil; targets Smart & sustainable transportation; joint TSFM+LLM forecasting with an online trust head trained against an explicit threat model | 0.964 |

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
| 1 | SAGEflex: A Platform for Scalable Agent-based Grid-Edge Flexibility | Yihong Zhou, Dylan Cope, Hongtai Zeng et al. (University of Oxford) | [arXiv:2612.49421](https://arxiv.org/abs/2612.49421) | – | From university of oxford; uses llm agent; touches ev charging-load forecasting & grid resilience (score 0.55). |
| 2 | Task-Bound, Claim-Rich Authentication for Agent-to-Agent Communication | Debora Comparin, Yonatan Arguello, Paul Sydney Orozco et al. (Google Research, UC Berkeley) | [doi:10.48550/arxiv.2612.48473](https://arxiv.org/abs/2612.48473) | – | From google research, uc berkeley; uses large language model, llm agent; touches v2x / cyber-physical security (score 0.49). |
| 3 | What Must an Agent Know Before Switching Tools? Certified Recovery after Partial Batch Execution | Jiapeng Li (Microsoft Research) | [doi:10.48550/arxiv.2612.47799](https://arxiv.org/abs/2612.47799) | – | From microsoft research; uses large language model; touches ev charging-load forecasting & grid resilience (score 0.49). |
| 4 | When Does a Tool-Using Agent Probe Again? A Falsifiable Black-Box Test of Circuit-Breaker Behavior in a Single-Configura | Jiapeng Li (Microsoft Research) | [doi:10.48550/arxiv.2612.48064](https://arxiv.org/abs/2612.48064) | – | From microsoft research; uses large language model, llm agent; touches smart & sustainable transportation (score 0.47). |
| 5 | Lost in Translation: Text Message Spoofing via Email | Sumanth Rao, Ye Shu, Stefan Savage et al. (Carnegie Mellon University) | [doi:10.1145/3878439.3878444](https://doi.org/10.1145/3878439.3878444) | – | From carnegie mellon university; touches v2x / cyber-physical security; threat model: spoofing / sybil (score 0.47). |
| 6 | IAU: Assisting the CPU for Next-Generation Multi-Million-IOPS NVMe SSDs | Yunhua Fang, Rui Xie, Asad Ul Haq et al. (IBM Research) | [arXiv:2612.49615](https://arxiv.org/abs/2612.49615) | [GitHub](https://github.com/fangyunh/IAU) | From ibm research; code released (score 0.45). |
| 7 | Teaching Video Agents When and Where to Look with Counterfactual Information Gain | Yijie Ding, Yuxiao Qu, Gunjan Dhanuka et al. (Carnegie Mellon University) | [doi:10.48550/arxiv.2612.48290](https://arxiv.org/abs/2612.48290) | [GitHub](https://github.com/Jamesding000/CIGO) | From carnegie mellon university; uses llm agent, reinforcement learning; code released (score 0.45). |
| 8 | ARM-FAT: Adaptive veRtex Mixup Federated Adversarial Training Against Adversarial Attacks | Eyüpcan Çelik, Mehmet Kemal Güllü | [arXiv:2612.51060](https://arxiv.org/abs/2612.51060) | [GitHub](https://github.com/Skyress1/ARM-FAT) | Uses federated learning; touches v2x / cyber-physical security; threat model: adversarial examples; code released (score 0.45). |
| 9 | FullStackArena: Evaluating Browser Agents in Dynamic and Temporally Evolving Full-Stack Environments | Jiaheng Lu, Xian Wang, Chuyue Wang et al. (NVIDIA) | [arXiv:2612.49404](https://arxiv.org/abs/2612.49404) | – | From nvidia; touches smart & sustainable transportation (score 0.43). |
| 10 | Multimodal Retrieval-Augmented Generation for Interactive Product Assembly Assistance: A Vision-Language Approach | Nithesh Gudipuri, Kiran Thirumalaichery Dhakshinamoorthy, Anusha Mukka et al. (Meta FAIR) | [doi:10.57159/jcmm.5.6.261057](https://doi.org/10.57159/jcmm.5.6.261057) | – | From meta fair; uses large language model, multimodal transformer (score 0.43). |
| 11 | A Comprehensive Survey on Graphs, LLMs and Agents: From Graph Learning to Graph Engineering | Suxue Ma, Charų C. Aggarwal, João Manuel Portela da Gama et al. (IBM Research) | [doi:10.53941/tgina.2027.100008](https://doi.org/10.53941/tgina.2027.100008) | – | From ibm research; uses large language model (score 0.43). |
| 12 | Discovering Covert Group-Conditional Behavior in LLMs | Ian Rios-Sialer, 王娥丽, Adegoke Olubusi (Google DeepMind) | [arXiv:2612.49353](https://arxiv.org/abs/2612.49353) | – | From google deepmind; uses large language model (score 0.42). |

## 8. Trend Radar

- **Emerging keyphrases:** language, learning, agents, reasoning, training, data, accuracy, evaluation, test, points, benchmarks, fixed
- **Architectures today:** large language model (88), llm agent (23), multimodal transformer (19), reinforcement learning (16), transformer (15), retrieval-augmented generation (7), foundation model (7), mixture of experts (5)
- **Threat models today:** spoofing / sybil (1), adversarial examples (1), intrusion (1), data poisoning / backdoor (1), jamming / DoS (1), privacy inference (1)
- **Datasets mentioned:** DROID (1), Physics-IQ (1), Vul4C (1), PMO (1), AI4I 2020 (1), SciLineage (1)
- **Cluster** (220 papers): language, learning, agents, reasoning, training, data
- **Stated limitations / future-work hooks:**
  - *When Does Scheduling Help? Rules, Fixed Periods and a Learning Agent for Delta-C*: "The findings are limited to this simulator, whose links never fail, and make no claim about deployed systems."
  - *Many-Legged Morphology Enables Dynamic Robotic Climbing*: "Despite substantial progress, at the kilogram scale, combining terrestrial versatility with simplicity in mechanics and control remains challenging."
  - *Verified and Learned State Writing for Few-Step Flow-Map Language Models*: "Distilled flow-map models are used as drafters in speculative decoding of autoregressive models and as few-step generators, and both uses are limited by this endpoint: in speculative decoding, all branches of the verific"
  - *Behavioral Model Disagreement for Black-Box Test Input Prioritization of Deep Ne*: "These findings demonstrate the potential and limitations of learning from a black box's own predictions to guide testing without human-labeled training data."
- **Ranked cross-domain gaps:**
  - foundation model × Smart & sustainable transportation: score 5.97 (7 arch papers, 24 domain papers, 0 at the intersection)
  - multimodal transformer × V2X / cyber-physical security: score 5.582 (19 arch papers, 13 domain papers, 0 at the intersection)
  - foundation model × V2X / cyber-physical security: score 5.582 (7 arch papers, 13 domain papers, 0 at the intersection)
  - multimodal transformer × EV charging-load forecasting & grid resilience: score 5.349 (19 arch papers, 8 domain papers, 0 at the intersection)
  - foundation model × EV charging-load forecasting & grid resilience: score 5.349 (7 arch papers, 8 domain papers, 0 at the intersection)

## 9. Copy-Paste LaTeX Publication Outline

```latex
\documentclass[journal]{IEEEtran}
\usepackage{amsmath,amssymb,booktabs,graphicx,algorithm,algpseudocode,hyperref}
\title{FLOWSENTRY: Attack-Aware Foundation-Model Forecasting with Language-Model Context for Network Traffic under Spoofing and Sybil Attacks}
\author{Author Names\thanks{Affiliations.}}
\begin{document}
\maketitle
\begin{abstract}
Road-network forecasting models are evaluated on a handful of small benchmarks and break when sensors churn, the graph changes, or the model must transfer to a new city. Recent foundation model work is aimed at language and generic benchmarks, not at the sensor-level traffic state under attack. Today's crawl surfaced "A robust deep scale-aware feature learning system for enhanced background subtraction" (Microsoft Research), which shows the foundation model family moving fast. Of the 228 new papers we screened, none pairs foundation models with network traffic. We propose FLOWSENTRY. It couples a pretrained time-series foundation model with lightweight adapters, which reuses a model pretrained on billions of time points and adapts it with a few thousand parameters, with an LLM-conditioned forecaster that conditions numeric forecasts on retrieved event descriptions. A residual-consistency head flags nodes whose readings stop agreeing with their graph neighbours, so the forecaster can down-weight them online. Training mixes clean data with spoofing / sybil and adversarial examples perturbations drawn from an explicit threat model. The protocol uses METR-LA / PEMS-BAY and LargeST, compares against Chronos, TimesFM and Moirai (uni2ts), and reports MAE / RMSE / MAPE at 15/30/60 min together with detection latency (ms). If the hypothesis holds, operators get one model that forecasts and screens its own inputs. Short version: fewer silent failures. Code, attack scripts and splits will be public.
\end{abstract}
\begin{IEEEkeywords}
foundation model, large language model, network traffic, spoofing, robust forecasting, anomaly detection
\end{IEEEkeywords}

\section{Introduction}
% Motivation: Smart \& sustainable transportation; gap: foundation model x Smart \& sustainable transportation under attack.
% Contributions (3 bullets): model, trust head + threat model, open benchmark protocol.
Recent work \cite{zhou2026sageflex,comparin2026task,li2026what,li2026when,rao2026lost} ...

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

\section{Method: FLOWSENTRY}
\begin{algorithm}[t]
\caption{FLOWSENTRY training loop}
\begin{algorithmic}[1]
  \State Ingest: windowed telemetry (sensor-level traffic state) + road/feeder graph snapshot G\_t.
  \State Temporal encoder: pretrained time-series foundation model with lightweight adapters per node (reuses a model pretrained on billions of time points and adapts it with a few thousand parameters).
  \State Spatial mixer: LLM-conditioned forecaster (conditions numeric forecasts on retrieved event descriptions).
  \State Trust head: residual-consistency scorer s\_\omega comparing each node with its graph neighbours and its own forecast residual.
  \State Gated forecast: down-weight low-trust inputs; output multi-horizon quantiles.
  \State Adversarial curriculum: inner maximisation over spoofing / sybil, adversarial examples with budget \epsilon ramp.
  \State Operator report: forecast, flagged nodes, and an attribution trace per alert.
\end{algorithmic}
\end{algorithm}

\section{Experimental Setup}
% Datasets: METR-LA / PEMS-BAY; LargeST; Eclipse SUMO; VeReMi / VeReMi Extension
% Baselines: Chronos; TimesFM; Moirai (uni2ts); Time-Series-Library
% Metrics: MAE / RMSE / MAPE at 15/30/60 min; transfer error to unseen city; inference latency per graph; detection latency (ms)

\begin{table}[t]
\centering
\caption{Closest prior work vs.\ FLOWSENTRY}
\begin{tabular}{p{2.6cm}p{2.6cm}p{2.6cm}}
\toprule
Prior work & What it does & Our difference \\
\midrule
    Network traffic foundation models: A systematic review (2026) & Network Traffic Foundation Models (NT-FMs) aim to enable a “train-once, adapt-anywhere” pa & adds large language model, adversarial examples, spoofing / sybil; targets Smart \& sustain \\
    Representation Learning for Content-Sensitive Anomaly Detect (2022) & Using a convGRU-based autoencoder, this thesis proposes a framework to learn spatial-tempo & adds foundation model, large language model, adversarial examples; targets Smart \& sustain \\
    LLM-Driven Cross-Flow Modeling for Network Attack Traffic De (2026) & In Future Mobile Internet and convergence application scenarios, existing network attack t & adds foundation model, adversarial examples, spoofing / sybil; targets Smart \& sustainable \\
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
@misc{zhou2026sageflex,
  title = {{SAGEflex: A Platform for Scalable Agent-based Grid-Edge Flexibility}},
  author = {Yihong Zhou and Dylan Cope and Hongtai Zeng and Abhishek Dasgupta and James Briant and Jakob Nicolaus Foerster and Thomas Morstyn},
  year = {2026},
  eprint = {2612.49421},
  archivePrefix = {arXiv},
  howpublished = {arXiv},
  url = {https://arxiv.org/abs/2612.49421}
}

@misc{comparin2026task,
  title = {{Task-Bound, Claim-Rich Authentication for Agent-to-Agent Communication}},
  author = {Debora Comparin and Yonatan Arguello and Paul Sydney Orozco and ward duchamps and Viswanath S Chirravuri and Mike Smith and Antoine Larmanjat},
  year = {2026},
  eprint = {2612.48473},
  archivePrefix = {arXiv},
  howpublished = {arXiv},
  doi = {10.48550/arxiv.2612.48473},
  url = {https://arxiv.org/abs/2612.48473}
}

@misc{li2026what,
  title = {{What Must an Agent Know Before Switching Tools? Certified Recovery after Partial Batch Execution}},
  author = {Jiapeng Li},
  year = {2026},
  eprint = {2612.47799},
  archivePrefix = {arXiv},
  howpublished = {arXiv},
  doi = {10.48550/arxiv.2612.47799},
  url = {https://arxiv.org/abs/2612.47799}
}

@misc{li2026when,
  title = {{When Does a Tool-Using Agent Probe Again? A Falsifiable Black-Box Test of Circuit-Breaker Behavior in a Single-Configuration Pilot}},
  author = {Jiapeng Li},
  year = {2026},
  eprint = {2612.48064},
  archivePrefix = {arXiv},
  howpublished = {arXiv},
  doi = {10.48550/arxiv.2612.48064},
  url = {https://arxiv.org/abs/2612.48064}
}

@article{rao2026lost,
  title = {{Lost in Translation: Text Message Spoofing via Email}},
  author = {Sumanth Rao and Ye Shu and Stefan Savage and Aaron Schulman and Geoff Voelker and Enze Liu},
  year = {2026},
  journal = {GetMobile: Mobile Computing and Communications},
  doi = {10.1145/3878439.3878444},
  url = {https://doi.org/10.1145/3878439.3878444}
}

@misc{fang2026assisting,
  title = {{IAU: Assisting the CPU for Next-Generation Multi-Million-IOPS NVMe SSDs}},
  author = {Yunhua Fang and Rui Xie and Asad Ul Haq and Linsen Ma and Kaoutar El Maghraoui and Naigang Wang and Meng Wang and Tong Zhang},
  year = {2026},
  eprint = {2612.49615},
  archivePrefix = {arXiv},
  howpublished = {arXiv},
  url = {https://arxiv.org/abs/2612.49615}
}

@misc{ding2026teaching,
  title = {{Teaching Video Agents When and Where to Look with Counterfactual Information Gain}},
  author = {Yijie Ding and Yuxiao Qu and Gunjan Dhanuka and Yonatan Bisk and Leena Mathur},
  year = {2026},
  eprint = {2612.48290},
  archivePrefix = {arXiv},
  howpublished = {arXiv},
  doi = {10.48550/arxiv.2612.48290},
  url = {https://arxiv.org/abs/2612.48290}
}

@misc{elik2026adaptive,
  title = {{ARM-FAT: Adaptive veRtex Mixup Federated Adversarial Training Against Adversarial Attacks}},
  author = {Eyüpcan Çelik and Mehmet Kemal Güllü},
  year = {2026},
  eprint = {2612.51060},
  archivePrefix = {arXiv},
  howpublished = {arXiv cs.LG},
  url = {https://arxiv.org/abs/2612.51060}
}

@misc{lu2026fullstackarena,
  title = {{FullStackArena: Evaluating Browser Agents in Dynamic and Temporally Evolving Full-Stack Environments}},
  author = {Jiaheng Lu and Xian Wang and Chuyue Wang and Shrishti Roy and Colin Zhao and Sidharth Sankhe and Xuting Liu and Spyros Pavlatos and Linh Phan and Vincent Liu},
  year = {2026},
  eprint = {2612.49404},
  archivePrefix = {arXiv},
  howpublished = {arXiv},
  url = {https://arxiv.org/abs/2612.49404}
}

@article{gudipuri2026multimodal,
  title = {{Multimodal Retrieval-Augmented Generation for Interactive Product Assembly Assistance: A Vision-Language Approach}},
  author = {Nithesh Gudipuri and Kiran Thirumalaichery Dhakshinamoorthy and Anusha Mukka and Tanvi Mittal and Tapan Upadhyay and Anand Kumar Pandey and Malathy Batumalay and Pavan Hiremath},
  year = {2026},
  journal = {Journal of Computers Mechanical and Management},
  doi = {10.57159/jcmm.5.6.261057},
  url = {https://doi.org/10.57159/jcmm.5.6.261057}
}

@article{ma2027comprehensive,
  title = {{A Comprehensive Survey on Graphs, LLMs and Agents: From Graph Learning to Graph Engineering}},
  author = {Suxue Ma and Charų C. Aggarwal and João Manuel Portela da Gama and Nitesh V. Chawla and Jia Wu and Philip S. Yu},
  year = {2027},
  journal = {Transactions on Graph Intelligence and Network Applications},
  doi = {10.53941/tgina.2027.100008},
  url = {https://doi.org/10.53941/tgina.2027.100008}
}

@misc{riossialer2026discovering,
  title = {{Discovering Covert Group-Conditional Behavior in LLMs}},
  author = {Ian Rios-Sialer and 王娥丽 and Adegoke Olubusi},
  year = {2026},
  eprint = {2612.49353},
  archivePrefix = {arXiv},
  howpublished = {arXiv},
  url = {https://arxiv.org/abs/2612.49353}
}

@article{prezjove2026network,
  title = {{Network traffic foundation models: A systematic review}},
  author = {Rubén Pérez-Jove and Cristian Robert Munteanu and Julián Dorado and Alejandro Pazos and José M. Vázquez-Naya},
  year = {2026},
  journal = {Computer Networks},
  doi = {10.1016/j.comnet.2026.111998},
  url = {https://doi.org/10.1016/j.comnet.2026.111998}
}

@misc{kopp2022representation,
  title = {{Representation Learning for Content-Sensitive Anomaly Detection in Industrial Networks}},
  author = {Fabian Malte Kopp},
  year = {2022},
  howpublished = {arXiv},
  doi = {10.48550/arxiv.2205.08953},
  url = {http://arxiv.org/abs/2205.08953}
}

@article{huang2026driven,
  title = {{LLM-Driven Cross-Flow Modeling for Network Attack Traffic Detection}},
  author = {Aoran Huang and Sinuo Zhang and Haoxiang Zhu and Xiaojing Fan and Huachun Zhou},
  year = {2026},
  journal = {Computer Modeling in Engineering \& Sciences},
  doi = {10.32604/cmes.2026.083972},
  url = {https://doi.org/10.32604/cmes.2026.083972}
}
```

---
Machine-readable handoff: [`state/latest_plan.json`](https://raw.githubusercontent.com/faysalchowdhoury/scholar-radar/main/state/latest_plan.json). Figures/tables → `scholar-viz`; prose refinement → `scholar-humanize`.
