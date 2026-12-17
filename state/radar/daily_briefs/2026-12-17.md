# Scholar Radar Daily Brief: 2026-12-17

> 245 new works screened (openalex: 200, arxiv: 200, semantic_scholar: 100, crossref: 50, rss: 37). Profile: *ML for Smart & Sustainable Transportation and Grid-Interactive Cyber-Physical Systems*. Gap selected: **multimodal transformer × Smart & sustainable transportation** (gap score 5.737).

## 1. Working Title & Target Venues

**FLOWSENTRY: Attack-Aware Multimodal Forecasting with Language-Model Context for Network Traffic under Network Intrusions**

Target venues: IEEE T-ITS, KDD, NeurIPS, Transportation Research Part C, IEEE S&P, ACM CCS

## 2. Structured Abstract Draft

- **Background.** Road-network forecasting models are evaluated on a handful of small benchmarks and break when sensors churn, the graph changes, or the model must transfer to a new city.
- **Gap.** Recent multimodal transformer work is aimed at language and generic benchmarks, not at the sensor-level traffic state under attack. Today's crawl surfaced "From Offline Trajectories to Online Adaptation: A Multimodal JEPA Pretraining Study on Pokemon Red" (Amazon Science), which shows the multimodal transformer family moving fast. Of the 245 new papers we screened, none pairs multimodal transformers with network traffic.
- **Method.** We propose FLOWSENTRY. It couples a multimodal transformer fusing telemetry, maps and text, which aligns time series, road-graph tokens and operator notes in one attention space, with an LLM-conditioned forecaster that conditions numeric forecasts on retrieved event descriptions. A residual-consistency head flags nodes whose readings stop agreeing with their graph neighbours, so the forecaster can down-weight them online. Training mixes clean data with intrusion and prompt injection / jailbreak perturbations drawn from an explicit threat model.
- **Evaluation.** The protocol uses METR-LA / PEMS-BAY and LargeST, compares against iTransformer, Time-Series-Library and Chronos, and reports MAE / RMSE / MAPE at 15/30/60 min together with detection latency (ms).
- **Contribution.** If the hypothesis holds, operators get one model that forecasts and screens its own inputs. Short version: fewer silent failures. Code, attack scripts and splits will be public.

**Full paragraph:**

Road-network forecasting models are evaluated on a handful of small benchmarks and break when sensors churn, the graph changes, or the model must transfer to a new city. Recent multimodal transformer work is aimed at language and generic benchmarks, not at the sensor-level traffic state under attack. Today's crawl surfaced "From Offline Trajectories to Online Adaptation: A Multimodal JEPA Pretraining Study on Pokemon Red" (Amazon Science), which shows the multimodal transformer family moving fast. Of the 245 new papers we screened, none pairs multimodal transformers with network traffic. We propose FLOWSENTRY. It couples a multimodal transformer fusing telemetry, maps and text, which aligns time series, road-graph tokens and operator notes in one attention space, with an LLM-conditioned forecaster that conditions numeric forecasts on retrieved event descriptions. A residual-consistency head flags nodes whose readings stop agreeing with their graph neighbours, so the forecaster can down-weight them online. Training mixes clean data with intrusion and prompt injection / jailbreak perturbations drawn from an explicit threat model. The protocol uses METR-LA / PEMS-BAY and LargeST, compares against iTransformer, Time-Series-Library and Chronos, and reports MAE / RMSE / MAPE at 15/30/60 min together with detection latency (ms). If the hypothesis holds, operators get one model that forecasts and screens its own inputs. Short version: fewer silent failures. Code, attack scripts and splits will be public.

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

Reverse-literature check (live, query: `multimodal transformer large language model network traffic intrusion robust forecasting anomaly detection`, 15 candidates). Minimum novelty distance: **0.96** → clear.

| # | Closest Prior Work | What It Does | Stated Gap | Our Proposed Method | Novelty Distance |
|---|---|---|---|---|---|
| 1 | [Anomaly-PTG: A Time Series Data-Anomaly-Detection Transformer Framework in Multiple Scenar](https://doi.org/10.3390/electronics11233955) (2022) | In actual scenarios, industrial and cloud computing platforms usually need to monitor equipment and traffic anomalies through multivariable time series data | This paper proposes a time-series anomaly-detection framework for multiple scenarios, Anomaly-PTG (anomaly parallel transformer GRU), given the above limitations. | adds large language model, multimodal transformer, prompt injection / jailbreak; targets Smart & sustainable transportation; joint MMT+LLM forecasting with an online trust head trained against an explicit threat model | 0.96 |
| 2 | [A Survey of Large Language Models for Traffic Forecasting: Methods and Applications](https://doi.org/10.1109/tbdata.2026.3668685) (2026) | Large Language Models (LLMs) have achieved prominent success in various applications, driven by their foundational capabilities and strong generalization potential | This survey identifies three key limitations of current works: (1) LLM-based traffic models face practical deployment hurdles; (2) there lacks a unified benchmark across various applications; (3) resident privacy protec… | adds multimodal transformer, intrusion, prompt injection / jailbreak; targets Smart & sustainable transportation; joint MMT+LLM forecasting with an online trust head trained against an explicit threat model | 0.965 |
| 3 | [Hybrid Model for Network Traffic Anomaly Detection Based on Parallel Two-Stage Feature Fus](https://doi.org/10.1109/access.2025.3538319) (2025) | The increasing frequency and complexity of network attacks underscore the need for robust detection models capable of accurately identifying malicious activities in network traffic | No stated limitation; method uses a conventional pipeline | adds large language model, multimodal transformer, prompt injection / jailbreak; targets Smart & sustainable transportation; joint MMT+LLM forecasting with an online trust head trained against an explicit threat model | 0.969 |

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
| 1 | Tcell: Mitigating Harmful Fine-tuning for Large Language Models via Gradient Alignment | Tiansheng Huang, Virat Shejwalkar, Oscar Chang et al. (Georgia Tech) | [arXiv:2612.25747](https://arxiv.org/abs/2612.25747) | [GitHub](https://github.com/git-disl/Tcell) | From georgia tech; uses large language model; touches v2x / cyber-physical security; code released (score 0.51). |
| 2 | Building planetary resilience against disease outbreaks |  (Google Research) | [blog](https://research.google/blog/building-planetary-resilience-against-disease-outbreaks/) | – | From google research; touches ev charging-load forecasting & grid resilience; same-day lab release (score 0.50). |
| 3 | Large Language Model-Based Agents for Software Engineering: A Survey | Liu Jun-wei, Kaixin Wang, Yixuan Chen et al. (UIUC) | [doi:10.1145/3796507](https://doi.org/10.1145/3796507) | [GitHub](https://github.com/FudanSELab/Agent4SE-Paper-List) | From uiuc; uses large language model, llm agent; code released (score 0.50). |
| 4 | Hindsight Process Reward Modeling for Reinforcement Learning of Multi-turn LLM Agents | Woogyeol Jin, Juyong Lee, Zhiyuan He et al. (Microsoft Research) | [arXiv:2612.25436](https://arxiv.org/abs/2612.25436) | – | From microsoft research; uses large language model, llm agent; touches smart & sustainable transportation (score 0.49). |
| 5 | It's the Decoder, Not the Representation: Frozen Generalist Transformers for 3D Medical Segmentation | Jayaraman J. Thiagarajan, Rushil Anirudh, Mahima Chaudhary (Amazon Science) | [arXiv:2612.25821](https://arxiv.org/abs/2612.25821) | – | From amazon science; uses foundation model, transformer; touches ev charging-load forecasting & grid resilience (score 0.49). |
| 6 | Actively Managed Carbon Provenance for Battery Energy Storage | Gejia Zhang, Robert Mieth | [arXiv:2612.25833](https://arxiv.org/abs/2612.25833) | – | Touches predictive energy & emissions modeling (score 0.48). |
| 7 | Benchmarking the Transferability of Vision Foundation Models to Medical Image Classification | Fuping Wu, Xi Jia, Rima Mustafa et al. (University of Oxford) | [arXiv:2612.25528](https://arxiv.org/abs/2612.25528) | [GitHub](https://github.com/FupingWu90/FMMIC) | From university of oxford; uses foundation model, transformer; code released (score 0.47). |
| 8 | Cut Diffusion Model Latency on RTX GPUs with Torch-TensorRT-RTX | Victor Stone (NVIDIA) | [blog](https://developer.nvidia.com/blog/cut-diffusion-model-latency-on-rtx-gpus-with-torch-tensorrt-rtx/) | – | From nvidia; uses diffusion model; same-day lab release (score 0.45). |
| 9 | Coop3rSLAM: Infrastructure-less Cooperative SLAM with Feed-forward 3D Reconstruction Priors | Justin Yue, Anatulya Nandi, Neda Farahmandi et al. (UIUC) | [arXiv:2612.25705](https://arxiv.org/abs/2612.25705) | – | From uiuc; uses foundation model, llm agent; touches smart & sustainable transportation (score 0.45). |
| 10 | Dual-Null LoRA: Decoupling Fine-Tuning Updates from Safety Alignment | Markus Hisch, Yi Ren, Yarin Gal et al. (University of Oxford) | [arXiv:2612.25563](https://arxiv.org/abs/2612.25563) | – | From university of oxford; uses large language model; touches v2x / cyber-physical security (score 0.43). |
| 11 | SCAMBRIDGE: Bridging Language Models and Humans in Scam Detection through Psychological Techniques | Zhiqi Wang, Yichi Zhang, Xiaozhi Yang et al. | [arXiv:2612.26774](https://arxiv.org/abs/2612.26774) | [GitHub](https://github.com/ZhiqiEliWang/scambridge) | Uses large language model; touches v2x / cyber-physical security; code released (score 0.43). |
| 12 | Into the Unknown: Benchmarking AI agents on open scientific research problems | Seungone Kim, Jiayi Geng, Young-Jun Lee et al. (Stanford University, Carnegie Mellon University) | [doi:10.21203/rs.3.rs-11776741/v1](https://doi.org/10.21203/rs.3.rs-11776741/v1) | – | From stanford university, carnegie mellon university; uses llm agent (score 0.42). |

## 8. Trend Radar

- **Emerging keyphrases:** language, agents, data, learning, training, accuracy, generation, reasoning, visual, code, systems, neural
- **Architectures today:** large language model (89), llm agent (32), multimodal transformer (26), reinforcement learning (16), transformer (13), foundation model (6), diffusion model (6), state space model (3)
- **Threat models today:** intrusion (2), prompt injection / jailbreak (2), data poisoning / backdoor (1), privacy inference (1)
- **Datasets mentioned:** Nymeria (1), Internet (1), AlpacaEval (1), Odysseys (1), BREAK (1), Vietnamese (1)
- **Cluster** (236 papers): language, agents, data, learning, training, accuracy
- **Stated limitations / future-work hooks:**
  - *Machine Learning-Enhanced Methane Sensing for Energy Resource Management for Coa*: "Detection methods such as cavity ring-down spectroscopy provide precise quantification but are too costly for distributed field-based systems."
  - *Knowing Where to Go: Generalizing Mobile Manipulation to Unseen Environments fro*: "A key limitation of current vision-language-action models (VLAs) for mobile manipulation is that even policies that reliably perform a task in familiar environments often fail to generalize to unseen multi-room layouts."
  - *PhysFD: Synthesizing Signals from Physics for Fault Diagnosis Foundation Models*: "This development is fundamentally constrained by triple bottlenecks: extreme dataset imbalance stemming from isolated collection; incomplete coverage of the physical condition space due to discrete and sparse operating c"
  - *Agentic visual retrieval-augmented generation for evidence-grounded land-use cha*: "To address this limitation, we propose Agentic Visual RAG, a software framework that retrieves similar reference images, conditions a VLM's geospatial interpretation on the class labels of those neighbors, and verifies t"
- **Ranked cross-domain gaps:**
  - multimodal transformer × Smart & sustainable transportation: score 5.737 (26 arch papers, 17 domain papers, 0 at the intersection)
  - multimodal transformer × V2X / cyber-physical security: score 5.622 (26 arch papers, 14 domain papers, 0 at the intersection)
  - foundation model × V2X / cyber-physical security: score 5.622 (6 arch papers, 14 domain papers, 0 at the intersection)
  - multimodal transformer × EV charging-load forecasting & grid resilience: score 5.4 (26 arch papers, 9 domain papers, 0 at the intersection)
  - state space model × EV charging-load forecasting & grid resilience: score 5.331 (3 arch papers, 9 domain papers, 0 at the intersection)

## 9. Copy-Paste LaTeX Publication Outline

```latex
\documentclass[journal]{IEEEtran}
\usepackage{amsmath,amssymb,booktabs,graphicx,algorithm,algpseudocode,hyperref}
\title{FLOWSENTRY: Attack-Aware Multimodal Forecasting with Language-Model Context for Network Traffic under Network Intrusions}
\author{Author Names\thanks{Affiliations.}}
\begin{document}
\maketitle
\begin{abstract}
Road-network forecasting models are evaluated on a handful of small benchmarks and break when sensors churn, the graph changes, or the model must transfer to a new city. Recent multimodal transformer work is aimed at language and generic benchmarks, not at the sensor-level traffic state under attack. Today's crawl surfaced "From Offline Trajectories to Online Adaptation: A Multimodal JEPA Pretraining Study on Pokemon Red" (Amazon Science), which shows the multimodal transformer family moving fast. Of the 245 new papers we screened, none pairs multimodal transformers with network traffic. We propose FLOWSENTRY. It couples a multimodal transformer fusing telemetry, maps and text, which aligns time series, road-graph tokens and operator notes in one attention space, with an LLM-conditioned forecaster that conditions numeric forecasts on retrieved event descriptions. A residual-consistency head flags nodes whose readings stop agreeing with their graph neighbours, so the forecaster can down-weight them online. Training mixes clean data with intrusion and prompt injection / jailbreak perturbations drawn from an explicit threat model. The protocol uses METR-LA / PEMS-BAY and LargeST, compares against iTransformer, Time-Series-Library and Chronos, and reports MAE / RMSE / MAPE at 15/30/60 min together with detection latency (ms). If the hypothesis holds, operators get one model that forecasts and screens its own inputs. Short version: fewer silent failures. Code, attack scripts and splits will be public.
\end{abstract}
\begin{IEEEkeywords}
multimodal transformer, large language model, network traffic, intrusion, robust forecasting, anomaly detection
\end{IEEEkeywords}

\section{Introduction}
% Motivation: Smart \& sustainable transportation; gap: multimodal transformer x Smart \& sustainable transportation under attack.
% Contributions (3 bullets): model, trust head + threat model, open benchmark protocol.
Recent work \cite{huang2026tcell,anon2026building,junwei2026large,jin2026hindsight,thiagarajan2026decoder} ...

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

\section{Method: FLOWSENTRY}
\begin{algorithm}[t]
\caption{FLOWSENTRY training loop}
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
\caption{Closest prior work vs.\ FLOWSENTRY}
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
@misc{huang2026tcell,
  title = {{Tcell: Mitigating Harmful Fine-tuning for Large Language Models via Gradient Alignment}},
  author = {Tiansheng Huang and Virat Shejwalkar and Oscar Chang and Ling Liu},
  year = {2026},
  eprint = {2612.25747},
  archivePrefix = {arXiv},
  howpublished = {arXiv},
  url = {https://arxiv.org/abs/2612.25747}
}

@misc{anon2026building,
  title = {{Building planetary resilience against disease outbreaks}},
  author = {Anonymous},
  year = {2026},
  howpublished = {Google Research blog},
  url = {https://research.google/blog/building-planetary-resilience-against-disease-outbreaks/}
}

@article{junwei2026large,
  title = {{Large Language Model-Based Agents for Software Engineering: A Survey}},
  author = {Liu Jun-wei and Kaixin Wang and Yixuan Chen and Xin Peng and Zhenpeng Chen and Lingming Zhang and Yiling Lou},
  year = {2026},
  journal = {ACM Transactions on Software Engineering and Methodology},
  doi = {10.1145/3796507},
  url = {https://doi.org/10.1145/3796507}
}

@misc{jin2026hindsight,
  title = {{Hindsight Process Reward Modeling for Reinforcement Learning of Multi-turn LLM Agents}},
  author = {Woogyeol Jin and Juyong Lee and Zhiyuan He and Yuqing Yang and Kimin Lee},
  year = {2026},
  eprint = {2612.25436},
  archivePrefix = {arXiv},
  howpublished = {arXiv},
  url = {https://arxiv.org/abs/2612.25436}
}

@misc{thiagarajan2026decoder,
  title = {{It's the Decoder, Not the Representation: Frozen Generalist Transformers for 3D Medical Segmentation}},
  author = {Jayaraman J. Thiagarajan and Rushil Anirudh and Mahima Chaudhary},
  year = {2026},
  eprint = {2612.25821},
  archivePrefix = {arXiv},
  howpublished = {arXiv},
  url = {https://arxiv.org/abs/2612.25821}
}

@misc{zhang2026actively,
  title = {{Actively Managed Carbon Provenance for Battery Energy Storage}},
  author = {Gejia Zhang and Robert Mieth},
  year = {2026},
  eprint = {2612.25833},
  archivePrefix = {arXiv},
  howpublished = {arXiv math.OC},
  url = {https://arxiv.org/abs/2612.25833}
}

@misc{wu2026benchmarking,
  title = {{Benchmarking the Transferability of Vision Foundation Models to Medical Image Classification}},
  author = {Fuping Wu and Xi Jia and Rima Mustafa and Mateusz C. Florkow and Tobias H. Dovmark and Jiahua Li and David Preiss and Katherine R. Bull and Jemma C. Hopewell and Joanna M. M. Howson and Thomas E. Nichols and Bartłomiej W. Papież},
  year = {2026},
  eprint = {2612.25528},
  archivePrefix = {arXiv},
  howpublished = {arXiv},
  url = {https://arxiv.org/abs/2612.25528}
}

@misc{stone2026diffusion,
  title = {{Cut Diffusion Model Latency on RTX GPUs with Torch-TensorRT-RTX}},
  author = {Victor Stone},
  year = {2026},
  howpublished = {NVIDIA blog},
  url = {https://developer.nvidia.com/blog/cut-diffusion-model-latency-on-rtx-gpus-with-torch-tensorrt-rtx/}
}

@misc{yue2026coop,
  title = {{Coop3rSLAM: Infrastructure-less Cooperative SLAM with Feed-forward 3D Reconstruction Priors}},
  author = {Justin Yue and Anatulya Nandi and Neda Farahmandi and Stanley Lew and Xiang Chen and Jiasi Chen and Srikanth V. Krishnamurthy and Hang Qiu},
  year = {2026},
  eprint = {2612.25705},
  archivePrefix = {arXiv},
  howpublished = {arXiv},
  url = {https://arxiv.org/abs/2612.25705}
}

@misc{hisch2026dual,
  title = {{Dual-Null LoRA: Decoupling Fine-Tuning Updates from Safety Alignment}},
  author = {Markus Hisch and Yi Ren and Yarin Gal and Lin Li},
  year = {2026},
  eprint = {2612.25563},
  archivePrefix = {arXiv},
  howpublished = {arXiv},
  url = {https://arxiv.org/abs/2612.25563}
}

@misc{wang2026scambridge,
  title = {{SCAMBRIDGE: Bridging Language Models and Humans in Scam Detection through Psychological Techniques}},
  author = {Zhiqi Wang and Yichi Zhang and Xiaozhi Yang and Dongwon Lee and Yuchen Yang},
  year = {2026},
  eprint = {2612.26774},
  archivePrefix = {arXiv},
  howpublished = {arXiv cs.CR},
  url = {https://arxiv.org/abs/2612.26774}
}

@article{kim2026into,
  title = {{Into the Unknown: Benchmarking AI agents on open scientific research problems}},
  author = {Seungone Kim and Jiayi Geng and Young-Jun Lee and Bo Liu and Juyoung Suk and Nicholas Lubbers and Mitchell Wood and Marcus Michael Noack and Yong-Xin Yao and Yuan Shi and Roxana Bujack and Cristina Garcia Cardona and others},
  year = {2026},
  journal = {Research Square},
  doi = {10.21203/rs.3.rs-11776741/v1},
  url = {https://doi.org/10.21203/rs.3.rs-11776741/v1}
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
