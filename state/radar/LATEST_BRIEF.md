# Scholar Radar Daily Brief: 2026-12-10

> 293 new works screened (openalex: 129, arxiv: 200, semantic_scholar: 100, crossref: 50, rss: 16). Profile: *ML for Smart & Sustainable Transportation and Grid-Interactive Cyber-Physical Systems*. Gap selected: **foundation model × Smart & sustainable transportation** (gap score 6.512).

## 1. Working Title & Target Venues

**AEGIS-ST: Attack-Aware Foundation-Model Forecasting with Language-Model Context for Network Traffic under Network Intrusions**

Target venues: IEEE T-ITS, KDD, NeurIPS, Transportation Research Part C, IEEE S&P, ACM CCS

## 2. Structured Abstract Draft

- **Background.** Road-network forecasting models are evaluated on a handful of small benchmarks and break when sensors churn, the graph changes, or the model must transfer to a new city.
- **Gap.** Recent foundation model work is aimed at language and generic benchmarks, not at the sensor-level traffic state under attack. Today's crawl surfaced "GUAVA: GUiding Adaptation to Virtually Any Modality" (NVIDIA), which shows the foundation model family moving fast. Of the 293 new papers we screened, none pairs foundation models with network traffic.
- **Method.** We propose AEGIS-ST. It couples a pretrained time-series foundation model with lightweight adapters, which reuses a model pretrained on billions of time points and adapts it with a few thousand parameters, with an LLM-conditioned forecaster that conditions numeric forecasts on retrieved event descriptions. A residual-consistency head flags nodes whose readings stop agreeing with their graph neighbours, so the forecaster can down-weight them online. Training mixes clean data with intrusion and privacy inference perturbations drawn from an explicit threat model.
- **Evaluation.** The protocol uses METR-LA / PEMS-BAY and LargeST, compares against Chronos, TimesFM and Moirai (uni2ts), and reports MAE / RMSE / MAPE at 15/30/60 min together with detection latency (ms).
- **Contribution.** If the hypothesis holds, operators get one model that forecasts and screens its own inputs. Short version: fewer silent failures. Code, attack scripts and splits will be public.

**Full paragraph:**

Road-network forecasting models are evaluated on a handful of small benchmarks and break when sensors churn, the graph changes, or the model must transfer to a new city. Recent foundation model work is aimed at language and generic benchmarks, not at the sensor-level traffic state under attack. Today's crawl surfaced "GUAVA: GUiding Adaptation to Virtually Any Modality" (NVIDIA), which shows the foundation model family moving fast. Of the 293 new papers we screened, none pairs foundation models with network traffic. We propose AEGIS-ST. It couples a pretrained time-series foundation model with lightweight adapters, which reuses a model pretrained on billions of time points and adapts it with a few thousand parameters, with an LLM-conditioned forecaster that conditions numeric forecasts on retrieved event descriptions. A residual-consistency head flags nodes whose readings stop agreeing with their graph neighbours, so the forecaster can down-weight them online. Training mixes clean data with intrusion and privacy inference perturbations drawn from an explicit threat model. The protocol uses METR-LA / PEMS-BAY and LargeST, compares against Chronos, TimesFM and Moirai (uni2ts), and reports MAE / RMSE / MAPE at 15/30/60 min together with detection latency (ms). If the hypothesis holds, operators get one model that forecasts and screens its own inputs. Short version: fewer silent failures. Code, attack scripts and splits will be public.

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
6. Adversarial curriculum: inner maximisation over intrusion, privacy inference with budget $\epsilon$ ramp.
7. Operator report: forecast, flagged nodes, and an attribution trace per alert.

```text
telemetry + G_t ──► temporal encoder ──► spatial mixer ──► trust head ──► gated quantile forecast
                          ▲                                   │
                          └──── adversarial curriculum ◄──────┘ (inner max over threat set Δ)
```

## 5. Novelty Differentiation Table

Reverse-literature check (live, query: `foundation model large language model network traffic intrusion robust forecasting anomaly detection`, 14 candidates). Minimum novelty distance: **0.94** → clear.

| # | Closest Prior Work | What It Does | Stated Gap | Our Proposed Method | Novelty Distance |
|---|---|---|---|---|---|
| 1 | [Time-Series Foundation Models for ISP Traffic Forecasting](https://doi.org/10.1109/noms69089.2026.11668147) (2026) | Accurate network-traffic forecasting enables proactive capacity planning and anomaly detection in Internet Service Provider (ISP) networks | No stated limitation; method uses foundation model | adds large language model, privacy inference; targets Smart & sustainable transportation; joint TSFM+LLM forecasting with an online trust head trained against an explicit threat model | 0.94 |
| 2 | [Forecasting anomalies in network traffic](https://doi.org/10.15587/1729-4061.2025.326779) (2025) | The increasing volume of traffic, growing number of connections in telecommunication networks, and rising number of mobile devices place significant demands on network providers | No stated limitation; method uses a conventional pipeline | adds foundation model, large language model, privacy inference; targets Smart & sustainable transportation; joint TSFM+LLM forecasting with an online trust head trained against an explicit threat model | 0.957 |
| 3 | [A Survey of Large Language Models for Traffic Forecasting: Methods and Applications](https://doi.org/10.1109/tbdata.2026.3668685) (2026) | Large Language Models (LLMs) have achieved prominent success in various applications, driven by their foundational capabilities and strong generalization potential | This survey identifies three key limitations of current works: (1) LLM-based traffic models face practical deployment hurdles; (2) there lacks a unified benchmark across various applications; (3) resident privacy protec… | adds foundation model, intrusion, privacy inference; targets Smart & sustainable transportation; joint TSFM+LLM forecasting with an online trust head trained against an explicit threat model | 0.966 |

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
| 1 | Optimal co-planning of a distribution network and electric vehicle charging stations with a parking-attendant service us | Zhen Wang, Zhi-Hua Wu, Cheng Chen et al. | [doi:10.1016/j.est.2026.126119](https://www.semanticscholar.org/paper/1f742f03b5a4dc07cbff40a1f859c7b8586e1b7b) | – | Touches ev charging-load forecasting & grid resilience (score 0.54). |
| 2 | Vista: A Detect-then-Verify Framework for Zero-Shot Multivariate Time Series Anomaly Detection | Yichun Wang, Minghua Ma, Hang Dong et al. (Microsoft Research) | [arXiv:2612.12423](https://arxiv.org/abs/2612.12423) | – | From microsoft research; uses large language model; touches v2x / cyber-physical security; threat model: intrusion (score 0.50). |
| 3 | RecScale: Stack Less, Loop More for Parameter-Efficient Scaling in Sequential Recommendation | Yuqing Liu, Huiyuan Chen, Jingru Cheng et al. (Amazon Science, Stanford University) | [arXiv:2612.12107](https://arxiv.org/abs/2612.12107) | [GitHub](https://github.com/KevinC2015/RecScale) | From amazon science, stanford university; uses state space model; code released (score 0.49). |
| 4 | Advanced AI-enabled data-centric digital twins for smart grid intelligence and resilience: A systematic review | Mohammad Yasin Arafat, Asif Karim, Jamshid Aghaei et al. | [doi:10.1016/j.cosrev.2026.101104](https://doi.org/10.1016/j.cosrev.2026.101104) | – | Touches ev charging-load forecasting & grid resilience (score 0.49). |
| 5 | Revalidating KCrPDTA for aqueous redox flow batteries | Graham Kimbell, Qirui Liu, Jeonghoon Ahn et al. (ETH Zurich) | [doi:10.1039/d6eb00156d](https://doi.org/10.1039/d6eb00156d) | – | From eth zurich; touches predictive energy & emissions modeling (score 0.48). |
| 6 | How much water and electricity does AI use? |  (OpenAI) | [blog](https://openai.com/index/how-much-water-and-electricity-does-ai-use) | – | From openai; touches predictive energy & emissions modeling; same-day lab release (score 0.48). |
| 7 | Learning Semantic and Co-engagement Aware Embedding for Item-to-Item Recommendation | Jingbing Wang, Zihan Liu, Yan Yan et al. (Meta FAIR) | [doi:10.48550/arxiv.2612.10396](https://arxiv.org/abs/2612.10396) | – | From meta fair; uses large language model, multimodal transformer; touches smart & sustainable transportation (score 0.48). |
| 8 | NXDirection: Bringing the NX-bit to the Residual Stream | Tamás Vörös (NVIDIA) | [doi:10.48550/arxiv.2612.11013](https://arxiv.org/abs/2612.11013) | – | From nvidia; uses large language model; touches v2x / cyber-physical security; threat model: prompt injection / jailbreak (score 0.48). |
| 9 | Cyber-Physical Resilience Planning of EV Fast Charging Feeders with Distributed BESS Adequacy under Control Latency and  | Tien-Khai Nguyen, Trong-Nghia Le, Behnaz Papari et al. | [arXiv:2612.13447](https://arxiv.org/abs/2612.13447) | – | Touches ev charging-load forecasting & grid resilience (score 0.47). |
| 10 | LoopDistill: Student-Aware Knowledge Distillation for Looped Language Models | Yucheng Zhang, Yuhang Zhou, Bo Peng et al. (Meta FAIR) | [arXiv:2612.12385](https://arxiv.org/abs/2612.12385) | – | From meta fair; uses large language model, transformer; touches smart & sustainable transportation (score 0.47). |
| 11 | Residency Is Not Enough: Where Agent Prompts Lose the Prefix Cache, and What the Serving Layer Can Recover | Abhishek Malvankar, Paul Castro (IBM Research) | [doi:10.48550/arxiv.2612.11419](https://arxiv.org/abs/2612.11419) | – | From ibm research; uses large language model; touches smart & sustainable transportation (score 0.47). |
| 12 | RoboCodeVerse: Scaling Sim-Verified Articulated Assets as Code for Robot Manipulation | Ziyao Zeng, Xinlei Yu, Yipeng Gao et al. (Google DeepMind, Meta FAIR) | [doi:10.48550/arxiv.2612.10470](https://arxiv.org/abs/2612.10470) | – | From google deepmind, meta fair; uses multimodal transformer; touches smart & sustainable transportation (score 0.47). |

## 8. Trend Radar

- **Emerging keyphrases:** data, learning, training, language, control, systems, accuracy, time, reasoning, test, evidence, design
- **Architectures today:** large language model (80), multimodal transformer (35), llm agent (26), transformer (21), reinforcement learning (15), foundation model (12), diffusion model (8), retrieval-augmented generation (5)
- **Threat models today:** intrusion (5), privacy inference (4), prompt injection / jailbreak (3)
- **Datasets mentioned:** DOTAv2 (1), COCO (1), Norwegian (1), CoVL-QA (1), EAV (1), Error Detection (1)
- **Cluster** (281 papers): data, learning, training, language, control, systems
- **Stated limitations / future-work hooks:**
  - *Network Composition of Local Neural Operators for Predicting Power System Dynami*: "Power system dynamic surrogate models that have an accurate dynamic safety prediction under given system topology may fail to generalize to a new topology."
  - *Forth-and-Back: Experiential Learning for Self-Evolving Agents through Back-Prop*: "To address these limitations, we propose Forth-and-Back, an experiential learning framework for self-evolving agents."
  - *Successful Trajectories Are Not Enough: Understanding Model-Dependent RL in Comp*: "Reinforcement learning with verifiable rewards (RLVR) has substantially advanced language model reasoning, yet identifying base models with greater RL potential remains challenging."
  - *Successful Trajectories Are Not Enough: Understanding Model-Dependent RL in Comp*: "Similar limitations in Qwen2.5-Instruct further suggest that coordination-related RL learnability may be difficult to improve through post-training alone."
- **Ranked cross-domain gaps:**
  - foundation model × Smart & sustainable transportation: score 6.512 (12 arch papers, 45 domain papers, 0 at the intersection)
  - multimodal transformer × EV charging-load forecasting & grid resilience: score 5.7 (35 arch papers, 16 domain papers, 0 at the intersection)
  - foundation model × EV charging-load forecasting & grid resilience: score 5.7 (12 arch papers, 16 domain papers, 0 at the intersection)
  - foundation model × V2X / cyber-physical security: score 5.7 (12 arch papers, 16 domain papers, 0 at the intersection)
  - multimodal transformer × Predictive energy & emissions modeling: score 5.582 (35 arch papers, 13 domain papers, 0 at the intersection)

## 9. Copy-Paste LaTeX Publication Outline

```latex
\documentclass[journal]{IEEEtran}
\usepackage{amsmath,amssymb,booktabs,graphicx,algorithm,algpseudocode,hyperref}
\title{AEGIS-ST: Attack-Aware Foundation-Model Forecasting with Language-Model Context for Network Traffic under Network Intrusions}
\author{Author Names\thanks{Affiliations.}}
\begin{document}
\maketitle
\begin{abstract}
Road-network forecasting models are evaluated on a handful of small benchmarks and break when sensors churn, the graph changes, or the model must transfer to a new city. Recent foundation model work is aimed at language and generic benchmarks, not at the sensor-level traffic state under attack. Today's crawl surfaced "GUAVA: GUiding Adaptation to Virtually Any Modality" (NVIDIA), which shows the foundation model family moving fast. Of the 293 new papers we screened, none pairs foundation models with network traffic. We propose AEGIS-ST. It couples a pretrained time-series foundation model with lightweight adapters, which reuses a model pretrained on billions of time points and adapts it with a few thousand parameters, with an LLM-conditioned forecaster that conditions numeric forecasts on retrieved event descriptions. A residual-consistency head flags nodes whose readings stop agreeing with their graph neighbours, so the forecaster can down-weight them online. Training mixes clean data with intrusion and privacy inference perturbations drawn from an explicit threat model. The protocol uses METR-LA / PEMS-BAY and LargeST, compares against Chronos, TimesFM and Moirai (uni2ts), and reports MAE / RMSE / MAPE at 15/30/60 min together with detection latency (ms). If the hypothesis holds, operators get one model that forecasts and screens its own inputs. Short version: fewer silent failures. Code, attack scripts and splits will be public.
\end{abstract}
\begin{IEEEkeywords}
foundation model, large language model, network traffic, intrusion, robust forecasting, anomaly detection
\end{IEEEkeywords}

\section{Introduction}
% Motivation: Smart \& sustainable transportation; gap: foundation model x Smart \& sustainable transportation under attack.
% Contributions (3 bullets): model, trust head + threat model, open benchmark protocol.
Recent work \cite{wang2027optimal,wang2026vista,liu2026recscale,arafat2027advanced,kimbell2026revalidating} ...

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

\section{Method: AEGIS-ST}
\begin{algorithm}[t]
\caption{AEGIS-ST training loop}
\begin{algorithmic}[1]
  \State Ingest: windowed telemetry (sensor-level traffic state) + road/feeder graph snapshot G\_t.
  \State Temporal encoder: pretrained time-series foundation model with lightweight adapters per node (reuses a model pretrained on billions of time points and adapts it with a few thousand parameters).
  \State Spatial mixer: LLM-conditioned forecaster (conditions numeric forecasts on retrieved event descriptions).
  \State Trust head: residual-consistency scorer s\_\omega comparing each node with its graph neighbours and its own forecast residual.
  \State Gated forecast: down-weight low-trust inputs; output multi-horizon quantiles.
  \State Adversarial curriculum: inner maximisation over intrusion, privacy inference with budget \epsilon ramp.
  \State Operator report: forecast, flagged nodes, and an attribution trace per alert.
\end{algorithmic}
\end{algorithm}

\section{Experimental Setup}
% Datasets: METR-LA / PEMS-BAY; LargeST; Eclipse SUMO; VeReMi / VeReMi Extension
% Baselines: Chronos; TimesFM; Moirai (uni2ts); Time-Series-Library
% Metrics: MAE / RMSE / MAPE at 15/30/60 min; transfer error to unseen city; inference latency per graph; detection latency (ms)

\begin{table}[t]
\centering
\caption{Closest prior work vs.\ AEGIS-ST}
\begin{tabular}{p{2.6cm}p{2.6cm}p{2.6cm}}
\toprule
Prior work & What it does & Our difference \\
\midrule
    Time-Series Foundation Models for ISP Traffic Forecasting (2026) & Accurate network-traffic forecasting enables proactive capacity planning and anomaly detec & adds large language model, privacy inference; targets Smart \& sustainable transportation;  \\
    Forecasting anomalies in network traffic (2025) & The increasing volume of traffic, growing number of connections in telecommunication netwo & adds foundation model, large language model, privacy inference; targets Smart \& sustainabl \\
    A Survey of Large Language Models for Traffic Forecasting: M (2026) & Large Language Models (LLMs) have achieved prominent success in various applications, driv & adds foundation model, intrusion, privacy inference; targets Smart \& sustainable transport \\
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
@article{wang2027optimal,
  title = {{Optimal co-planning of a distribution network and electric vehicle charging stations with a parking-attendant service using urban electric vehicle trajectory data}},
  author = {Zhen Wang and Zhi-Hua Wu and Cheng Chen and Yun-Fei Du},
  year = {2027},
  journal = {Journal of Energy Storage},
  doi = {10.1016/j.est.2026.126119},
  url = {https://www.semanticscholar.org/paper/1f742f03b5a4dc07cbff40a1f859c7b8586e1b7b}
}

@misc{wang2026vista,
  title = {{Vista: A Detect-then-Verify Framework for Zero-Shot Multivariate Time Series Anomaly Detection}},
  author = {Yichun Wang and Minghua Ma and Hang Dong and Qingwei Lin and Yingnong Dang and Dongmei Zhang and Saravan Rajmohan and K. Wang and Qi Zhang},
  year = {2026},
  eprint = {2612.12423},
  archivePrefix = {arXiv},
  howpublished = {arXiv},
  url = {https://arxiv.org/abs/2612.12423}
}

@misc{liu2026recscale,
  title = {{RecScale: Stack Less, Loop More for Parameter-Efficient Scaling in Sequential Recommendation}},
  author = {Yuqing Liu and Huiyuan Chen and Jingru Cheng and Geo Zhang and Philip S. Yu},
  year = {2026},
  eprint = {2612.12107},
  archivePrefix = {arXiv},
  howpublished = {arXiv},
  url = {https://arxiv.org/abs/2612.12107}
}

@article{arafat2027advanced,
  title = {{Advanced AI-enabled data-centric digital twins for smart grid intelligence and resilience: A systematic review}},
  author = {Mohammad Yasin Arafat and Asif Karim and Jamshid Aghaei and Suresh Thennadil and Sami Azam},
  year = {2027},
  journal = {Computer Science Review},
  doi = {10.1016/j.cosrev.2026.101104},
  url = {https://doi.org/10.1016/j.cosrev.2026.101104}
}

@article{kimbell2026revalidating,
  title = {{Revalidating KCrPDTA for aqueous redox flow batteries}},
  author = {Graham Kimbell and Qirui Liu and Jeonghoon Ahn and Camenisch Lina and Rohat Celik and Talia Echeverria and Baban Deep Virk and Corsin Battaglia and David Reber},
  year = {2026},
  journal = {EES batteries.},
  doi = {10.1039/d6eb00156d},
  url = {https://doi.org/10.1039/d6eb00156d}
}

@misc{anon2026much,
  title = {{How much water and electricity does AI use?}},
  author = {Anonymous},
  year = {2026},
  howpublished = {OpenAI blog},
  url = {https://openai.com/index/how-much-water-and-electricity-does-ai-use}
}

@misc{wang2026learning,
  title = {{Learning Semantic and Co-engagement Aware Embedding for Item-to-Item Recommendation}},
  author = {Jingbing Wang and Zihan Liu and Yan Yan and Hongwei Wang and Guangtao Wang and Xia Zhang and Rui Luo and Yang Gao and Jiayi He and Jianyu Wang and Qi Guo and Xiangjun Fan and others},
  year = {2026},
  eprint = {2612.10396},
  archivePrefix = {arXiv},
  howpublished = {arXiv},
  doi = {10.48550/arxiv.2612.10396},
  url = {https://arxiv.org/abs/2612.10396}
}

@misc{vrs2026nxdirection,
  title = {{NXDirection: Bringing the NX-bit to the Residual Stream}},
  author = {Tamás Vörös},
  year = {2026},
  eprint = {2612.11013},
  archivePrefix = {arXiv},
  howpublished = {arXiv},
  doi = {10.48550/arxiv.2612.11013},
  url = {https://arxiv.org/abs/2612.11013}
}

@misc{nguyen2026cyber,
  title = {{Cyber-Physical Resilience Planning of EV Fast Charging Feeders with Distributed BESS Adequacy under Control Latency and Readiness Requirements}},
  author = {Tien-Khai Nguyen and Trong-Nghia Le and Behnaz Papari and Thi-Minh-Chau Le and Hoang-Minh-Vu Nguyen and Viet-Anh Truong},
  year = {2026},
  eprint = {2612.13447},
  archivePrefix = {arXiv},
  howpublished = {arXiv eess.SY},
  url = {https://arxiv.org/abs/2612.13447}
}

@misc{zhang2026loopdistill,
  title = {{LoopDistill: Student-Aware Knowledge Distillation for Looped Language Models}},
  author = {Yucheng Zhang and Yuhang Zhou and Bo Peng and Yifan Wu and Zhuokai Zhao and Serena Li and Bruno Ribeiro and Lizhu Zhang and Mingyi Wang},
  year = {2026},
  eprint = {2612.12385},
  archivePrefix = {arXiv},
  howpublished = {arXiv},
  url = {https://arxiv.org/abs/2612.12385}
}

@misc{malvankar2026residency,
  title = {{Residency Is Not Enough: Where Agent Prompts Lose the Prefix Cache, and What the Serving Layer Can Recover}},
  author = {Abhishek Malvankar and Paul Castro},
  year = {2026},
  eprint = {2612.11419},
  archivePrefix = {arXiv},
  howpublished = {arXiv},
  doi = {10.48550/arxiv.2612.11419},
  url = {https://arxiv.org/abs/2612.11419}
}

@misc{zeng2026robocodeverse,
  title = {{RoboCodeVerse: Scaling Sim-Verified Articulated Assets as Code for Robot Manipulation}},
  author = {Ziyao Zeng and Xinlei Yu and Yipeng Gao and Zeqing Wang and Xiatao Sun and Hao Wang and Shenyuan Gao and Ziyu Guo and Yuan Tian and Zihan Wang and Fengyu Yang and Renrui Zhang and others},
  year = {2026},
  eprint = {2612.10470},
  archivePrefix = {arXiv},
  howpublished = {arXiv},
  doi = {10.48550/arxiv.2612.10470},
  url = {https://arxiv.org/abs/2612.10470}
}

@article{liu2026time,
  title = {{Time-Series Foundation Models for ISP Traffic Forecasting}},
  author = {Fan Liu and Behrooz Farkiani and Patrick Crowley},
  year = {2026},
  journal = {IEEE/IFIP Network Operations and Management Symposium (NOMS)},
  doi = {10.1109/noms69089.2026.11668147},
  url = {https://doi.org/10.1109/noms69089.2026.11668147}
}

@article{zhumay2025forecasting,
  title = {{Forecasting anomalies in network traffic}},
  author = {Inkar Zhumay and Kymyssay Tumanbayeva and Katipa Chezhimbayeva and Kuat Kalibek},
  year = {2025},
  journal = {Eastern-European Journal of Enterprise Technologies},
  doi = {10.15587/1729-4061.2025.326779},
  url = {https://doi.org/10.15587/1729-4061.2025.326779}
}

@article{long2026survey,
  title = {{A Survey of Large Language Models for Traffic Forecasting: Methods and Applications}},
  author = {Qingqing Long and Shuai Liu and Ning Cao and Zhicheng Ren and Xiao Luo and Wei Ju},
  year = {2026},
  journal = {IEEE Transactions on Big Data},
  doi = {10.1109/tbdata.2026.3668685},
  url = {https://doi.org/10.1109/tbdata.2026.3668685}
}
```

---
Machine-readable handoff: [`state/latest_plan.json`](https://raw.githubusercontent.com/faysalchowdhoury/scholar-radar/main/state/latest_plan.json). Figures/tables → `scholar-viz`; prose refinement → `scholar-humanize`.
