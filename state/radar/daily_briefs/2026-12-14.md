# Scholar Radar Daily Brief: 2026-12-14

> 164 new works screened (openalex: 37, arxiv: 163, semantic_scholar: 100, crossref: 50, rss: 6). Profile: *ML for Smart & Sustainable Transportation and Grid-Interactive Cyber-Physical Systems*. Gap selected: **foundation model × Smart & sustainable transportation** (gap score 5.808).

## 1. Working Title & Target Venues

**ECOSCAN: Attack-Aware Foundation-Model Forecasting with Language-Model Context for Network Traffic under Network Intrusions**

Target venues: IEEE T-ITS, KDD, NeurIPS, Transportation Research Part C, IEEE S&P, ACM CCS

## 2. Structured Abstract Draft

- **Background.** Road-network forecasting models are evaluated on a handful of small benchmarks and break when sensors churn, the graph changes, or the model must transfer to a new city.
- **Gap.** Recent foundation model work is aimed at language and generic benchmarks, not at the sensor-level traffic state under attack. Today's crawl surfaced "GeoAI for Africa: A Systematic Survey of Data Gaps, Methods, and the Path Toward Inclusive Geospatial Intellig" (Microsoft Research), which shows the foundation model family moving fast. Of the 164 new papers we screened, none pairs foundation models with network traffic.
- **Method.** We propose ECOSCAN. It couples a pretrained time-series foundation model with lightweight adapters, which reuses a model pretrained on billions of time points and adapts it with a few thousand parameters, with an LLM-conditioned forecaster that conditions numeric forecasts on retrieved event descriptions. A residual-consistency head flags nodes whose readings stop agreeing with their graph neighbours, so the forecaster can down-weight them online. Training mixes clean data with intrusion and spoofing / sybil perturbations drawn from an explicit threat model.
- **Evaluation.** The protocol uses METR-LA / PEMS-BAY and LargeST, compares against Chronos, TimesFM and Moirai (uni2ts), and reports MAE / RMSE / MAPE at 15/30/60 min together with detection latency (ms).
- **Contribution.** If the hypothesis holds, operators get one model that forecasts and screens its own inputs. Short version: fewer silent failures. Code, attack scripts and splits will be public.

**Full paragraph:**

Road-network forecasting models are evaluated on a handful of small benchmarks and break when sensors churn, the graph changes, or the model must transfer to a new city. Recent foundation model work is aimed at language and generic benchmarks, not at the sensor-level traffic state under attack. Today's crawl surfaced "GeoAI for Africa: A Systematic Survey of Data Gaps, Methods, and the Path Toward Inclusive Geospatial Intellig" (Microsoft Research), which shows the foundation model family moving fast. Of the 164 new papers we screened, none pairs foundation models with network traffic. We propose ECOSCAN. It couples a pretrained time-series foundation model with lightweight adapters, which reuses a model pretrained on billions of time points and adapts it with a few thousand parameters, with an LLM-conditioned forecaster that conditions numeric forecasts on retrieved event descriptions. A residual-consistency head flags nodes whose readings stop agreeing with their graph neighbours, so the forecaster can down-weight them online. Training mixes clean data with intrusion and spoofing / sybil perturbations drawn from an explicit threat model. The protocol uses METR-LA / PEMS-BAY and LargeST, compares against Chronos, TimesFM and Moirai (uni2ts), and reports MAE / RMSE / MAPE at 15/30/60 min together with detection latency (ms). If the hypothesis holds, operators get one model that forecasts and screens its own inputs. Short version: fewer silent failures. Code, attack scripts and splits will be public.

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
6. Adversarial curriculum: inner maximisation over intrusion, spoofing / sybil with budget $\epsilon$ ramp.
7. Operator report: forecast, flagged nodes, and an attribution trace per alert.

```text
telemetry + G_t ──► temporal encoder ──► spatial mixer ──► trust head ──► gated quantile forecast
                          ▲                                   │
                          └──── adversarial curriculum ◄──────┘ (inner max over threat set Δ)
```

## 5. Novelty Differentiation Table

Reverse-literature check (live, query: `foundation model large language model network traffic intrusion robust forecasting anomaly detection`, 14 candidates). Minimum novelty distance: **0.942** → clear.

| # | Closest Prior Work | What It Does | Stated Gap | Our Proposed Method | Novelty Distance |
|---|---|---|---|---|---|
| 1 | [Time-Series Foundation Models for ISP Traffic Forecasting](https://doi.org/10.1109/noms69089.2026.11668147) (2026) | Accurate network-traffic forecasting enables proactive capacity planning and anomaly detection in Internet Service Provider (ISP) networks | No stated limitation; method uses foundation model | adds large language model, spoofing / sybil; targets Smart & sustainable transportation; joint TSFM+LLM forecasting with an online trust head trained against an explicit threat model | 0.942 |
| 2 | [A parallel algorithm for network traffic anomaly detection based on Isolation Forest](https://doi.org/10.1177/1550147718814471) (2018) | With the rapid development of large-scale complex networks and proliferation of various social network applications, the amount of network traffic data generated is increasing tremendously, and efficient anomaly detecti… | No stated limitation; method uses a conventional pipeline | adds foundation model, large language model, spoofing / sybil; targets Smart & sustainable transportation; joint TSFM+LLM forecasting with an online trust head trained against an explicit threat model | 0.957 |
| 3 | [Forecasting anomalies in network traffic](https://doi.org/10.15587/1729-4061.2025.326779) (2025) | The increasing volume of traffic, growing number of connections in telecommunication networks, and rising number of mobile devices place significant demands on network providers | No stated limitation; method uses a conventional pipeline | adds foundation model, large language model, spoofing / sybil; targets Smart & sustainable transportation; joint TSFM+LLM forecasting with an online trust head trained against an explicit threat model | 0.96 |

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
| 1 | Deep convolution-generative adversarial network for securing IoT healthcare network | Mehwash Weqar, Shabana Mehfuz, Dhawal Gupta et al. (Microsoft Research) | [doi:10.1016/j.eij.2026.101087](https://doi.org/10.1016/j.eij.2026.101087) | – | From microsoft research; touches v2x / cyber-physical security; threat model: intrusion (score 0.67). |
| 2 | Supply-side delivery risk changes the value of electric vehicle demand flexibility and vehicle-to-grid technology in Eur | Katherine Shaw, Andy Hackett, Ian Goddard et al. | [arXiv:2612.18443](https://arxiv.org/abs/2612.18443) | – | Touches ev charging-load forecasting & grid resilience (score 0.56). |
| 3 | Spatial Operators Converge, Temporal Operators Diverge: A Factorial Study of Representational Identity in Traffic Foreca | Soban Nasir Lone, Hamza Begic, Constantinos Antoniou | [arXiv:2612.18347](https://arxiv.org/abs/2612.18347) | – | Uses graph neural network, transformer; touches smart & sustainable transportation (score 0.54). |
| 4 | GeoAI for Africa: A Systematic Survey of Data Gaps, Methods, and the Path Toward Inclusive Geospatial Intelligence | Ian A. Ocholla, Aisha Alaagib, Gilles Hacheme et al. (Microsoft Research) | [doi:10.31223/x5r82r](https://doi.org/10.31223/x5r82r) | – | From microsoft research; uses foundation model (score 0.45). |
| 5 | A shallow hybrid quantum model retains wind-speed forecasting performance across trapped-ion and superconducting process | Jiying Chen, Jingfeng Zhou, Min Lin et al. (University of Cambridge) | [doi:10.1016/j.aei.2026.105507](https://doi.org/10.1016/j.aei.2026.105507) | – | From university of cambridge; touches ev charging-load forecasting & grid resilience (score 0.43). |
| 6 | GigaHeart: a cardiac-specific CT foundation model for heart sizing | Hanwen Xu, Addie Woicik, Sanaz Asadian et al. (University of Washington) | [doi:10.1038/s41467-026-79583-6](https://doi.org/10.1038/s41467-026-79583-6) | – | From university of washington; uses foundation model (score 0.41). |
| 7 | CrashDefNet: Autoregressive Crash Prediction on Finite Element Meshes with Contact and Material State in the Loop | Felix Stocker | [arXiv:2612.18233](https://arxiv.org/abs/2612.18233) | [GitHub](https://github.com/stofe94/crash-def-net) [HF](https://huggingface.co/datasets/stofe94/OpenRadioss-BumperBeam-DoE135) | Uses transformer; code released (score 0.41). |
| 8 | Clinical text anonymization with large language models: A multilingual benchmark in Spanish and Catalan using CARMINA | Santiago Andrés Frid, Petter Axcell Peñafiel Macías, Ramsés Marrero Garcia et al. (Microsoft Research, MIT) | [doi:10.1016/j.compbiomed.2026.112143](https://doi.org/10.1016/j.compbiomed.2026.112143) | – | From microsoft research, mit; uses large language model (score 0.41). |
| 9 | How Humans Could Tame AI Agents: Contract-Based, Ontology-Grounded and Verifiable Governance of LLM Agents | Yannis Tzitzikas, Grigorios Tsagkatakis | [arXiv:2612.18321](https://arxiv.org/abs/2612.18321) | [GitHub](https://github.com/YannisTzitzikas/tame-agents) | Uses large language model, llm agent; touches v2x / cyber-physical security; code released (score 0.41). |
| 10 | An integrated framework for forecasting-based optimization and multi-order interaction assessment of flexible energy res | Chengyu Zhang, Yuan Su, Nan Zhou et al. (UC Berkeley) | [doi:10.1016/j.apenergy.2026.129516](https://doi.org/10.1016/j.apenergy.2026.129516) | – | From uc berkeley; touches ev charging-load forecasting & grid resilience (score 0.40). |
| 11 | AI for the Energy System - Review of a joint Workshop by IEA Wind Tasks 51 and 63 | Giebel Gregor, Drax Caroline, M{ö}hrlen Corinna et al. (Risø DTU) | [arXiv:2612.18456](https://arxiv.org/abs/2612.18456) | – | Uses federated learning; touches ev charging-load forecasting & grid resilience (score 0.39). |
| 12 | Gate-and-Release: Constructing and Dismantling Clean Rule Interfaces in Small Mamba Models | Xuanyu Yang (University of Washington) | [doi:10.5281/zenodo.25138501](https://doi.org/10.5281/zenodo.25138501) | – | From university of washington; uses state space model, transformer (score 0.39). |

## 8. Trend Radar

- **Emerging keyphrases:** learning, language, data, training, agents, systems, accuracy, generation, reasoning, benchmark, optimization, evidence
- **Architectures today:** large language model (50), llm agent (17), multimodal transformer (12), reinforcement learning (11), transformer (9), foundation model (6), mixture of experts (5), graph neural network (3)
- **Threat models today:** intrusion (2), spoofing / sybil (1), prompt injection / jailbreak (1)
- **Datasets mentioned:** Beyond (1), Sign Language (1), SycoFarm (1), RadEval (1), FORCE 2020 (1)
- **Cluster** (162 papers): learning, language, data, training, agents, systems
- **Stated limitations / future-work hooks:**
  - *From Heuristics to Graph Neural Networks: A Systematic Experimental Benchmark of*: "Because each community mostly tests against methods from its own paradigm, key trade-offs in solution quality, ground-truth recovery, scalability, and parameter sensitivity remain unclear."
  - *From Heuristics to Graph Neural Networks: A Systematic Experimental Benchmark of*: "Across three protocols covering default parameters, hardware acceleration, and hyperparameter tuning, we find that classical heuristics (VieClus and Leiden) lead in pure modularity and scalability without tuning."
  - *Transforming Commodity IP Cameras into Smart Biometric Vision Nodes: A Productio*: "Millions of commodity closed-circuit television (CCTV) and Internet Protocol (IP) cameras deployed across schools, enterprises, hospitals, industrial sites, retail stores, and residential campuses remain passive forensic"
  - *SurvGL: Dynamic Distributional Forecasting of Remaining Generation Length in Lar*: "Prompt-based length estimates fail to account for information revealed during generation, while point estimates cannot quantify the uncertainty associated with response length, particularly the risk of substantially long"
- **Ranked cross-domain gaps:**
  - foundation model × Smart & sustainable transportation: score 5.808 (6 arch papers, 19 domain papers, 0 at the intersection)
  - foundation model × EV charging-load forecasting & grid resilience: score 5.582 (6 arch papers, 13 domain papers, 0 at the intersection)
  - foundation model × V2X / cyber-physical security: score 5.294 (6 arch papers, 7 domain papers, 0 at the intersection)
  - multimodal transformer × V2X / cyber-physical security: score 5.294 (12 arch papers, 7 domain papers, 0 at the intersection)
  - foundation model × Predictive energy & emissions modeling: score 5.171 (6 arch papers, 5 domain papers, 0 at the intersection)

## 9. Copy-Paste LaTeX Publication Outline

```latex
\documentclass[journal]{IEEEtran}
\usepackage{amsmath,amssymb,booktabs,graphicx,algorithm,algpseudocode,hyperref}
\title{ECOSCAN: Attack-Aware Foundation-Model Forecasting with Language-Model Context for Network Traffic under Network Intrusions}
\author{Author Names\thanks{Affiliations.}}
\begin{document}
\maketitle
\begin{abstract}
Road-network forecasting models are evaluated on a handful of small benchmarks and break when sensors churn, the graph changes, or the model must transfer to a new city. Recent foundation model work is aimed at language and generic benchmarks, not at the sensor-level traffic state under attack. Today's crawl surfaced "GeoAI for Africa: A Systematic Survey of Data Gaps, Methods, and the Path Toward Inclusive Geospatial Intellig" (Microsoft Research), which shows the foundation model family moving fast. Of the 164 new papers we screened, none pairs foundation models with network traffic. We propose ECOSCAN. It couples a pretrained time-series foundation model with lightweight adapters, which reuses a model pretrained on billions of time points and adapts it with a few thousand parameters, with an LLM-conditioned forecaster that conditions numeric forecasts on retrieved event descriptions. A residual-consistency head flags nodes whose readings stop agreeing with their graph neighbours, so the forecaster can down-weight them online. Training mixes clean data with intrusion and spoofing / sybil perturbations drawn from an explicit threat model. The protocol uses METR-LA / PEMS-BAY and LargeST, compares against Chronos, TimesFM and Moirai (uni2ts), and reports MAE / RMSE / MAPE at 15/30/60 min together with detection latency (ms). If the hypothesis holds, operators get one model that forecasts and screens its own inputs. Short version: fewer silent failures. Code, attack scripts and splits will be public.
\end{abstract}
\begin{IEEEkeywords}
foundation model, large language model, network traffic, intrusion, robust forecasting, anomaly detection
\end{IEEEkeywords}

\section{Introduction}
% Motivation: Smart \& sustainable transportation; gap: foundation model x Smart \& sustainable transportation under attack.
% Contributions (3 bullets): model, trust head + threat model, open benchmark protocol.
Recent work \cite{weqar2026deep,shaw2026supply,lone2026spatial,ocholla2026geoai,chen2026shallow} ...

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
  \State Adversarial curriculum: inner maximisation over intrusion, spoofing / sybil with budget \epsilon ramp.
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
    Time-Series Foundation Models for ISP Traffic Forecasting (2026) & Accurate network-traffic forecasting enables proactive capacity planning and anomaly detec & adds large language model, spoofing / sybil; targets Smart \& sustainable transportation; j \\
    A parallel algorithm for network traffic anomaly detection b (2018) & With the rapid development of large-scale complex networks and proliferation of various so & adds foundation model, large language model, spoofing / sybil; targets Smart \& sustainable \\
    Forecasting anomalies in network traffic (2025) & The increasing volume of traffic, growing number of connections in telecommunication netwo & adds foundation model, large language model, spoofing / sybil; targets Smart \& sustainable \\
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
@article{weqar2026deep,
  title = {{Deep convolution-generative adversarial network for securing IoT healthcare network}},
  author = {Mehwash Weqar and Shabana Mehfuz and Dhawal Gupta and Shabana Urooj},
  year = {2026},
  journal = {Egyptian Informatics Journal},
  doi = {10.1016/j.eij.2026.101087},
  url = {https://doi.org/10.1016/j.eij.2026.101087}
}

@misc{shaw2026supply,
  title = {{Supply-side delivery risk changes the value of electric vehicle demand flexibility and vehicle-to-grid technology in Europe}},
  author = {Katherine Shaw and Andy Hackett and Ian Goddard and Amber Woodward and Gus Chadney},
  year = {2026},
  eprint = {2612.18443},
  archivePrefix = {arXiv},
  howpublished = {arXiv econ.GN},
  url = {https://arxiv.org/abs/2612.18443}
}

@misc{lone2026spatial,
  title = {{Spatial Operators Converge, Temporal Operators Diverge: A Factorial Study of Representational Identity in Traffic Forecasting}},
  author = {Soban Nasir Lone and Hamza Begic and Constantinos Antoniou},
  year = {2026},
  eprint = {2612.18347},
  archivePrefix = {arXiv},
  howpublished = {arXiv cs.LG},
  url = {https://arxiv.org/abs/2612.18347}
}

@article{ocholla2026geoai,
  title = {{GeoAI for Africa: A Systematic Survey of Data Gaps, Methods, and the Path Toward Inclusive Geospatial Intelligence}},
  author = {Ian A. Ocholla and Aisha Alaagib and Gilles Hacheme and Yawogan Gbodjo and Girmaw Tadesse and Jonathan Shock},
  year = {2026},
  journal = {EarthArXiv (California Digital Library)},
  doi = {10.31223/x5r82r},
  url = {https://doi.org/10.31223/x5r82r}
}

@article{chen2026shallow,
  title = {{A shallow hybrid quantum model retains wind-speed forecasting performance across trapped-ion and superconducting processors}},
  author = {Jiying Chen and Jingfeng Zhou and Min Lin and Jiaming Guan and Chuixiong Wu},
  year = {2026},
  journal = {Advanced Engineering Informatics},
  doi = {10.1016/j.aei.2026.105507},
  url = {https://doi.org/10.1016/j.aei.2026.105507}
}

@article{xu2026gigaheart,
  title = {{GigaHeart: a cardiac-specific CT foundation model for heart sizing}},
  author = {Hanwen Xu and Addie Woicik and Sanaz Asadian and Junbo Shen and Zhengyan Zhang and Ali Nabipoor and J. Peter Musi and Jeffrey E. Keenan and Maziar Khorsandi and Bassel Suffian Al-Alao and Ioannis Dimarakis and Hamid Chalian and others},
  year = {2026},
  journal = {Nature Communications},
  doi = {10.1038/s41467-026-79583-6},
  url = {https://doi.org/10.1038/s41467-026-79583-6}
}

@misc{stocker2026crashdefnet,
  title = {{CrashDefNet: Autoregressive Crash Prediction on Finite Element Meshes with Contact and Material State in the Loop}},
  author = {Felix Stocker},
  year = {2026},
  eprint = {2612.18233},
  archivePrefix = {arXiv},
  howpublished = {arXiv cs.LG},
  url = {https://arxiv.org/abs/2612.18233}
}

@article{frid2026clinical,
  title = {{Clinical text anonymization with large language models: A multilingual benchmark in Spanish and Catalan using CARMINA}},
  author = {Santiago Andrés Frid and Petter Axcell Peñafiel Macías and Ramsés Marrero Garcia and Laia Colomé Xicoy and Alberto Morales-Galán and Changho Han and Hyung‐Chul Lee and Alistair E. W. Johnson and Gemma Sanjuan Gomez and X. Borrat},
  year = {2026},
  journal = {Computers in Biology and Medicine},
  doi = {10.1016/j.compbiomed.2026.112143},
  url = {https://doi.org/10.1016/j.compbiomed.2026.112143}
}

@misc{tzitzikas2026humans,
  title = {{How Humans Could Tame AI Agents: Contract-Based, Ontology-Grounded and Verifiable Governance of LLM Agents}},
  author = {Yannis Tzitzikas and Grigorios Tsagkatakis},
  year = {2026},
  eprint = {2612.18321},
  archivePrefix = {arXiv},
  howpublished = {arXiv cs.AI},
  url = {https://arxiv.org/abs/2612.18321}
}

@article{zhang2026integrated,
  title = {{An integrated framework for forecasting-based optimization and multi-order interaction assessment of flexible energy resources in resilient microgrids: A multi-scenario case study}},
  author = {Chengyu Zhang and Yuan Su and Nan Zhou and Yifan Wu and Junshan Li and Yacine Rezgui and Zhiwen Luo and Ben Jiang and Yiting Wang and Tianyi Zhao},
  year = {2026},
  journal = {Applied Energy},
  doi = {10.1016/j.apenergy.2026.129516},
  url = {https://doi.org/10.1016/j.apenergy.2026.129516}
}

@misc{gregor2026energy,
  title = {{AI for the Energy System - Review of a joint Workshop by IEA Wind Tasks 51 and 63}},
  author = {Giebel Gregor and Drax Caroline and Möhrlen Corinna and Frank Helmut and Georges Kariniotakis and Browell Jethro and Bessa Ricardo Jorge and Lenaghan David and Yan Jie and Schicker Irene and Helistö Niina and Holttinen Hannele},
  year = {2026},
  eprint = {2612.18456},
  archivePrefix = {arXiv},
  howpublished = {arXiv cs.AI},
  url = {https://arxiv.org/abs/2612.18456}
}

@article{yang2026gate,
  title = {{Gate-and-Release: Constructing and Dismantling Clean Rule Interfaces in Small Mamba Models}},
  author = {Xuanyu Yang},
  year = {2026},
  journal = {Zenodo (CERN European Organization for Nuclear Research)},
  doi = {10.5281/zenodo.25138501},
  url = {https://doi.org/10.5281/zenodo.25138501}
}

@article{liu2026time,
  title = {{Time-Series Foundation Models for ISP Traffic Forecasting}},
  author = {Fan Liu and Behrooz Farkiani and Patrick Crowley},
  year = {2026},
  journal = {IEEE/IFIP Network Operations and Management Symposium (NOMS)},
  doi = {10.1109/noms69089.2026.11668147},
  url = {https://doi.org/10.1109/noms69089.2026.11668147}
}

@article{tao2018parallel,
  title = {{A parallel algorithm for network traffic anomaly detection based on Isolation Forest}},
  author = {Xiaoling Tao and Yang Peng and Feng Zhao and Peichao Zhao and Yong Wang},
  year = {2018},
  journal = {International Journal of Distributed Sensor Networks},
  doi = {10.1177/1550147718814471},
  url = {https://doi.org/10.1177/1550147718814471}
}

@article{zhumay2025forecasting,
  title = {{Forecasting anomalies in network traffic}},
  author = {Inkar Zhumay and Kymyssay Tumanbayeva and Katipa Chezhimbayeva and Kuat Kalibek},
  year = {2025},
  journal = {Eastern-European Journal of Enterprise Technologies},
  doi = {10.15587/1729-4061.2025.326779},
  url = {https://doi.org/10.15587/1729-4061.2025.326779}
}
```

---
Machine-readable handoff: [`state/latest_plan.json`](https://raw.githubusercontent.com/faysalchowdhoury/scholar-radar/main/state/latest_plan.json). Figures/tables → `scholar-viz`; prose refinement → `scholar-humanize`.
