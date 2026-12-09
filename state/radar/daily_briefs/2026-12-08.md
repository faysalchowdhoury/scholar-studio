# Scholar Radar Daily Brief: 2026-12-08

> 232 new works screened (openalex: 65, arxiv: 200, semantic_scholar: 100, crossref: 50, rss: 12). Profile: *ML for Smart & Sustainable Transportation and Grid-Interactive Cyber-Physical Systems*. Gap selected: **multimodal transformer × Smart & sustainable transportation** (gap score 6.0).

## 1. Working Title & Target Venues

**AEGIS-ST: Attack-Aware Multimodal Forecasting with Language-Model Context for Network Traffic under Network Intrusions**

Target venues: IEEE T-ITS, KDD, NeurIPS, Transportation Research Part C, IEEE S&P, ACM CCS

## 2. Structured Abstract Draft

- **Background.** Road-network forecasting models are evaluated on a handful of small benchmarks and break when sensors churn, the graph changes, or the model must transfer to a new city.
- **Gap.** Recent multimodal transformer work is aimed at language and generic benchmarks, not at the sensor-level traffic state under attack. Today's crawl surfaced "FedSA: federated structure aggregation for LLM-augmented multimodal CTR prediction" (Microsoft Research), which shows the multimodal transformer family moving fast. Of the 232 new papers we screened, none pairs multimodal transformers with network traffic.
- **Method.** We propose AEGIS-ST. It couples a multimodal transformer fusing telemetry, maps and text, which aligns time series, road-graph tokens and operator notes in one attention space, with an LLM-conditioned forecaster that conditions numeric forecasts on retrieved event descriptions. A residual-consistency head flags nodes whose readings stop agreeing with their graph neighbours, so the forecaster can down-weight them online. Training mixes clean data with intrusion and prompt injection / jailbreak perturbations drawn from an explicit threat model.
- **Evaluation.** The protocol uses METR-LA / PEMS-BAY and LargeST, compares against iTransformer, Time-Series-Library and Chronos, and reports MAE / RMSE / MAPE at 15/30/60 min together with detection latency (ms).
- **Contribution.** If the hypothesis holds, operators get one model that forecasts and screens its own inputs. Short version: fewer silent failures. Code, attack scripts and splits will be public.

**Full paragraph:**

Road-network forecasting models are evaluated on a handful of small benchmarks and break when sensors churn, the graph changes, or the model must transfer to a new city. Recent multimodal transformer work is aimed at language and generic benchmarks, not at the sensor-level traffic state under attack. Today's crawl surfaced "FedSA: federated structure aggregation for LLM-augmented multimodal CTR prediction" (Microsoft Research), which shows the multimodal transformer family moving fast. Of the 232 new papers we screened, none pairs multimodal transformers with network traffic. We propose AEGIS-ST. It couples a multimodal transformer fusing telemetry, maps and text, which aligns time series, road-graph tokens and operator notes in one attention space, with an LLM-conditioned forecaster that conditions numeric forecasts on retrieved event descriptions. A residual-consistency head flags nodes whose readings stop agreeing with their graph neighbours, so the forecaster can down-weight them online. Training mixes clean data with intrusion and prompt injection / jailbreak perturbations drawn from an explicit threat model. The protocol uses METR-LA / PEMS-BAY and LargeST, compares against iTransformer, Time-Series-Library and Chronos, and reports MAE / RMSE / MAPE at 15/30/60 min together with detection latency (ms). If the hypothesis holds, operators get one model that forecasts and screens its own inputs. Short version: fewer silent failures. Code, attack scripts and splits will be public.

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

Reverse-literature check (live, query: `multimodal transformer large language model network traffic intrusion robust forecasting anomaly detection`, 15 candidates). Minimum novelty distance: **0.955** → clear.

| # | Closest Prior Work | What It Does | Stated Gap | Our Proposed Method | Novelty Distance |
|---|---|---|---|---|---|
| 1 | [Anomaly-PTG: A Time Series Data-Anomaly-Detection Transformer Framework in Multiple Scenar](https://doi.org/10.3390/electronics11233955) (2022) | In actual scenarios, industrial and cloud computing platforms usually need to monitor equipment and traffic anomalies through multivariable time series data | This paper proposes a time-series anomaly-detection framework for multiple scenarios, Anomaly-PTG (anomaly parallel transformer GRU), given the above limitations. | adds large language model, multimodal transformer, prompt injection / jailbreak; targets Smart & sustainable transportation; joint MMT+LLM forecasting with an online trust head trained against an explicit threat model | 0.955 |
| 2 | [A Survey of Large Language Models for Traffic Forecasting: Methods and Applications](https://doi.org/10.1109/tbdata.2026.3668685) (2026) | Large Language Models (LLMs) have achieved prominent success in various applications, driven by their foundational capabilities and strong generalization potential | This survey identifies three key limitations of current works: (1) LLM-based traffic models face practical deployment hurdles; (2) there lacks a unified benchmark across various applications; (3) resident privacy protec… | adds multimodal transformer, intrusion, prompt injection / jailbreak; targets Smart & sustainable transportation; joint MMT+LLM forecasting with an online trust head trained against an explicit threat model | 0.964 |
| 3 | [A Survey on Explainable Artificial Intelligence for Internet Traffic Classification and Pr](https://doi.org/10.1109/comst.2024.3504955) (2024) | With the increasing complexity and scale of modern networks, the demand for transparent and interpretable Artificial Intelligence (AI) models has surged | No stated limitation; method uses a conventional pipeline | adds large language model, multimodal transformer, prompt injection / jailbreak; targets Smart & sustainable transportation; joint MMT+LLM forecasting with an online trust head trained against an explicit threat model | 0.966 |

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
| 1 | Secure and Equitable Transportation Planning in the Quantum Age: A Framework for Privacy-Preserving Mobility Data Using  | Rupesh K. Yadav, Manoj K. Jha, Corey D. Harper (Carnegie Mellon University) | [doi:10.3390/app162312085](https://doi.org/10.3390/app162312085) | – | From carnegie mellon university; touches smart & sustainable transportation; threat model: privacy inference (score 0.56). |
| 2 | Certified Training Removes Low-Weight Failures of Neural Quantum Error Correction Decoders | Kazi Mahathir Rahman, Kazi Yeasir Arafat | [arXiv:2612.11630](https://arxiv.org/abs/2612.11630) | [GitHub](https://github.com/ZynoTech-Intelligence/certified-qec-decoders) | Uses graph neural network; touches v2x / cyber-physical security; code released (score 0.50). |
| 3 | Global models, local rivers: our flood forecasting pilot with the WMO |  (Google Research) | [blog](https://research.google/blog/global-models-local-rivers-our-flood-forecasting-pilot-with-the-wmo/) | – | From google research; touches predictive energy & emissions modeling; same-day lab release (score 0.48). |
| 4 | Hierarchical multi-scale dynamic graph neural network with adaptive spatio-temporal fusion for photovoltaic power foreca | Jujie Wang, Minghong Chen, Xiawei Wu et al. | [doi:10.1016/j.ins.2026.124522](https://doi.org/10.1016/j.ins.2026.124522) | – | Uses temporal graph network, graph neural network; touches smart & sustainable transportation (score 0.48). |
| 5 | GraphInstruct: empowering large language models with graph understanding and reasoning capability | Zihan Luo, Xiran Song, Hong Bing Huang et al. (Microsoft Research) | [doi:10.1007/s11704-025-51382-0](https://doi.org/10.1007/s11704-025-51382-0) | – | From microsoft research; uses large language model (score 0.47). |
| 6 | PIC-VAE: A Physics-Informed Causal Variational Autoencoder for Real-Time Anomaly Detection | Jayanth Shreekumar, Sabine Brunswicker | [arXiv:2612.11664](https://arxiv.org/abs/2612.11664) | – | Uses transformer, physics-informed neural network; touches v2x / cyber-physical security; threat model: intrusion (score 0.47). |
| 7 | A structure-aware Graph Transformer with multi-hop propagation for network intrusion detection | Xu Yang, Jin Xue, Jian Huang et al. | [doi:10.1016/j.comnet.2026.113000](https://www.semanticscholar.org/paper/1f3655f40d774f576732356d09bf5b2ba850002f) | – | Uses transformer; touches v2x / cyber-physical security; threat model: intrusion (score 0.46). |
| 8 | Self-Driving Laboratories for Liquid Electrolyte Discovery: From Diffusion-Controlled to Convective Systems | Mehdi Karbak, Shoichi Matsuda, Yang Cao et al. (University of Washington) | [doi:10.26434/chemrxiv.15013441/v1](https://doi.org/10.26434/chemrxiv.15013441/v1) | – | From university of washington; uses large language model; touches predictive energy & emissions modeling (score 0.46). |
| 9 | Obfuscation as the Next Stage of Prompt Injections | Andrei Baroian, Jie Zhang, Avital Shafran et al. | [arXiv:2612.11588](https://arxiv.org/abs/2612.11588) | [GitHub](https://github.com/baroian/dolos-promptware) | Touches v2x / cyber-physical security; threat model: prompt injection / jailbreak; code released (score 0.43). |
| 10 | LoopTransX: Lossless Acceleration of Looped Transformer Decoding on Mobile NPUs | Taehwan Park, Joonha Park, Jaeyun Shim et al. (NVIDIA) | [arXiv:2612.08874](https://arxiv.org/abs/2612.08874) | – | From nvidia; uses transformer (score 0.42). |
| 11 | FedSA: federated structure aggregation for LLM-augmented multimodal CTR prediction | Mingzhe Han, Jiahao Liu, Dongsheng Li et al. (Microsoft Research) | [doi:10.1186/s40537-026-01596-1](https://doi.org/10.1186/s40537-026-01596-1) | – | From microsoft research; uses large language model, multimodal transformer (score 0.42). |
| 12 | Agents Need Protocols, Not API Wrappers | Tanush Sharanarthi, Sreenidhi Polineni (IBM Research) | [doi:10.1145/3830910](https://doi.org/10.1145/3830910) | – | From ibm research; uses llm agent (score 0.42). |

## 8. Trend Radar

- **Emerging keyphrases:** language, data, training, learning, reasoning, systems, agents, generation, time, prediction, error, accuracy
- **Architectures today:** large language model (78), llm agent (23), multimodal transformer (19), transformer (14), reinforcement learning (12), foundation model (9), mixture of experts (5), graph neural network (4)
- **Threat models today:** intrusion (4), prompt injection / jailbreak (4), privacy inference (1), data poisoning / backdoor (1)
- **Datasets mentioned:** Yellow Taxi (1), DROID (1), GAIA (1), SQA3D (1), MIMIC-IV Demo (1), Mandarin-English SEAME (1)
- **Cluster** (221 papers): language, data, training, learning, reasoning, systems
- **Stated limitations / future-work hooks:**
  - *Self-Driving Laboratories for Liquid Electrolyte Discovery: From Diffusion-Contr*: "Although active-learning strategies in diffusion-controlled electrolyte SDLs report five- to tenfold reductions in experimental burden, comparable acceleration in flow-battery systems is limited primarily by measurement "
  - *FedSA: federated structure aggregation for LLM-augmented multimodal CTR predicti*: "To address this limitation, we propose a structure aggregation paradigm that uses global anchor features to aggregate the interaction structures learned by different clients and trains a global model using uploaded inter"
  - *cd1: Reinforcing Causal Diffusion Language Models with Exact Likelihood Policy O*: "However, existing practice largely inherits its decoding order and reinforcement learning (RL) objective from bidirectional DLMs, leaving principles specific to the causal setting underexplored."
  - *Federated Learning vs TabPFN: Does Data Federation Still Add Value for Rare Clin*: "However, federations may be costly to set up, involve residual privacy risks, and prior work also shows that not all sites may benefit from them."
- **Ranked cross-domain gaps:**
  - multimodal transformer × Smart & sustainable transportation: score 6.0 (19 arch papers, 25 domain papers, 0 at the intersection)
  - foundation model × Smart & sustainable transportation: score 6.0 (9 arch papers, 25 domain papers, 0 at the intersection)
  - multimodal transformer × V2X / cyber-physical security: score 5.539 (19 arch papers, 12 domain papers, 0 at the intersection)
  - foundation model × V2X / cyber-physical security: score 5.539 (9 arch papers, 12 domain papers, 0 at the intersection)
  - multimodal transformer × Predictive energy & emissions modeling: score 5.171 (19 arch papers, 5 domain papers, 0 at the intersection)

## 9. Copy-Paste LaTeX Publication Outline

```latex
\documentclass[journal]{IEEEtran}
\usepackage{amsmath,amssymb,booktabs,graphicx,algorithm,algpseudocode,hyperref}
\title{AEGIS-ST: Attack-Aware Multimodal Forecasting with Language-Model Context for Network Traffic under Network Intrusions}
\author{Author Names\thanks{Affiliations.}}
\begin{document}
\maketitle
\begin{abstract}
Road-network forecasting models are evaluated on a handful of small benchmarks and break when sensors churn, the graph changes, or the model must transfer to a new city. Recent multimodal transformer work is aimed at language and generic benchmarks, not at the sensor-level traffic state under attack. Today's crawl surfaced "FedSA: federated structure aggregation for LLM-augmented multimodal CTR prediction" (Microsoft Research), which shows the multimodal transformer family moving fast. Of the 232 new papers we screened, none pairs multimodal transformers with network traffic. We propose AEGIS-ST. It couples a multimodal transformer fusing telemetry, maps and text, which aligns time series, road-graph tokens and operator notes in one attention space, with an LLM-conditioned forecaster that conditions numeric forecasts on retrieved event descriptions. A residual-consistency head flags nodes whose readings stop agreeing with their graph neighbours, so the forecaster can down-weight them online. Training mixes clean data with intrusion and prompt injection / jailbreak perturbations drawn from an explicit threat model. The protocol uses METR-LA / PEMS-BAY and LargeST, compares against iTransformer, Time-Series-Library and Chronos, and reports MAE / RMSE / MAPE at 15/30/60 min together with detection latency (ms). If the hypothesis holds, operators get one model that forecasts and screens its own inputs. Short version: fewer silent failures. Code, attack scripts and splits will be public.
\end{abstract}
\begin{IEEEkeywords}
multimodal transformer, large language model, network traffic, intrusion, robust forecasting, anomaly detection
\end{IEEEkeywords}

\section{Introduction}
% Motivation: Smart \& sustainable transportation; gap: multimodal transformer x Smart \& sustainable transportation under attack.
% Contributions (3 bullets): model, trust head + threat model, open benchmark protocol.
Recent work \cite{yadav2026secure,rahman2026certified,anon2026global,wang2027hierarchical,luo2026graphinstruct} ...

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

\section{Method: AEGIS-ST}
\begin{algorithm}[t]
\caption{AEGIS-ST training loop}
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
\caption{Closest prior work vs.\ AEGIS-ST}
\begin{tabular}{p{2.6cm}p{2.6cm}p{2.6cm}}
\toprule
Prior work & What it does & Our difference \\
\midrule
    Anomaly-PTG: A Time Series Data-Anomaly-Detection Transforme (2022) & In actual scenarios, industrial and cloud computing platforms usually need to monitor equi & adds large language model, multimodal transformer, prompt injection / jailbreak; targets S \\
    A Survey of Large Language Models for Traffic Forecasting: M (2026) & Large Language Models (LLMs) have achieved prominent success in various applications, driv & adds multimodal transformer, intrusion, prompt injection / jailbreak; targets Smart \& sust \\
    A Survey on Explainable Artificial Intelligence for Internet (2024) & With the increasing complexity and scale of modern networks, the demand for transparent an & adds large language model, multimodal transformer, prompt injection / jailbreak; targets S \\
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
@article{yadav2026secure,
  title = {{Secure and Equitable Transportation Planning in the Quantum Age: A Framework for Privacy-Preserving Mobility Data Using Quantum-Resilient Cryptography}},
  author = {Rupesh K. Yadav and Manoj K. Jha and Corey D. Harper},
  year = {2026},
  journal = {Applied Sciences},
  doi = {10.3390/app162312085},
  url = {https://doi.org/10.3390/app162312085}
}

@misc{rahman2026certified,
  title = {{Certified Training Removes Low-Weight Failures of Neural Quantum Error Correction Decoders}},
  author = {Kazi Mahathir Rahman and Kazi Yeasir Arafat},
  year = {2026},
  eprint = {2612.11630},
  archivePrefix = {arXiv},
  howpublished = {arXiv cs.LG},
  url = {https://arxiv.org/abs/2612.11630}
}

@misc{anon2026global,
  title = {{Global models, local rivers: our flood forecasting pilot with the WMO}},
  author = {Anonymous},
  year = {2026},
  howpublished = {Google Research blog},
  url = {https://research.google/blog/global-models-local-rivers-our-flood-forecasting-pilot-with-the-wmo/}
}

@article{wang2027hierarchical,
  title = {{Hierarchical multi-scale dynamic graph neural network with adaptive spatio-temporal fusion for photovoltaic power forecasting}},
  author = {Jujie Wang and Minghong Chen and Xiawei Wu and Xuecheng He},
  year = {2027},
  journal = {Information Sciences},
  doi = {10.1016/j.ins.2026.124522},
  url = {https://doi.org/10.1016/j.ins.2026.124522}
}

@article{luo2026graphinstruct,
  title = {{GraphInstruct: empowering large language models with graph understanding and reasoning capability}},
  author = {Zihan Luo and Xiran Song and Hong Bing Huang and Jianxun Lian and Chenhao Zhang and Jinqi Jiang and Xing Xie and Hai Jin},
  year = {2026},
  journal = {Frontiers of Computer Science},
  doi = {10.1007/s11704-025-51382-0},
  url = {https://doi.org/10.1007/s11704-025-51382-0}
}

@misc{shreekumar2026physics,
  title = {{PIC-VAE: A Physics-Informed Causal Variational Autoencoder for Real-Time Anomaly Detection}},
  author = {Jayanth Shreekumar and Sabine Brunswicker},
  year = {2026},
  eprint = {2612.11664},
  archivePrefix = {arXiv},
  howpublished = {arXiv cs.LG},
  url = {https://arxiv.org/abs/2612.11664}
}

@article{yang2027structure,
  title = {{A structure-aware Graph Transformer with multi-hop propagation for network intrusion detection}},
  author = {Xu Yang and Jin Xue and Jian Huang and Jing-Jing Gao and Xian Zhou and Kai-Xiang Peng},
  year = {2027},
  journal = {Computer Networks},
  doi = {10.1016/j.comnet.2026.113000},
  url = {https://www.semanticscholar.org/paper/1f3655f40d774f576732356d09bf5b2ba850002f}
}

@article{karbak2026self,
  title = {{Self-Driving Laboratories for Liquid Electrolyte Discovery: From Diffusion-Controlled to Convective Systems}},
  author = {Mehdi Karbak and Shoichi Matsuda and Yang Cao and Haley Petersen and Ruozhu Feng and Heather Job and Jie Xiao and Alán Aspuru‐Guzik and Wei Wang and Yangang Liang},
  year = {2026},
  journal = {ChemRxiv},
  doi = {10.26434/chemrxiv.15013441/v1},
  url = {https://doi.org/10.26434/chemrxiv.15013441/v1}
}

@misc{baroian2026obfuscation,
  title = {{Obfuscation as the Next Stage of Prompt Injections}},
  author = {Andrei Baroian and Jie Zhang and Avital Shafran and Florian Tramèr},
  year = {2026},
  eprint = {2612.11588},
  archivePrefix = {arXiv},
  howpublished = {arXiv cs.CR},
  url = {https://arxiv.org/abs/2612.11588}
}

@misc{park2026looptransx,
  title = {{LoopTransX: Lossless Acceleration of Looped Transformer Decoding on Mobile NPUs}},
  author = {Taehwan Park and Joonha Park and Jaeyun Shim and Seonjin Na and Taesik Gong},
  year = {2026},
  eprint = {2612.08874},
  archivePrefix = {arXiv},
  howpublished = {arXiv},
  url = {https://arxiv.org/abs/2612.08874}
}

@article{han2026fedsa,
  title = {{FedSA: federated structure aggregation for LLM-augmented multimodal CTR prediction}},
  author = {Mingzhe Han and Jiahao Liu and Dongsheng Li and Jiankui Zhou and Hansu Gu and Peng Zhang and Ning Gu and Tun Lu},
  year = {2026},
  journal = {Journal Of Big Data},
  doi = {10.1186/s40537-026-01596-1},
  url = {https://doi.org/10.1186/s40537-026-01596-1}
}

@article{sharanarthi2026agents,
  title = {{Agents Need Protocols, Not API Wrappers}},
  author = {Tanush Sharanarthi and Sreenidhi Polineni},
  year = {2026},
  journal = {ACM AI Letters},
  doi = {10.1145/3830910},
  url = {https://doi.org/10.1145/3830910}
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

@article{nascita2024survey,
  title = {{A Survey on Explainable Artificial Intelligence for Internet Traffic Classification and Prediction, and Intrusion Detection}},
  author = {Alfredo Nascita and Giuseppe Aceto and Domenico Ciuonzo and Antonio Montieri and Valerio Persico and Antonio Pescapè},
  year = {2024},
  journal = {IEEE Communications Surveys \& Tutorials},
  doi = {10.1109/comst.2024.3504955},
  url = {https://doi.org/10.1109/comst.2024.3504955}
}
```

---
Machine-readable handoff: [`state/latest_plan.json`](https://raw.githubusercontent.com/faysalchowdhoury/scholar-radar/main/state/latest_plan.json). Figures/tables → `scholar-viz`; prose refinement → `scholar-humanize`.
