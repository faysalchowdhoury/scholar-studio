# Scholar Radar Daily Brief: 2026-12-30

> 245 new works screened (openalex: 103, arxiv: 200, semantic_scholar: 100, crossref: 50, rss: 2). Profile: *ML for Smart & Sustainable Transportation and Grid-Interactive Cyber-Physical Systems*. Gap selected: **foundation model × Smart & sustainable transportation** (gap score 6.0).

## 1. Working Title & Target Venues

**TRACE-ST: Attack-Aware Foundation-Model Forecasting with Language-Model Context for Network Traffic under Prompt Injection**

Target venues: IEEE T-ITS, KDD, NeurIPS, Transportation Research Part C, IEEE S&P, ACM CCS

## 2. Structured Abstract Draft

- **Background.** Road-network forecasting models are evaluated on a handful of small benchmarks and break when sensors churn, the graph changes, or the model must transfer to a new city.
- **Gap.** Recent foundation model work is aimed at language and generic benchmarks, not at the sensor-level traffic state under attack. Today's crawl surfaced "A Framework for Prompt Optimization and Translation Across Foundation Models" (Amazon Science), which shows the foundation model family moving fast. Of the 245 new papers we screened, none pairs foundation models with network traffic.
- **Method.** We propose TRACE-ST. It couples a pretrained time-series foundation model with lightweight adapters, which reuses a model pretrained on billions of time points and adapts it with a few thousand parameters, with an LLM-conditioned forecaster that conditions numeric forecasts on retrieved event descriptions. A residual-consistency head flags nodes whose readings stop agreeing with their graph neighbours, so the forecaster can down-weight them online. Training mixes clean data with prompt injection / jailbreak and adversarial examples perturbations drawn from an explicit threat model.
- **Evaluation.** The protocol uses METR-LA / PEMS-BAY and LargeST, compares against Chronos, TimesFM and Moirai (uni2ts), and reports MAE / RMSE / MAPE at 15/30/60 min together with detection latency (ms).
- **Contribution.** If the hypothesis holds, operators get one model that forecasts and screens its own inputs. Short version: fewer silent failures. Code, attack scripts and splits will be public.

**Full paragraph:**

Road-network forecasting models are evaluated on a handful of small benchmarks and break when sensors churn, the graph changes, or the model must transfer to a new city. Recent foundation model work is aimed at language and generic benchmarks, not at the sensor-level traffic state under attack. Today's crawl surfaced "A Framework for Prompt Optimization and Translation Across Foundation Models" (Amazon Science), which shows the foundation model family moving fast. Of the 245 new papers we screened, none pairs foundation models with network traffic. We propose TRACE-ST. It couples a pretrained time-series foundation model with lightweight adapters, which reuses a model pretrained on billions of time points and adapts it with a few thousand parameters, with an LLM-conditioned forecaster that conditions numeric forecasts on retrieved event descriptions. A residual-consistency head flags nodes whose readings stop agreeing with their graph neighbours, so the forecaster can down-weight them online. Training mixes clean data with prompt injection / jailbreak and adversarial examples perturbations drawn from an explicit threat model. The protocol uses METR-LA / PEMS-BAY and LargeST, compares against Chronos, TimesFM and Moirai (uni2ts), and reports MAE / RMSE / MAPE at 15/30/60 min together with detection latency (ms). If the hypothesis holds, operators get one model that forecasts and screens its own inputs. Short version: fewer silent failures. Code, attack scripts and splits will be public.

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
6. Adversarial curriculum: inner maximisation over prompt injection / jailbreak, adversarial examples with budget $\epsilon$ ramp.
7. Operator report: forecast, flagged nodes, and an attribution trace per alert.

```text
telemetry + G_t ──► temporal encoder ──► spatial mixer ──► trust head ──► gated quantile forecast
                          ▲                                   │
                          └──── adversarial curriculum ◄──────┘ (inner max over threat set Δ)
```

## 5. Novelty Differentiation Table

Reverse-literature check (live, query: `foundation model large language model network traffic prompt injection robust forecasting anomaly detection`, 14 candidates). Minimum novelty distance: **0.959** → clear.

| # | Closest Prior Work | What It Does | Stated Gap | Our Proposed Method | Novelty Distance |
|---|---|---|---|---|---|
| 1 | [Large Language Models (LLMs) for Network Traffic Prediction: A Trend-Aware Hybrid Framewor](https://doi.org/10.1109/jiot.2025.3636129) (2025) | The explosive growth and increasing complexity of modern 5G/6G networks, driven by Internet-of-Things (IoT), industrial automation, and real‑time multimedia streaming, demand forecasting methods that address non‑station… | No stated limitation; method uses large language model | adds foundation model, adversarial examples, prompt injection / jailbreak; targets Smart & sustainable transportation; joint TSFM+LLM forecasting with an online trust head trained against an explicit threat model | 0.959 |
| 2 | [Adversarial Vulnerabilities in Large Language Models for Time Series Forecasting](https://proceedings.mlr.press/v258/liu25l.html) (2025) | Large Language Models (LLMs) have recently demonstrated significant potential in time series forecasting, offering impressive capabilities in handling complex temporal data | However, their robustness and reliability in real-world applications remain under-explored, particularly concerning their susceptibility to adversarial attacks. | adds foundation model, prompt injection / jailbreak; targets Smart & sustainable transportation; joint TSFM+LLM forecasting with an online trust head trained against an explicit threat model | 0.964 |
| 3 | [A Survey of Deep Learning and Foundation Models for Time Series Forecasting](http://arxiv.org/abs/2401.13912) (2024) | Deep Learning has been successfully applied to many application domains, yet its advantages have been slow to emerge for time series forecasting | No stated limitation; method uses foundation model, graph neural network, large language model, transformer | adds adversarial examples, prompt injection / jailbreak; targets Smart & sustainable transportation; joint TSFM+LLM forecasting with an online trust head trained against an explicit threat model | 0.965 |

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
| 1 | Decision-Focused Generative Learning for Multistage Distributionally Robust Expansion of EV Charging and Renewable Gener | Xuli Wang, Feng Zhao, Olivia Peijin Li et al. (Stanford University) | [doi:10.3390/en0004786013](https://doi.org/10.3390/en0004786013) | – | From stanford university; touches ev charging-load forecasting & grid resilience (score 0.60). |
| 2 | Unified High-Speed IoT-Queue-Energy Aware Game Architecture for Efficient MIMO NOMA Communication | N. Keshava, Muniyappa Ramesha, Dankan Gowda V (MIT) | [doi:10.14445/23488549/ijece-v13i12p104](https://doi.org/10.14445/23488549/ijece-v13i12p104) | – | From mit; touches smart & sustainable transportation (score 0.59). |
| 3 | Trajectory-Consistent Diffusion Policies for Offline Reinforcement Learning | Yichao Fu, Shangde Gao, Zhuoling Li et al. (University of Cambridge) | [doi:10.48550/arxiv.2612.44457](https://arxiv.org/abs/2612.44457) | [GitHub](https://github.com/yichaofu/TCR-Diffusion) | From university of cambridge; uses multimodal transformer, reinforcement learning; touches smart & sustainable transportation; code released (score 0.54). |
| 4 | FastLoop: Accelerating Inference of Looped Language Models | David Berghaus, Rafet Sifa, Volkan Cevher et al. (Amazon Science) | [doi:10.48550/arxiv.2612.43564](https://arxiv.org/abs/2612.43564) | [GitHub](https://github.com/David-Berghaus/fastloop) | From amazon science; uses large language model, llm agent; code released (score 0.50). |
| 5 | CalIF: Semantic Steering for Prompt Injection Security with Probabilistic Guarantees | Zedian Shao, Jehad Hussein, Teodora Baluta (Georgia Tech) | [doi:10.48550/arxiv.2612.43636](https://arxiv.org/abs/2612.43636) | – | From georgia tech; uses large language model; touches v2x / cyber-physical security; threat model: prompt injection / jailbreak (score 0.46). |
| 6 | From Segmentation to Downstream Tasks: Agentic 3D Segmentation, Refinement, and Application in 3D Slicer | Letian Ai, Aravindan Kolandaivelu, Junichi Tokuda et al. (Georgia Tech) | [arXiv:2612.45585](https://arxiv.org/abs/2612.45585) | [GitHub](https://github.com/BM2Lab/SlicerAgentKit) | From georgia tech; uses large language model, llm agent; code released (score 0.46). |
| 7 | ACA: Adaptive Action Chunking for Efficient Vision-Language-Action Asynchronous Inference | Sifan Zhou, Ao Li, Hongbo Gao et al. (University of Oxford) | [doi:10.48550/arxiv.2612.44403](https://arxiv.org/abs/2612.44403) | – | From university of oxford; uses multimodal transformer; touches smart & sustainable transportation (score 0.44). |
| 8 | Code2Pref: Visual Code as an Interface for Constructing Multimodal Preference | Tianyi Xiong, Chenxi Liu, Chunyuan Deng et al. (Meta FAIR) | [doi:10.48550/arxiv.2612.45136](https://arxiv.org/abs/2612.45136) | – | From meta fair; uses multimodal transformer, diffusion model (score 0.43). |
| 9 | Tool Marks: Tracing Distilled Models Through Their Tool Calls | Mithil Salunkhe, Shubeeksh Kumaran, Hunar Pasricha et al. (UIUC) | [doi:10.48550/arxiv.2612.43650](https://arxiv.org/abs/2612.43650) | – | From uiuc; uses llm agent; touches smart & sustainable transportation (score 0.43). |
| 10 | Roll Out and Roll Back: Diffusion LLMs are Their Own Efficiency Teachers | Fanqin Zeng, Feng Hong, Yu Geng et al. (Apple) | [doi:10.1109/tpami.2026.3768438](https://doi.org/10.1109/tpami.2026.3768438) | – | From apple; uses large language model (score 0.42). |
| 11 | uFedProto: Unsupervised Prototype Based Federated Learning for Non-IID Load Forecasting | Yohannis Kifle Telila, Dumindu Tissera, Katarina Grolinger | [doi:10.1109/TSUSC.2026.3767491](https://arxiv.org/abs/2612.47137) | – | Uses federated learning; touches ev charging-load forecasting & grid resilience (score 0.42). |
| 12 | Recursive Sim-to-Real: Co-Evolving a Simulator and a Policy through Physical Self-Improvement | Hanjiang Hu, Silong Yong, Cheng Yang et al. (Carnegie Mellon University) | [arXiv:2612.46234](https://arxiv.org/abs/2612.46234) | – | From carnegie mellon university; uses large language model, reinforcement learning; touches smart & sustainable transportation (score 0.42). |

## 8. Trend Radar

- **Emerging keyphrases:** language, data, training, learning, agents, accuracy, points, policy, evaluation, llms, benchmark, time
- **Architectures today:** large language model (98), multimodal transformer (30), llm agent (28), reinforcement learning (24), transformer (15), foundation model (7), diffusion model (5), federated learning (4)
- **Threat models today:** prompt injection / jailbreak (3), adversarial examples (2), privacy inference (1), intrusion (1), data poisoning / backdoor (1)
- **Datasets mentioned:** OCR (1), Easy2Hard (1), ClearEdit (1), OASST2 (1), Heart Disease (1), DAPFAM (1)
- **Cluster** (235 papers): language, data, training, learning, agents, accuracy
- **Stated limitations / future-work hooks:**
  - *Code2Pref: Visual Code as an Interface for Constructing Multimodal Preference*: "Human preference datasets are costly to collect and typically rely on post-hoc comparisons of sampled images, which provide limited supervision on specific failure modes."
  - *Code2Pref: Visual Code as an Interface for Constructing Multimodal Preference*: "To address these limitations, we introduce Code2Pref, which uses visual code as an interface for constructing multimodal preference data."
  - *An Executable Benchmark for Faithful Evidence Revision in LLM-Based Scientific S*: "Material evidence updates preserve the correct conclusion label in 36 of 48 cases, revealing limitations of decision-only evaluation."
  - *Beyond Two-Tower, Back to Local: Reproducing and Benchmarking ContextGNN for Top*: "To understand this limitation, we focus this replication study on the static top-K setting."
- **Ranked cross-domain gaps:**
  - foundation model × Smart & sustainable transportation: score 6.0 (7 arch papers, 25 domain papers, 0 at the intersection)
  - multimodal transformer × V2X / cyber-physical security: score 5.495 (30 arch papers, 11 domain papers, 0 at the intersection)
  - foundation model × V2X / cyber-physical security: score 5.495 (7 arch papers, 11 domain papers, 0 at the intersection)
  - multimodal transformer × EV charging-load forecasting & grid resilience: score 5.171 (30 arch papers, 5 domain papers, 0 at the intersection)
  - multimodal transformer × Predictive energy & emissions modeling: score 5.171 (30 arch papers, 5 domain papers, 0 at the intersection)

## 9. Copy-Paste LaTeX Publication Outline

```latex
\documentclass[journal]{IEEEtran}
\usepackage{amsmath,amssymb,booktabs,graphicx,algorithm,algpseudocode,hyperref}
\title{TRACE-ST: Attack-Aware Foundation-Model Forecasting with Language-Model Context for Network Traffic under Prompt Injection}
\author{Author Names\thanks{Affiliations.}}
\begin{document}
\maketitle
\begin{abstract}
Road-network forecasting models are evaluated on a handful of small benchmarks and break when sensors churn, the graph changes, or the model must transfer to a new city. Recent foundation model work is aimed at language and generic benchmarks, not at the sensor-level traffic state under attack. Today's crawl surfaced "A Framework for Prompt Optimization and Translation Across Foundation Models" (Amazon Science), which shows the foundation model family moving fast. Of the 245 new papers we screened, none pairs foundation models with network traffic. We propose TRACE-ST. It couples a pretrained time-series foundation model with lightweight adapters, which reuses a model pretrained on billions of time points and adapts it with a few thousand parameters, with an LLM-conditioned forecaster that conditions numeric forecasts on retrieved event descriptions. A residual-consistency head flags nodes whose readings stop agreeing with their graph neighbours, so the forecaster can down-weight them online. Training mixes clean data with prompt injection / jailbreak and adversarial examples perturbations drawn from an explicit threat model. The protocol uses METR-LA / PEMS-BAY and LargeST, compares against Chronos, TimesFM and Moirai (uni2ts), and reports MAE / RMSE / MAPE at 15/30/60 min together with detection latency (ms). If the hypothesis holds, operators get one model that forecasts and screens its own inputs. Short version: fewer silent failures. Code, attack scripts and splits will be public.
\end{abstract}
\begin{IEEEkeywords}
foundation model, large language model, network traffic, prompt injection, robust forecasting, anomaly detection
\end{IEEEkeywords}

\section{Introduction}
% Motivation: Smart \& sustainable transportation; gap: foundation model x Smart \& sustainable transportation under attack.
% Contributions (3 bullets): model, trust head + threat model, open benchmark protocol.
Recent work \cite{wang2026decision,keshava2026unified,fu2026trajectory,berghaus2026fastloop,shao2026calif} ...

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

\section{Method: TRACE-ST}
\begin{algorithm}[t]
\caption{TRACE-ST training loop}
\begin{algorithmic}[1]
  \State Ingest: windowed telemetry (sensor-level traffic state) + road/feeder graph snapshot G\_t.
  \State Temporal encoder: pretrained time-series foundation model with lightweight adapters per node (reuses a model pretrained on billions of time points and adapts it with a few thousand parameters).
  \State Spatial mixer: LLM-conditioned forecaster (conditions numeric forecasts on retrieved event descriptions).
  \State Trust head: residual-consistency scorer s\_\omega comparing each node with its graph neighbours and its own forecast residual.
  \State Gated forecast: down-weight low-trust inputs; output multi-horizon quantiles.
  \State Adversarial curriculum: inner maximisation over prompt injection / jailbreak, adversarial examples with budget \epsilon ramp.
  \State Operator report: forecast, flagged nodes, and an attribution trace per alert.
\end{algorithmic}
\end{algorithm}

\section{Experimental Setup}
% Datasets: METR-LA / PEMS-BAY; LargeST; Eclipse SUMO; VeReMi / VeReMi Extension
% Baselines: Chronos; TimesFM; Moirai (uni2ts); Time-Series-Library
% Metrics: MAE / RMSE / MAPE at 15/30/60 min; transfer error to unseen city; inference latency per graph; detection latency (ms)

\begin{table}[t]
\centering
\caption{Closest prior work vs.\ TRACE-ST}
\begin{tabular}{p{2.6cm}p{2.6cm}p{2.6cm}}
\toprule
Prior work & What it does & Our difference \\
\midrule
    Large Language Models (LLMs) for Network Traffic Prediction: (2025) & The explosive growth and increasing complexity of modern 5G/6G networks, driven by Interne & adds foundation model, adversarial examples, prompt injection / jailbreak; targets Smart \& \\
    Adversarial Vulnerabilities in Large Language Models for Tim (2025) & Large Language Models (LLMs) have recently demonstrated significant potential in time seri & adds foundation model, prompt injection / jailbreak; targets Smart \& sustainable transport \\
    A Survey of Deep Learning and Foundation Models for Time Ser (2024) & Deep Learning has been successfully applied to many application domains, yet its advantage & adds adversarial examples, prompt injection / jailbreak; targets Smart \& sustainable trans \\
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
@article{wang2026decision,
  title = {{Decision-Focused Generative Learning for Multistage Distributionally Robust Expansion of EV Charging and Renewable Generation}},
  author = {Xuli Wang and Feng Zhao and Olivia Peijin Li and Pengfei Zhao},
  year = {2026},
  journal = {Energies},
  doi = {10.3390/en0004786013},
  url = {https://doi.org/10.3390/en0004786013}
}

@article{keshava2026unified,
  title = {{Unified High-Speed IoT-Queue-Energy Aware Game Architecture for Efficient MIMO NOMA Communication}},
  author = {N. Keshava and Muniyappa Ramesha and Dankan Gowda V},
  year = {2026},
  journal = {International Journal of Electronics and Communication Engineering},
  doi = {10.14445/23488549/ijece-v13i12p104},
  url = {https://doi.org/10.14445/23488549/ijece-v13i12p104}
}

@misc{fu2026trajectory,
  title = {{Trajectory-Consistent Diffusion Policies for Offline Reinforcement Learning}},
  author = {Yichao Fu and Shangde Gao and Zhuoling Li and Wen Wang and Shangqi Gao and Ke Liu},
  year = {2026},
  eprint = {2612.44457},
  archivePrefix = {arXiv},
  howpublished = {arXiv},
  doi = {10.48550/arxiv.2612.44457},
  url = {https://arxiv.org/abs/2612.44457}
}

@misc{berghaus2026fastloop,
  title = {{FastLoop: Accelerating Inference of Looped Language Models}},
  author = {David Berghaus and Rafet Sifa and Volkan Cevher and Arber Zela},
  year = {2026},
  eprint = {2612.43564},
  archivePrefix = {arXiv},
  howpublished = {arXiv},
  doi = {10.48550/arxiv.2612.43564},
  url = {https://arxiv.org/abs/2612.43564}
}

@misc{shao2026calif,
  title = {{CalIF: Semantic Steering for Prompt Injection Security with Probabilistic Guarantees}},
  author = {Zedian Shao and Jehad Hussein and Teodora Baluta},
  year = {2026},
  eprint = {2612.43636},
  archivePrefix = {arXiv},
  howpublished = {arXiv},
  doi = {10.48550/arxiv.2612.43636},
  url = {https://arxiv.org/abs/2612.43636}
}

@misc{ai2026segmentation,
  title = {{From Segmentation to Downstream Tasks: Agentic 3D Segmentation, Refinement, and Application in 3D Slicer}},
  author = {Letian Ai and Aravindan Kolandaivelu and Junichi Tokuda and Yue Chen},
  year = {2026},
  eprint = {2612.45585},
  archivePrefix = {arXiv},
  howpublished = {arXiv},
  url = {https://arxiv.org/abs/2612.45585}
}

@misc{zhou2026adaptive,
  title = {{ACA: Adaptive Action Chunking for Efficient Vision-Language-Action Asynchronous Inference}},
  author = {Sifan Zhou and Ao Li and Hongbo Gao and Yicheng Tang and Yumeng Ji and Zefan Feng and Jianing Yang and Chenyang Ma and Hanbin Zhao and Zhi Tao and Fengyu Yang},
  year = {2026},
  eprint = {2612.44403},
  archivePrefix = {arXiv},
  howpublished = {arXiv},
  doi = {10.48550/arxiv.2612.44403},
  url = {https://arxiv.org/abs/2612.44403}
}

@misc{xiong2026code,
  title = {{Code2Pref: Visual Code as an Interface for Constructing Multimodal Preference}},
  author = {Tianyi Xiong and Chenxi Liu and Chunyuan Deng and Jinfa Huang and Kaiyu Zhang and Xiaofang Wang and Ramani Duraiswami and Xiaoyu Sun and Shuyan Dong},
  year = {2026},
  eprint = {2612.45136},
  archivePrefix = {arXiv},
  howpublished = {arXiv},
  doi = {10.48550/arxiv.2612.45136},
  url = {https://arxiv.org/abs/2612.45136}
}

@misc{salunkhe2026tool,
  title = {{Tool Marks: Tracing Distilled Models Through Their Tool Calls}},
  author = {Mithil Salunkhe and Shubeeksh Kumaran and Hunar Pasricha and Xinyun Zhang and Kevin Zhou and Volodymyr V. Kindratenko},
  year = {2026},
  eprint = {2612.43650},
  archivePrefix = {arXiv},
  howpublished = {arXiv},
  doi = {10.48550/arxiv.2612.43650},
  url = {https://arxiv.org/abs/2612.43650}
}

@article{zeng2026roll,
  title = {{Roll Out and Roll Back: Diffusion LLMs are Their Own Efficiency Teachers}},
  author = {Fanqin Zeng and Feng Hong and Yu Geng and Huangjie Zheng and Xiaofeng Cao and Ya Zhang and Bo Han and Yanfeng Wang and Jiangchao Yao},
  year = {2026},
  journal = {IEEE Transactions on Pattern Analysis and Machine Intelligence},
  doi = {10.1109/tpami.2026.3768438},
  url = {https://doi.org/10.1109/tpami.2026.3768438}
}

@misc{telila2026ufedproto,
  title = {{uFedProto: Unsupervised Prototype Based Federated Learning for Non-IID Load Forecasting}},
  author = {Yohannis Kifle Telila and Dumindu Tissera and Katarina Grolinger},
  year = {2026},
  eprint = {2612.47137},
  archivePrefix = {arXiv},
  howpublished = {arXiv cs.LG},
  doi = {10.1109/TSUSC.2026.3767491},
  url = {https://arxiv.org/abs/2612.47137}
}

@misc{hu2026recursive,
  title = {{Recursive Sim-to-Real: Co-Evolving a Simulator and a Policy through Physical Self-Improvement}},
  author = {Hanjiang Hu and Silong Yong and Cheng Yang and Menglei Chai and Spencer Ma and Bowei Li and Chen Cao and Leo Chenghui Li},
  year = {2026},
  eprint = {2612.46234},
  archivePrefix = {arXiv},
  howpublished = {arXiv},
  url = {https://arxiv.org/abs/2612.46234}
}

@article{chen2025large,
  title = {{Large Language Models (LLMs) for Network Traffic Prediction: A Trend-Aware Hybrid Framework}},
  author = {Yuzhou Chen and Kwok-Yan Lam and Feng Li},
  year = {2025},
  journal = {IEEE Internet of Things Journal},
  doi = {10.1109/jiot.2025.3636129},
  url = {https://doi.org/10.1109/jiot.2025.3636129}
}

@article{liu2025adversarial,
  title = {{Adversarial Vulnerabilities in Large Language Models for Time Series Forecasting}},
  author = {Fuqiang Liu and Sicong Jiang and Luis F. Miranda-Moreno and Seongjin Choi and Lijun Sun},
  year = {2025},
  journal = {International Conference on Artificial Intelligence and Statistics},
  doi = {10.48550/arxiv.2412.08099},
  url = {https://proceedings.mlr.press/v258/liu25l.html}
}

@misc{miller2024survey,
  title = {{A Survey of Deep Learning and Foundation Models for Time Series Forecasting}},
  author = {John Arthur Miller and Mohammed Aldosari and Farah Saeed and Nasid Habib Barna and Subas Rana and Ismailcem Budak Arpinar},
  year = {2024},
  howpublished = {arXiv},
  doi = {10.48550/arxiv.2401.13912},
  url = {http://arxiv.org/abs/2401.13912}
}
```

---
Machine-readable handoff: [`state/latest_plan.json`](https://raw.githubusercontent.com/faysalchowdhoury/scholar-radar/main/state/latest_plan.json). Figures/tables → `scholar-viz`; prose refinement → `scholar-humanize`.
