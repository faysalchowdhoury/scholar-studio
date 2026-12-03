# Scholar Radar Daily Brief: 2026-12-03

> 370 new works screened (openalex: 200, arxiv: 200, semantic_scholar: 100, crossref: 50, rss: 25). Profile: *ML for Smart & Sustainable Transportation and Grid-Interactive Cyber-Physical Systems*. Gap selected: **foundation model × Smart & sustainable transportation** (gap score 6.223).

## 1. Working Title & Target Venues

**FLOWSENTRY: Attack-Aware Foundation-Model Forecasting with Language-Model Context for Network Traffic under Network Intrusions**

Target venues: IEEE T-ITS, KDD, NeurIPS, Transportation Research Part C, IEEE S&P, ACM CCS

## 2. Structured Abstract Draft

- **Background.** Road-network forecasting models are evaluated on a handful of small benchmarks and break when sensors churn, the graph changes, or the model must transfer to a new city.
- **Gap.** Recent foundation model work is aimed at language and generic benchmarks, not at the sensor-level traffic state under attack. Today's crawl surfaced "Tabular Selective Attention" (University of Cambridge), which shows the foundation model family moving fast. Of the 370 new papers we screened, none pairs foundation models with network traffic.
- **Method.** We propose FLOWSENTRY. It couples a pretrained time-series foundation model with lightweight adapters, which reuses a model pretrained on billions of time points and adapts it with a few thousand parameters, with an LLM-conditioned forecaster that conditions numeric forecasts on retrieved event descriptions. A residual-consistency head flags nodes whose readings stop agreeing with their graph neighbours, so the forecaster can down-weight them online. Training mixes clean data with intrusion and prompt injection / jailbreak perturbations drawn from an explicit threat model.
- **Evaluation.** The protocol uses METR-LA / PEMS-BAY and LargeST, compares against Chronos, TimesFM and Moirai (uni2ts), and reports MAE / RMSE / MAPE at 15/30/60 min together with detection latency (ms).
- **Contribution.** If the hypothesis holds, operators get one model that forecasts and screens its own inputs. Short version: fewer silent failures. Code, attack scripts and splits will be public.

**Full paragraph:**

Road-network forecasting models are evaluated on a handful of small benchmarks and break when sensors churn, the graph changes, or the model must transfer to a new city. Recent foundation model work is aimed at language and generic benchmarks, not at the sensor-level traffic state under attack. Today's crawl surfaced "Tabular Selective Attention" (University of Cambridge), which shows the foundation model family moving fast. Of the 370 new papers we screened, none pairs foundation models with network traffic. We propose FLOWSENTRY. It couples a pretrained time-series foundation model with lightweight adapters, which reuses a model pretrained on billions of time points and adapts it with a few thousand parameters, with an LLM-conditioned forecaster that conditions numeric forecasts on retrieved event descriptions. A residual-consistency head flags nodes whose readings stop agreeing with their graph neighbours, so the forecaster can down-weight them online. Training mixes clean data with intrusion and prompt injection / jailbreak perturbations drawn from an explicit threat model. The protocol uses METR-LA / PEMS-BAY and LargeST, compares against Chronos, TimesFM and Moirai (uni2ts), and reports MAE / RMSE / MAPE at 15/30/60 min together with detection latency (ms). If the hypothesis holds, operators get one model that forecasts and screens its own inputs. Short version: fewer silent failures. Code, attack scripts and splits will be public.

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
6. Adversarial curriculum: inner maximisation over intrusion, prompt injection / jailbreak with budget $\epsilon$ ramp.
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
| 1 | [Time-Series Foundation Models for ISP Traffic Forecasting](https://doi.org/10.1109/noms69089.2026.11668147) (2026) | Accurate network-traffic forecasting enables proactive capacity planning and anomaly detection in Internet Service Provider (ISP) networks | No stated limitation; method uses foundation model | adds large language model, prompt injection / jailbreak; targets Smart & sustainable transportation; joint TSFM+LLM forecasting with an online trust head trained against an explicit threat model | 0.945 |
| 2 | [Forecasting anomalies in network traffic](https://doi.org/10.15587/1729-4061.2025.326779) (2025) | The increasing volume of traffic, growing number of connections in telecommunication networks, and rising number of mobile devices place significant demands on network providers | No stated limitation; method uses a conventional pipeline | adds foundation model, large language model, prompt injection / jailbreak; targets Smart & sustainable transportation; joint TSFM+LLM forecasting with an online trust head trained against an explicit threat model | 0.962 |
| 3 | [A Survey of Large Language Models for Traffic Forecasting: Methods and Applications](https://doi.org/10.1109/tbdata.2026.3668685) (2026) | Large Language Models (LLMs) have achieved prominent success in various applications, driven by their foundational capabilities and strong generalization potential | This survey identifies three key limitations of current works: (1) LLM-based traffic models face practical deployment hurdles; (2) there lacks a unified benchmark across various applications; (3) resident privacy protec… | adds foundation model, intrusion, prompt injection / jailbreak; targets Smart & sustainable transportation; joint TSFM+LLM forecasting with an online trust head trained against an explicit threat model | 0.969 |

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
| 1 | STeP: Solving Scientific Video Inverse Problems with Spatiotemporal Diffusion Priors | Bingliang Zhang, Zihui Wu, Berthy T. Feng et al. (OpenAI) | [doi:10.48550/arxiv.2504.07549](https://openreview.net/forum?id=WxLMAKnoRZ) | – | From openai; uses diffusion model; touches smart & sustainable transportation (score 0.55). |
| 2 | Greenhouse-gas emissions and the social cost of AI queries | Marc Conte, Djallel Bouneffouf, Daniel Kaffine et al. (IBM Research) | [doi:10.48550/arxiv.2611.40350](https://arxiv.org/abs/2611.40350) | – | From ibm research; touches predictive energy & emissions modeling (score 0.54). |
| 3 | Self-Evolve Safely: Quantifying and Mitigating Misevolution in Multimodal Agents with Uncertainty and Intent | Tarık Ege Bilsel, Ekin Şahin, Ender Enes Tan et al. (MIT) | [doi:10.48550/arxiv.2612.02376](https://arxiv.org/abs/2612.02376) | [GitHub](https://github.com/ADAPT-sea/self-evolve-safely) | From mit; uses multimodal transformer; touches smart & sustainable transportation; code released (score 0.54). |
| 4 | Enabling Denoising Score Matching Type Training for Manifold Diffusion Model via Momentum and Splitting | Lingkai Kong, Yuchen Zhu, Tao Molei (Georgia Tech) | [arXiv:2612.02640](https://arxiv.org/abs/2612.02640) | [GitHub](https://github.com/konglk1203/SplittingDiffusion) | From georgia tech; uses diffusion model; touches smart & sustainable transportation; code released (score 0.52). |
| 5 | Evaluating and Improving Concept Prediction Models for Histopathological Discovery | Julius Hense, Daniel C. Castro, Shruthi Bannur et al. (Microsoft Research, MIT) | [doi:10.48550/arxiv.2612.02224](https://arxiv.org/abs/2612.02224) | [GitHub](https://github.com/microsoft/HistoConceptBench) | From microsoft research, mit; uses large language model, multimodal transformer; code released (score 0.51). |
| 6 | Sintered Copper Particles as a Porous Current Collector to Achieve Extreme Fast‐Charging in Lithium‐Ion Batteries | Angela Cai, Huayue Ai, Yoshiaki Suzuki et al. (Stanford University) | [doi:10.1002/aenm.71580](https://doi.org/10.1002/aenm.71580) | – | From stanford university; touches predictive energy & emissions modeling (score 0.51). |
| 7 | CONMAN: Steering LLM Agent Actions via Contrastive World Model Manipulation | Haoyu He, Fengqing Jiang, Radha Poovendran et al. (University of Washington) | [arXiv:2612.03051](https://arxiv.org/abs/2612.03051) | – | From university of washington; uses large language model, llm agent; touches v2x / cyber-physical security; threat model: data poisoning / backdoor (score 0.51). |
| 8 | Does Positional Encoding Matter for Semantic ID-based Generative Recommendation? | Yuqing Liu, Huiyuan Chen, Jingru Cheng et al. (Amazon Science, Stanford University) | [doi:10.48550/arxiv.2611.40349](https://arxiv.org/abs/2611.40349) | [GitHub](https://github.com/KevinC2015/SimPos) | From amazon science, stanford university; uses transformer; code released (score 0.51). |
| 9 | Elastic Sketch under Random Stationary Streams: Limiting Behavior and Near-Optimal Configuration | Younes Ben Mazziane, Vinay Kumar B. R., Othmane Marfoq (Meta FAIR) | [doi:10.1145/3857366](https://doi.org/10.1145/3857366) | – | From meta fair; touches smart & sustainable transportation (score 0.49). |
| 10 | JARVIS-Bench: Benchmarking Personal Intelligence Agents on Long-Horizon Real-User Daily Traces | Weizhi Zhang, Wei-Chieh Huang, Yueqing Liang et al. (Google Research, Amazon Science) | [doi:10.48550/arxiv.2611.40844](https://arxiv.org/abs/2611.40844) | – | From google research, amazon science; uses large language model, llm agent; touches smart & sustainable transportation (score 0.49). |
| 11 | Proact-VL2: Reinforcement Learning for Open-Ended Proactive Real-Time Streaming Interaction | Jingyu Tang, Jinpei Ye, Keyang Xuan et al. (Microsoft Research) | [doi:10.48550/arxiv.2612.01017](https://arxiv.org/abs/2612.01017) | – | From microsoft research; uses multimodal transformer, reinforcement learning; touches smart & sustainable transportation (score 0.48). |
| 12 | Guarded Latent TransFuser with a Risk-Aware Decision Layer: AlpaSim E2E Closed Loop Challenge Technical Report | Jiahao Shu, Zhiqing Hong, Baoshen Guo (Carnegie Mellon University) | [doi:10.48550/arxiv.2611.40275](https://arxiv.org/abs/2611.40275) | [GitHub](https://github.com/JiahaoShu/GuardLTF) | From carnegie mellon university; touches smart & sustainable transportation; code released (score 0.47). |

## 8. Trend Radar

- **Emerging keyphrases:** data, learning, training, language, agents, systems, control, benchmark, policy, accuracy, code, reasoning
- **Architectures today:** large language model (101), multimodal transformer (43), llm agent (36), reinforcement learning (28), transformer (19), foundation model (16), mixture of experts (8), retrieval-augmented generation (6)
- **Threat models today:** intrusion (3), prompt injection / jailbreak (2), adversarial examples (2), data poisoning / backdoor (1), privacy inference (1)
- **Datasets mentioned:** HistoConceptBench (1), TabArena (1), WOD-E2E (1), TimeBlind (1), VideoQA (1), WSN-DS (1)
- **Cluster** (346 papers): data, learning, training, language, agents, systems
- **Stated limitations / future-work hooks:**
  - *Evaluating and Improving Concept Prediction Models for Histopathological Discove*: "Although interpretability techniques can expose image regions relevant to the model predictions, translating such visual information into human-interpretable biomarkers remains challenging."
  - *CrashTransfer: Evaluating Autonomous Vehicle Safety with Dashcam Crash-Condition*: "Driving world models can learn such behavior directly from observation data, yet models trained primarily on nominal driving often fail to reliably produce safety-critical interactions."
  - *Tabular Selective Attention*: "We address the limitations of both curation types with a new model-agnostic mechanism: Tabular Selective Attention (TSA)."
  - *RAAG: Training-Free Retrieval-Augmented Action Generation Guided by Gripper--Obj*: "Vision-language-action (VLA) policies generate actions from current observations, which can be brittle under distribution shift due to the lack of reliable guidance about future interaction outcomes."
- **Ranked cross-domain gaps:**
  - foundation model × Smart & sustainable transportation: score 6.223 (16 arch papers, 33 domain papers, 0 at the intersection)
  - foundation model × V2X / cyber-physical security: score 5.7 (16 arch papers, 16 domain papers, 0 at the intersection)
  - multimodal transformer × V2X / cyber-physical security: score 5.7 (43 arch papers, 16 domain papers, 0 at the intersection)
  - foundation model × Predictive energy & emissions modeling: score 5.662 (16 arch papers, 15 domain papers, 0 at the intersection)
  - multimodal transformer × Predictive energy & emissions modeling: score 5.662 (43 arch papers, 15 domain papers, 0 at the intersection)

## 9. Copy-Paste LaTeX Publication Outline

```latex
\documentclass[journal]{IEEEtran}
\usepackage{amsmath,amssymb,booktabs,graphicx,algorithm,algpseudocode,hyperref}
\title{FLOWSENTRY: Attack-Aware Foundation-Model Forecasting with Language-Model Context for Network Traffic under Network Intrusions}
\author{Author Names\thanks{Affiliations.}}
\begin{document}
\maketitle
\begin{abstract}
Road-network forecasting models are evaluated on a handful of small benchmarks and break when sensors churn, the graph changes, or the model must transfer to a new city. Recent foundation model work is aimed at language and generic benchmarks, not at the sensor-level traffic state under attack. Today's crawl surfaced "Tabular Selective Attention" (University of Cambridge), which shows the foundation model family moving fast. Of the 370 new papers we screened, none pairs foundation models with network traffic. We propose FLOWSENTRY. It couples a pretrained time-series foundation model with lightweight adapters, which reuses a model pretrained on billions of time points and adapts it with a few thousand parameters, with an LLM-conditioned forecaster that conditions numeric forecasts on retrieved event descriptions. A residual-consistency head flags nodes whose readings stop agreeing with their graph neighbours, so the forecaster can down-weight them online. Training mixes clean data with intrusion and prompt injection / jailbreak perturbations drawn from an explicit threat model. The protocol uses METR-LA / PEMS-BAY and LargeST, compares against Chronos, TimesFM and Moirai (uni2ts), and reports MAE / RMSE / MAPE at 15/30/60 min together with detection latency (ms). If the hypothesis holds, operators get one model that forecasts and screens its own inputs. Short version: fewer silent failures. Code, attack scripts and splits will be public.
\end{abstract}
\begin{IEEEkeywords}
foundation model, large language model, network traffic, intrusion, robust forecasting, anomaly detection
\end{IEEEkeywords}

\section{Introduction}
% Motivation: Smart \& sustainable transportation; gap: foundation model x Smart \& sustainable transportation under attack.
% Contributions (3 bullets): model, trust head + threat model, open benchmark protocol.
Recent work \cite{zhang2026step,conte2026greenhouse,bilsel2026self,kong2026enabling,hense2026evaluating} ...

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
  \State Adversarial curriculum: inner maximisation over intrusion, prompt injection / jailbreak with budget \epsilon ramp.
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
    Time-Series Foundation Models for ISP Traffic Forecasting (2026) & Accurate network-traffic forecasting enables proactive capacity planning and anomaly detec & adds large language model, prompt injection / jailbreak; targets Smart \& sustainable trans \\
    Forecasting anomalies in network traffic (2025) & The increasing volume of traffic, growing number of connections in telecommunication netwo & adds foundation model, large language model, prompt injection / jailbreak; targets Smart \& \\
    A Survey of Large Language Models for Traffic Forecasting: M (2026) & Large Language Models (LLMs) have achieved prominent success in various applications, driv & adds foundation model, intrusion, prompt injection / jailbreak; targets Smart \& sustainabl \\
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
@article{zhang2026step,
  title = {{STeP: Solving Scientific Video Inverse Problems with Spatiotemporal Diffusion Priors}},
  author = {Bingliang Zhang and Zihui Wu and Berthy T. Feng and Yang Song and Yisong Yue and Katherine L. Bouman},
  year = {2026},
  journal = {Transactions on machine learning research},
  doi = {10.48550/arxiv.2504.07549},
  url = {https://openreview.net/forum?id=WxLMAKnoRZ}
}

@misc{conte2026greenhouse,
  title = {{Greenhouse-gas emissions and the social cost of AI queries}},
  author = {Marc Conte and Djallel Bouneffouf and Daniel Kaffine and Boyang Yu},
  year = {2026},
  eprint = {2611.40350},
  archivePrefix = {arXiv},
  howpublished = {arXiv},
  doi = {10.48550/arxiv.2611.40350},
  url = {https://arxiv.org/abs/2611.40350}
}

@misc{bilsel2026self,
  title = {{Self-Evolve Safely: Quantifying and Mitigating Misevolution in Multimodal Agents with Uncertainty and Intent}},
  author = {Tarık Ege Bilsel and Ekin Şahin and Ender Enes Tan and Ece Elcin Oztekin and Paul Pu Liang and Sinan Kalkan and Jiaee Cheong},
  year = {2026},
  eprint = {2612.02376},
  archivePrefix = {arXiv},
  howpublished = {arXiv},
  doi = {10.48550/arxiv.2612.02376},
  url = {https://arxiv.org/abs/2612.02376}
}

@misc{kong2026enabling,
  title = {{Enabling Denoising Score Matching Type Training for Manifold Diffusion Model via Momentum and Splitting}},
  author = {Lingkai Kong and Yuchen Zhu and Tao Molei},
  year = {2026},
  eprint = {2612.02640},
  archivePrefix = {arXiv},
  howpublished = {arXiv},
  url = {https://arxiv.org/abs/2612.02640}
}

@misc{hense2026evaluating,
  title = {{Evaluating and Improving Concept Prediction Models for Histopathological Discovery}},
  author = {Julius Hense and Daniel C. Castro and Shruthi Bannur and Farnoush Rezaei Jafari and Daniel Shao and Eric Zimmermann and Kristen Severson and Drew Williamson and Stephanie L. Hyland and Tristan Lazard and Kenza Bouzid},
  year = {2026},
  eprint = {2612.02224},
  archivePrefix = {arXiv},
  howpublished = {arXiv},
  doi = {10.48550/arxiv.2612.02224},
  url = {https://arxiv.org/abs/2612.02224}
}

@article{cai2026sintered,
  title = {{Sintered Copper Particles as a Porous Current Collector to Achieve Extreme Fast‐Charging in Lithium‐Ion Batteries}},
  author = {Angela Cai and Huayue Ai and Yoshiaki Suzuki and Hideaki Kuwajima and Ryuhei Matsumoto and Yusheng Ye and Yuri Nakayama and Yi Cui},
  year = {2026},
  journal = {Advanced Energy Materials},
  doi = {10.1002/aenm.71580},
  url = {https://doi.org/10.1002/aenm.71580}
}

@misc{he2026conman,
  title = {{CONMAN: Steering LLM Agent Actions via Contrastive World Model Manipulation}},
  author = {Haoyu He and Fengqing Jiang and Radha Poovendran and Zhen Xiang},
  year = {2026},
  eprint = {2612.03051},
  archivePrefix = {arXiv},
  howpublished = {arXiv},
  url = {https://arxiv.org/abs/2612.03051}
}

@misc{liu2026does,
  title = {{Does Positional Encoding Matter for Semantic ID-based Generative Recommendation?}},
  author = {Yuqing Liu and Huiyuan Chen and Jingru Cheng and Geo Zhang and Philip S. Yu},
  year = {2026},
  eprint = {2611.40349},
  archivePrefix = {arXiv},
  howpublished = {arXiv},
  doi = {10.48550/arxiv.2611.40349},
  url = {https://arxiv.org/abs/2611.40349}
}

@article{mazziane2026elastic,
  title = {{Elastic Sketch under Random Stationary Streams: Limiting Behavior and Near-Optimal Configuration}},
  author = {Younes Ben Mazziane and Vinay Kumar B. R. and Othmane Marfoq},
  year = {2026},
  journal = {Proceedings of the ACM on Measurement and Analysis of Computing Systems},
  doi = {10.1145/3857366},
  url = {https://doi.org/10.1145/3857366}
}

@misc{zhang2026jarvis,
  title = {{JARVIS-Bench: Benchmarking Personal Intelligence Agents on Long-Horizon Real-User Daily Traces}},
  author = {Weizhi Zhang and Wei-Chieh Huang and Yueqing Liang and Liwei Jiang and Zhengxiang Wang and Liangwei Yang and Zechen Li and Yuchen Wu and Haozhen Zhang and Yu Wang and Yuanchen Bei and Yue Zhou and others},
  year = {2026},
  eprint = {2611.40844},
  archivePrefix = {arXiv},
  howpublished = {arXiv},
  doi = {10.48550/arxiv.2611.40844},
  url = {https://arxiv.org/abs/2611.40844}
}

@misc{tang2026proact,
  title = {{Proact-VL2: Reinforcement Learning for Open-Ended Proactive Real-Time Streaming Interaction}},
  author = {Jingyu Tang and Jinpei Ye and Keyang Xuan and Mingqi Wu and Jiaxin Pei and Jianxun Lian},
  year = {2026},
  eprint = {2612.01017},
  archivePrefix = {arXiv},
  howpublished = {arXiv},
  doi = {10.48550/arxiv.2612.01017},
  url = {https://arxiv.org/abs/2612.01017}
}

@misc{shu2026guarded,
  title = {{Guarded Latent TransFuser with a Risk-Aware Decision Layer: AlpaSim E2E Closed Loop Challenge Technical Report}},
  author = {Jiahao Shu and Zhiqing Hong and Baoshen Guo},
  year = {2026},
  eprint = {2611.40275},
  archivePrefix = {arXiv},
  howpublished = {arXiv},
  doi = {10.48550/arxiv.2611.40275},
  url = {https://arxiv.org/abs/2611.40275}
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
