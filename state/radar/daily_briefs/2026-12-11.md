# Scholar Radar Daily Brief: 2026-12-11

> 255 new works screened (openalex: 107, arxiv: 200, semantic_scholar: 100, crossref: 50, rss: 24). Profile: *ML for Smart & Sustainable Transportation and Grid-Interactive Cyber-Physical Systems*. Gap selected: **multimodal transformer × Smart & sustainable transportation** (gap score 6.087).

## 1. Working Title & Target Venues

**ECOSCAN: Attack-Aware Multimodal Forecasting with Language-Model Context for Network Traffic under Network Intrusions**

Target venues: IEEE T-ITS, KDD, NeurIPS, Transportation Research Part C, IEEE S&P, ACM CCS

## 2. Structured Abstract Draft

- **Background.** Road-network forecasting models are evaluated on a handful of small benchmarks and break when sensors churn, the graph changes, or the model must transfer to a new city.
- **Gap.** Recent multimodal transformer work is aimed at language and generic benchmarks, not at the sensor-level traffic state under attack. Today's crawl surfaced "Asking Only When Necessary: Selective Human Intervention for Lab-Protocol-Aware VLA Adaptation" (Amazon Science), which shows the multimodal transformer family moving fast. Of the 255 new papers we screened, none pairs multimodal transformers with network traffic.
- **Method.** We propose ECOSCAN. It couples a multimodal transformer fusing telemetry, maps and text, which aligns time series, road-graph tokens and operator notes in one attention space, with an LLM-conditioned forecaster that conditions numeric forecasts on retrieved event descriptions. A residual-consistency head flags nodes whose readings stop agreeing with their graph neighbours, so the forecaster can down-weight them online. Training mixes clean data with intrusion and prompt injection / jailbreak perturbations drawn from an explicit threat model.
- **Evaluation.** The protocol uses METR-LA / PEMS-BAY and LargeST, compares against iTransformer, Time-Series-Library and Chronos, and reports MAE / RMSE / MAPE at 15/30/60 min together with detection latency (ms).
- **Contribution.** If the hypothesis holds, operators get one model that forecasts and screens its own inputs. Short version: fewer silent failures. Code, attack scripts and splits will be public.

**Full paragraph:**

Road-network forecasting models are evaluated on a handful of small benchmarks and break when sensors churn, the graph changes, or the model must transfer to a new city. Recent multimodal transformer work is aimed at language and generic benchmarks, not at the sensor-level traffic state under attack. Today's crawl surfaced "Asking Only When Necessary: Selective Human Intervention for Lab-Protocol-Aware VLA Adaptation" (Amazon Science), which shows the multimodal transformer family moving fast. Of the 255 new papers we screened, none pairs multimodal transformers with network traffic. We propose ECOSCAN. It couples a multimodal transformer fusing telemetry, maps and text, which aligns time series, road-graph tokens and operator notes in one attention space, with an LLM-conditioned forecaster that conditions numeric forecasts on retrieved event descriptions. A residual-consistency head flags nodes whose readings stop agreeing with their graph neighbours, so the forecaster can down-weight them online. Training mixes clean data with intrusion and prompt injection / jailbreak perturbations drawn from an explicit threat model. The protocol uses METR-LA / PEMS-BAY and LargeST, compares against iTransformer, Time-Series-Library and Chronos, and reports MAE / RMSE / MAPE at 15/30/60 min together with detection latency (ms). If the hypothesis holds, operators get one model that forecasts and screens its own inputs. Short version: fewer silent failures. Code, attack scripts and splits will be public.

*Keywords:* multimodal transformer, large language model, network traffic, intrusion, robust forecasting, anomaly detection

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

Reverse-literature check (live, query: `multimodal transformer large language model network traffic intrusion robust forecasting anomaly detection`, 15 candidates). Minimum novelty distance: **0.959** → clear.

| # | Closest Prior Work | What It Does | Stated Gap | Our Proposed Method | Novelty Distance |
|---|---|---|---|---|---|
| 1 | [Anomaly-PTG: A Time Series Data-Anomaly-Detection Transformer Framework in Multiple Scenar](https://doi.org/10.3390/electronics11233955) (2022) | In actual scenarios, industrial and cloud computing platforms usually need to monitor equipment and traffic anomalies through multivariable time series data | This paper proposes a time-series anomaly-detection framework for multiple scenarios, Anomaly-PTG (anomaly parallel transformer GRU), given the above limitations. | adds large language model, multimodal transformer, prompt injection / jailbreak; targets Smart & sustainable transportation; joint MMT+LLM forecasting with an online trust head trained against an explicit threat model | 0.959 |
| 2 | [A Survey of Large Language Models for Traffic Forecasting: Methods and Applications](https://doi.org/10.1109/tbdata.2026.3668685) (2026) | Large Language Models (LLMs) have achieved prominent success in various applications, driven by their foundational capabilities and strong generalization potential | This survey identifies three key limitations of current works: (1) LLM-based traffic models face practical deployment hurdles; (2) there lacks a unified benchmark across various applications; (3) resident privacy protec… | adds multimodal transformer, intrusion, prompt injection / jailbreak; targets Smart & sustainable transportation; joint MMT+LLM forecasting with an online trust head trained against an explicit threat model | 0.965 |
| 3 | [Hybrid Model for Network Traffic Anomaly Detection Based on Parallel Two-Stage Feature Fus](https://doi.org/10.1109/access.2025.3538319) (2025) | The increasing frequency and complexity of network attacks underscore the need for robust detection models capable of accurately identifying malicious activities in network traffic | No stated limitation; method uses a conventional pipeline | adds large language model, multimodal transformer, prompt injection / jailbreak; targets Smart & sustainable transportation; joint MMT+LLM forecasting with an online trust head trained against an explicit threat model | 0.967 |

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
| - LLM spatial mixer | ✓ | ✗ | ✓ | ✓ |
| MMT → Transformer encoder | ✗ | ✓ | ✓ | ✓ |

## 7. Today's Top Crawled Papers & Lab Releases

| # | Title | Authors & Lab/University | DOI / arXiv / Blog URL | Code | Why It Matters |
|---|---|---|---|---|---|
| 1 | AI-DRIVEN INTELLIGENT RESOURCE ALLOCATION AND ENERGY OPTIMIZATION IN CLOUD COMPUTING ENVIRONMENTS | I, Uma Maheswara Rao, Shivi Kashyap, Vinay M et al. (IBM Research) | [doi:10.5281/zenodo.24995827](https://doi.org/10.5281/zenodo.24995827) | – | From ibm research; uses graph neural network, llm agent; touches predictive energy & emissions modeling (score 0.61). |
| 2 | CaP-Safe: Benchmarking Adversarial Robustness of Agent-Generated Robot Programs | Zijian Zhang, Zhen Zeng, Zhongshu Gu et al. (IBM Research, MIT) | [arXiv:2612.13899](https://arxiv.org/abs/2612.13899) | – | From ibm research, mit; uses llm agent; touches v2x / cyber-physical security (score 0.56). |
| 3 | How to Evaluate Autonomous Vehicle Behavior and Safety Performance with NVIDIA Halos SAFE | Sushant Veer (NVIDIA) | [blog](https://developer.nvidia.com/blog/how-to-evaluate-autonomous-vehicle-behavior-and-safety-performance-with-nvidia-halos-safe/) | – | From nvidia; touches v2x / cyber-physical security; same-day lab release (score 0.51). |
| 4 | Language models for life course prediction | Varun Satish, Flavio Hafner, Sayash Kapoor et al. (University of Oxford) | [arXiv:2612.14122](https://arxiv.org/abs/2612.14122) | – | From university of oxford; uses foundation model, large language model; touches smart & sustainable transportation (score 0.47). |
| 5 | Agentic AI Systems as Digital Insiders: The MA-STITM Framework for Multi-Agent Insider Threat Detection and Control | Chandan Vedavyas, Anand Rao (Carnegie Mellon University) | [arXiv:2612.14289](https://arxiv.org/abs/2612.14289) | – | From carnegie mellon university; uses llm agent; touches v2x / cyber-physical security; threat model: prompt injection / jailbreak (score 0.46). |
| 6 | Mapping electric vehicle business models research: A bibliometric and content analysis | Ramphul Ohlan, Anshu Ohlan, Pooja Vyas et al. (Stanford University, UC Berkeley) | [doi:10.1016/j.rtbm.2026.101987](https://doi.org/10.1016/j.rtbm.2026.101987) | – | From stanford university, uc berkeley; touches ev charging-load forecasting & grid resilience (score 0.46). |
| 7 | Agentic-Grep: Grep-Centric Context Management with Feedback-Trained Reranking for Software Issue Localization | Yicheng Tao, Jun Araki, Lukas Lange (Carnegie Mellon University) | [doi:10.48550/arxiv.2612.13150](https://arxiv.org/abs/2612.13150) | – | From carnegie mellon university; uses llm agent, retrieval-augmented generation; touches smart & sustainable transportation (score 0.45). |
| 8 | A Survey on Personalized Large Language Models | Jiahong Liu, Zexuan Qiu, Zhongyang Li et al. (Microsoft Research) | [doi:10.1145/3872265](https://doi.org/10.1145/3872265) | – | From microsoft research; uses large language model (score 0.45). |
| 9 | DecodingTrust-Lab: A Unified Red-Teaming Platform for Scientific LLM Agents | Yang Zhang, Chengquan Guo, Qichang Liu et al. (UIUC) | [arXiv:2612.14029](https://arxiv.org/abs/2612.14029) | – | From uiuc; uses large language model, llm agent; touches v2x / cyber-physical security (score 0.44). |
| 10 | Enhanced Scalable, Generalizable, and Transferrable Cross-Domain Invariant Network Analysis and Intrusion Detection Syst | Georg Thamer Francis, Selim Akyokus | [arXiv:2612.17175](https://arxiv.org/abs/2612.17175) | – | Touches v2x / cyber-physical security; threat model: intrusion (score 0.44). |
| 11 | Renewable-powered electric vehicle charging versus hydrogen refueling: A comparative evaluation of grid-connected solar- | Nada Alfryyan, Saman Ahmad Aminian, Rashed Abu Hammour et al. | [doi:10.1016/j.egyr.2026.110023](https://doi.org/10.1016/j.egyr.2026.110023) | – | Touches ev charging-load forecasting & grid resilience (score 0.43). |
| 12 | Electrolyte Hybridization Unlocks Ultra Stable and High Capacity Aqueous Ammonium Ion Batteries | Runtian Zheng, Changjiang Dou, Yuchi Zhang et al. (University of Cambridge) | [doi:10.1002/anie.9553023](https://doi.org/10.1002/anie.9553023) | – | From university of cambridge; touches predictive energy & emissions modeling (score 0.43). |

## 8. Trend Radar

- **Emerging keyphrases:** language, data, learning, training, agents, systems, accuracy, generation, evidence, evaluation, code, test
- **Architectures today:** large language model (79), llm agent (42), multimodal transformer (21), reinforcement learning (16), transformer (13), foundation model (7), diffusion model (5), retrieval-augmented generation (4)
- **Threat models today:** intrusion (4), prompt injection / jailbreak (1), privacy inference (1), jamming / DoS (1)
- **Datasets mentioned:** CMR (1), MIT- Stanford (1), Bench2Drive (1), Fail2Drive (1), TOEFL11 (1), LOTZ (1)
- **Cluster** (244 papers): language, data, learning, training, agents, systems
- **Stated limitations / future-work hooks:**
  - *Language models for life course prediction*: "Our work during PreFer represents some first steps in developing the book of life + LLM approach, and it creates many open questions."
  - *A Survey on Personalized Large Language Models*: "It also discusses current limitations and outlines several promising directions for future research."
  - *DecodingTrust-Lab: A Unified Red-Teaming Platform for Scientific LLM Agents*: "We release 8,280 scored attack trajectories and 87 red-teaming skills to support future work."
  - *Enhanced Scalable, Generalizable, and Transferrable Cross-Domain Invariant Netwo*: "We carefully selected 3 datasets from different domains( CICIDS_2017, MQTT_IDS_2020, and Wustl_IIoT_2021) involving 15 individual scenarios containing 13 attacks within their binary classification data for generalizabili"
- **Ranked cross-domain gaps:**
  - multimodal transformer × Smart & sustainable transportation: score 6.087 (21 arch papers, 28 domain papers, 0 at the intersection)
  - multimodal transformer × V2X / cyber-physical security: score 5.622 (21 arch papers, 14 domain papers, 0 at the intersection)
  - foundation model × V2X / cyber-physical security: score 5.622 (7 arch papers, 14 domain papers, 0 at the intersection)
  - multimodal transformer × Predictive energy & emissions modeling: score 5.1 (21 arch papers, 4 domain papers, 0 at the intersection)
  - foundation model × Predictive energy & emissions modeling: score 5.1 (7 arch papers, 4 domain papers, 0 at the intersection)

## 9. Copy-Paste LaTeX Publication Outline

```latex
\documentclass[journal]{IEEEtran}
\usepackage{amsmath,amssymb,booktabs,graphicx,algorithm,algpseudocode,hyperref}
\title{ECOSCAN: Attack-Aware Multimodal Forecasting with Language-Model Context for Network Traffic under Network Intrusions}
\author{Author Names\thanks{Affiliations.}}
\begin{document}
\maketitle
\begin{abstract}
Road-network forecasting models are evaluated on a handful of small benchmarks and break when sensors churn, the graph changes, or the model must transfer to a new city. Recent multimodal transformer work is aimed at language and generic benchmarks, not at the sensor-level traffic state under attack. Today's crawl surfaced "Asking Only When Necessary: Selective Human Intervention for Lab-Protocol-Aware VLA Adaptation" (Amazon Science), which shows the multimodal transformer family moving fast. Of the 255 new papers we screened, none pairs multimodal transformers with network traffic. We propose ECOSCAN. It couples a multimodal transformer fusing telemetry, maps and text, which aligns time series, road-graph tokens and operator notes in one attention space, with an LLM-conditioned forecaster that conditions numeric forecasts on retrieved event descriptions. A residual-consistency head flags nodes whose readings stop agreeing with their graph neighbours, so the forecaster can down-weight them online. Training mixes clean data with intrusion and prompt injection / jailbreak perturbations drawn from an explicit threat model. The protocol uses METR-LA / PEMS-BAY and LargeST, compares against iTransformer, Time-Series-Library and Chronos, and reports MAE / RMSE / MAPE at 15/30/60 min together with detection latency (ms). If the hypothesis holds, operators get one model that forecasts and screens its own inputs. Short version: fewer silent failures. Code, attack scripts and splits will be public.
\end{abstract}
\begin{IEEEkeywords}
multimodal transformer, large language model, network traffic, intrusion, robust forecasting, anomaly detection
\end{IEEEkeywords}

\section{Introduction}
% Motivation: Smart \& sustainable transportation; gap: multimodal transformer x Smart \& sustainable transportation under attack.
% Contributions (3 bullets): model, trust head + threat model, open benchmark protocol.
Recent work \cite{rao2026driven,zhang2026safe,veer2026evaluate,satish2026language,vedavyas2026agentic} ...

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
  \State Spatial mixer: LLM-conditioned forecaster (conditions numeric forecasts on retrieved event descriptions).
  \State Trust head: residual-consistency scorer s\_\omega comparing each node with its graph neighbours and its own forecast residual.
  \State Gated forecast: down-weight low-trust inputs; output multi-horizon quantiles.
  \State Adversarial curriculum: inner maximisation over intrusion, prompt injection / jailbreak with budget \epsilon ramp.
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
    Anomaly-PTG: A Time Series Data-Anomaly-Detection Transforme (2022) & In actual scenarios, industrial and cloud computing platforms usually need to monitor equi & adds large language model, multimodal transformer, prompt injection / jailbreak; targets S \\
    A Survey of Large Language Models for Traffic Forecasting: M (2026) & Large Language Models (LLMs) have achieved prominent success in various applications, driv & adds multimodal transformer, intrusion, prompt injection / jailbreak; targets Smart \& sust \\
    Hybrid Model for Network Traffic Anomaly Detection Based on  (2025) & The increasing frequency and complexity of network attacks underscore the need for robust  & adds large language model, multimodal transformer, prompt injection / jailbreak; targets S \\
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
@article{rao2026driven,
  title = {{AI-DRIVEN INTELLIGENT RESOURCE ALLOCATION AND ENERGY OPTIMIZATION IN CLOUD COMPUTING ENVIRONMENTS}},
  author = {I, Uma Maheswara Rao and Shivi Kashyap and Vinay M and Bichamma A},
  year = {2026},
  journal = {International Journal of Engineering Research and Science \& Technology},
  doi = {10.5281/zenodo.24995827},
  url = {https://doi.org/10.5281/zenodo.24995827}
}

@misc{zhang2026safe,
  title = {{CaP-Safe: Benchmarking Adversarial Robustness of Agent-Generated Robot Programs}},
  author = {Zijian Zhang and Zhen Zeng and Zhongshu Gu and Sandeep Pisharody},
  year = {2026},
  eprint = {2612.13899},
  archivePrefix = {arXiv},
  howpublished = {arXiv},
  url = {https://arxiv.org/abs/2612.13899}
}

@misc{veer2026evaluate,
  title = {{How to Evaluate Autonomous Vehicle Behavior and Safety Performance with NVIDIA Halos SAFE}},
  author = {Sushant Veer},
  year = {2026},
  howpublished = {NVIDIA blog},
  url = {https://developer.nvidia.com/blog/how-to-evaluate-autonomous-vehicle-behavior-and-safety-performance-with-nvidia-halos-safe/}
}

@misc{satish2026language,
  title = {{Language models for life course prediction}},
  author = {Varun Satish and Flavio Hafner and Sayash Kapoor and Malte Lüken and Lydia T. Liu and Tiffany Liu and Juan C. Perdomo and Benedikt Stroebl and Keyon Vafa and Mark D. Verhagen and Matthew Salganik},
  year = {2026},
  eprint = {2612.14122},
  archivePrefix = {arXiv},
  howpublished = {arXiv},
  url = {https://arxiv.org/abs/2612.14122}
}

@misc{vedavyas2026agentic,
  title = {{Agentic AI Systems as Digital Insiders: The MA-STITM Framework for Multi-Agent Insider Threat Detection and Control}},
  author = {Chandan Vedavyas and Anand Rao},
  year = {2026},
  eprint = {2612.14289},
  archivePrefix = {arXiv},
  howpublished = {arXiv},
  url = {https://arxiv.org/abs/2612.14289}
}

@article{ohlan2026mapping,
  title = {{Mapping electric vehicle business models research: A bibliometric and content analysis}},
  author = {Ramphul Ohlan and Anshu Ohlan and Pooja Vyas and Padma Singh},
  year = {2026},
  journal = {Research in Transportation Business \& Management},
  doi = {10.1016/j.rtbm.2026.101987},
  url = {https://doi.org/10.1016/j.rtbm.2026.101987}
}

@misc{tao2026agentic,
  title = {{Agentic-Grep: Grep-Centric Context Management with Feedback-Trained Reranking for Software Issue Localization}},
  author = {Yicheng Tao and Jun Araki and Lukas Lange},
  year = {2026},
  eprint = {2612.13150},
  archivePrefix = {arXiv},
  howpublished = {arXiv},
  doi = {10.48550/arxiv.2612.13150},
  url = {https://arxiv.org/abs/2612.13150}
}

@article{liu2026survey,
  title = {{A Survey on Personalized Large Language Models}},
  author = {Jiahong Liu and Zexuan Qiu and Zhongyang Li and Quanyu Dai and Wenhao Yu and Jieming Zhu and Minda Hu and Menglin Yang and Tat‐Seng Chua and Irwin King},
  year = {2026},
  journal = {ACM Computing Surveys},
  doi = {10.1145/3872265},
  url = {https://doi.org/10.1145/3872265}
}

@misc{zhang2026decodingtrust,
  title = {{DecodingTrust-Lab: A Unified Red-Teaming Platform for Scientific LLM Agents}},
  author = {Yang Zhang and Chengquan Guo and Qichang Liu and Bo Li},
  year = {2026},
  eprint = {2612.14029},
  archivePrefix = {arXiv},
  howpublished = {arXiv},
  url = {https://arxiv.org/abs/2612.14029}
}

@misc{francis2026enhanced,
  title = {{Enhanced Scalable, Generalizable, and Transferrable Cross-Domain Invariant Network Analysis and Intrusion Detection System Using Deep Learning}},
  author = {Georg Thamer Francis and Selim Akyokus},
  year = {2026},
  eprint = {2612.17175},
  archivePrefix = {arXiv},
  howpublished = {arXiv cs.CR},
  url = {https://arxiv.org/abs/2612.17175}
}

@article{alfryyan2027renewable,
  title = {{Renewable-powered electric vehicle charging versus hydrogen refueling: A comparative evaluation of grid-connected solar-wind systems}},
  author = {Nada Alfryyan and Saman Ahmad Aminian and Rashed Abu Hammour and Viyat Varun Upadhyay and Saif Alshammari and Khaled Ibrahim Hassan Aidan and Narinderjit Singh Sawaran Singh and Husam Rajab and Mohamed Shaban and Sandeep Sharma},
  year = {2027},
  journal = {Energy Reports},
  doi = {10.1016/j.egyr.2026.110023},
  url = {https://doi.org/10.1016/j.egyr.2026.110023}
}

@article{zheng2026electrolyte,
  title = {{Electrolyte Hybridization Unlocks Ultra Stable and High Capacity Aqueous Ammonium Ion Batteries}},
  author = {Runtian Zheng and Changjiang Dou and Yuchi Zhang and Zihao Tao and Xiang Liu and Yu Li and Jie Shu and Lihua Chen and Bao‐Lian Su},
  year = {2026},
  journal = {Angewandte Chemie International Edition},
  doi = {10.1002/anie.9553023},
  url = {https://doi.org/10.1002/anie.9553023}
}

@article{li2022anomaly,
  title = {{Anomaly-PTG: A Time Series Data-Anomaly-Detection Transformer Framework in Multiple Scenarios}},
  author = {Gang Li and Zeyu Yang and Honglin Wan and Min Li},
  year = {2022},
  journal = {Electronics},
  doi = {10.3390/electronics11233955},
  url = {https://doi.org/10.3390/electronics11233955}
}

@article{long2026survey,
  title = {{A Survey of Large Language Models for Traffic Forecasting: Methods and Applications}},
  author = {Qingqing Long and Shuai Liu and Ning Cao and Zhicheng Ren and Xiao Luo and Wei Ju},
  year = {2026},
  journal = {IEEE Transactions on Big Data},
  doi = {10.1109/tbdata.2026.3668685},
  url = {https://doi.org/10.1109/tbdata.2026.3668685}
}

@article{ji2025hybrid,
  title = {{Hybrid Model for Network Traffic Anomaly Detection Based on Parallel Two-Stage Feature Fusion}},
  author = {Changpeng Ji and Huan Liu and Wei Dai},
  year = {2025},
  journal = {IEEE Access},
  doi = {10.1109/access.2025.3538319},
  url = {https://doi.org/10.1109/access.2025.3538319}
}
```

---
Machine-readable handoff: [`state/latest_plan.json`](https://raw.githubusercontent.com/faysalchowdhoury/scholar-radar/main/state/latest_plan.json). Figures/tables → `scholar-viz`; prose refinement → `scholar-humanize`.
