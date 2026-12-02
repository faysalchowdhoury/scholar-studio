# Scholar Radar Daily Brief: 2026-12-02

> 36 new works screened (openalex: 39, arxiv: 0 (failed), semantic_scholar: 100, crossref: 50, rss: 13). Profile: *ML for Smart & Sustainable Transportation and Grid-Interactive Cyber-Physical Systems*. Gap selected: **temporal graph network × V2X / cyber-physical security** (gap score 4.083).

## 1. Working Title & Target Venues

**TRUSTLANE: Attack-Aware Temporal-Graph Forecasting with Agentic Triage for V2X Safety Messages under Network Intrusions**

Target venues: IEEE S&P, ACM CCS, NDSS, IEEE T-ITS, IEEE Transactions on Smart Grid

## 2. Structured Abstract Draft

- **Background.** Cooperative driving depends on beacons that any compromised on-board unit can falsify. Detectors trained on fixed attack catalogues miss coordinated or slowly drifting attacks, and they rarely run within the latency budget of a safety application.
- **Gap.** Recent temporal graph network work is aimed at language and generic benchmarks, not at the basic safety message stream under attack. Today's crawl surfaced "A dynamic mesh temporal graph network for blast load prediction on dynamic unstructured meshes", which shows the temporal graph network family moving fast. Of the 36 new papers we screened, none pairs temporal graph networks with V2X security.
- **Method.** We propose TRUSTLANE. It couples a temporal graph network with event memory, which keeps a per-node memory updated by timestamped interaction events, with a tool-using LLM agent for operator triage that calls forecasting and detection tools, then explains its decision trace to an operator. A residual-consistency head flags nodes whose readings stop agreeing with their graph neighbours, so the forecaster can down-weight them online. Training mixes clean data with intrusion and spoofing / sybil perturbations drawn from an explicit threat model.
- **Evaluation.** The protocol uses VeReMi / VeReMi Extension and Car-Hacking Dataset (HCRL), compares against TGN, Graph WaveNet and DCRNN, and reports F1 / AUROC per attack class together with CRPS for probabilistic forecasts.
- **Contribution.** If the hypothesis holds, operators get one model that forecasts and screens its own inputs. Short version: fewer silent failures. Code, attack scripts and splits will be public.

**Full paragraph:**

Cooperative driving depends on beacons that any compromised on-board unit can falsify. Detectors trained on fixed attack catalogues miss coordinated or slowly drifting attacks, and they rarely run within the latency budget of a safety application. Recent temporal graph network work is aimed at language and generic benchmarks, not at the basic safety message stream under attack. Today's crawl surfaced "A dynamic mesh temporal graph network for blast load prediction on dynamic unstructured meshes", which shows the temporal graph network family moving fast. Of the 36 new papers we screened, none pairs temporal graph networks with V2X security. We propose TRUSTLANE. It couples a temporal graph network with event memory, which keeps a per-node memory updated by timestamped interaction events, with a tool-using LLM agent for operator triage that calls forecasting and detection tools, then explains its decision trace to an operator. A residual-consistency head flags nodes whose readings stop agreeing with their graph neighbours, so the forecaster can down-weight them online. Training mixes clean data with intrusion and spoofing / sybil perturbations drawn from an explicit threat model. The protocol uses VeReMi / VeReMi Extension and Car-Hacking Dataset (HCRL), compares against TGN, Graph WaveNet and DCRNN, and reports F1 / AUROC per attack class together with CRPS for probabilistic forecasts. If the hypothesis holds, operators get one model that forecasts and screens its own inputs. Short version: fewer silent failures. Code, attack scripts and splits will be public.

*Keywords:* temporal graph network, llm agent, V2X security, intrusion, robust forecasting, anomaly detection

## 3. Problem Statement & Notation

Given a dynamic graph $G_t$ and a possibly manipulated history $\tilde{X}$, learn $f_\theta$ that forecasts basic safety message stream over horizon $H$ while producing per-node trust scores $s_\omega$, such that worst-case error under the threat set $\Delta$ stays within a factor $(1+\kappa)$ of clean error and detection latency stays below a safety budget $\tau$.

```latex
G_t = (\mathcal{V}, \mathcal{E}_t, \mathbf{A}_t)\ \text{dynamic graph of } N=|\mathcal{V}| \text{ nodes (stations / vehicles / sensors)}
\mathbf{X}_{t-L+1:t} \in \mathbb{R}^{N \times L \times F}\ \text{observed history},\ \mathbf{Y}_{t+1:t+H} \in \mathbb{R}^{N \times H}\ \text{targets}
\tilde{\mathbf{X}} = \mathbf{X} + \boldsymbol{\delta},\ \|\boldsymbol{\delta}\|_{p} \le \epsilon,\ \boldsymbol{\delta} \in \Delta_{\text{threat}}\ \text{(adversarial manipulation)}
f_\theta = h_\phi \circ g_\psi\ \text{with temporal encoder } g_\psi \text{ and graph mixer } h_\phi;\ s_\omega(\tilde{\mathbf{X}}) \in [0,1]^N\ \text{trust scores}
\min_\theta \ \mathbb{E}_{(\mathbf{X},\mathbf{Y})}\Big[\max_{\boldsymbol{\delta}\in\Delta}\ \ell\big(f_\theta(\tilde{\mathbf{X}} \odot s_\omega),\mathbf{Y}\big)\Big] + \lambda\, \mathcal{L}_{\text{detect}}(s_\omega)
```

## 4. Proposed System Architecture / Algorithm Pipeline

1. Ingest: windowed telemetry (basic safety message stream) + road/feeder graph snapshot $G_t$.
2. Temporal encoder: temporal graph network with event memory per node (keeps a per-node memory updated by timestamped interaction events).
3. Spatial mixer: tool-using LLM agent for operator triage (calls forecasting and detection tools, then explains its decision trace to an operator).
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

Reverse-literature check (live, query: `temporal graph network llm agent V2X security intrusion robust forecasting anomaly detection`, 15 candidates). Minimum novelty distance: **0.967** → clear.

| # | Closest Prior Work | What It Does | Stated Gap | Our Proposed Method | Novelty Distance |
|---|---|---|---|---|---|
| 1 | [EFFICIENT ALGORITHM DESIGN FOR NETWORK ATTACK IDENTIFICATION TO ENHANCE V2X COMMUNICATION ](https://doi.org/10.70917/ijcisim-2026-1985) (2026) | The fast growth of Internet of Vehicles (IoV) and Vehicle-to-Everything (V2X) communication offers safer and more efficient transportation systems by letting vehicles, infrastructure, and cloud systems share important d… | No stated limitation; method uses a conventional pipeline | adds llm agent, temporal graph network; joint TGN+Agent forecasting with an online trust head trained against an explicit threat model | 0.967 |
| 2 | [AI-Driven Anomaly Detection and Risk Early-Warning Across Domains: A Systematic Review of ](https://gereview.com/index.php/jger/article/view/43) (2026) | Anomaly detection and risk early-warning have become a unifying computational problem that recurs, with remarkably similar structure, across finance, cybersecurity, healthcare, regulatory compliance, recommendation, com… | No stated limitation; method uses foundation model, graph neural network, llm agent | adds temporal graph network, spoofing / sybil; targets V2X / cyber-physical security; joint TGN+Agent forecasting with an online trust head trained against an explicit threat model | 0.971 |
| 3 | [A Review of Machine Learning and Transfer Learning Strategies for Intrusion Detection Syst](https://doi.org/10.3390/math13071088) (2025) | This review systematically explores the application of machine learning (ML) models in the context of Intrusion Detection Systems (IDSs) for modern network security, particularly within 5G environments | No stated limitation; method uses a conventional pipeline | adds llm agent, temporal graph network, spoofing / sybil; targets V2X / cyber-physical security; joint TGN+Agent forecasting with an online trust head trained against an explicit threat model | 0.974 |

## 6. Datasets, Baselines, Metrics & Ablation Matrix

**Open datasets / simulators**

- [VeReMi / VeReMi Extension](https://veremi-dataset.github.io/): V2X misbehavior (position/speed falsification, Sybil, DoS)
- [Car-Hacking Dataset (HCRL)](https://ocslab.hksecurity.net/Datasets/car-hacking-dataset): in-vehicle CAN intrusion
- [F2MD framework](https://github.com/josephkamel/F2MD): misbehavior-detection simulation on Veins/SUMO
- [Eclipse SUMO](https://github.com/eclipse-sumo/sumo): traffic generation for new attack scenarios
- [ACN-Data (Caltech Adaptive Charging Network)](https://ev.caltech.edu/dataset): session-level charging records

**Open-source baselines**

- [TGN](https://github.com/twitter-research/tgn)
- [Graph WaveNet](https://github.com/nnzhan/Graph-WaveNet)
- [DCRNN](https://github.com/liyaguang/DCRNN)
- [STAEformer](https://github.com/XDZhelheim/STAEformer)
- [Time-Series-Library](https://github.com/thuml/Time-Series-Library)
- [ART](https://github.com/Trusted-AI/adversarial-robustness-toolbox)

**Metrics:** F1 / AUROC per attack class; detection latency (ms); false-alarm rate per 1k messages; robust accuracy under adaptive attacker; CRPS for probabilistic forecasts

| Variant | Temporal encoder | Spatial mixer | Trust head | Adversarial curriculum |
|---|---|---|---|---|
| Full model | ✓ | ✓ | ✓ | ✓ |
| - trust head | ✓ | ✓ | ✗ | ✓ |
| - adversarial curriculum | ✓ | ✓ | ✓ | ✗ |
| - Agent spatial mixer | ✓ | ✗ | ✓ | ✓ |
| TGN → Transformer encoder | ✗ | ✓ | ✓ | ✓ |

## 7. Today's Top Crawled Papers & Lab Releases

| # | Title | Authors & Lab/University | DOI / arXiv / Blog URL | Code | Why It Matters |
|---|---|---|---|---|---|
| 1 | A dual output deep learning framework for enhanced electricity demand and emissions forecasting for renewable integratio | Ann Mary Thomas, Maitreyee Dey, Soumya Prakash Rana et al. (University of Cambridge) | [doi:10.1371/journal.pone.0363536](https://doi.org/10.1371/journal.pone.0363536) | – | From university of cambridge; touches predictive energy & emissions modeling (score 0.62). |
| 2 | Never give your agent your key: delegation and revocation for AI agents in post-quantum decentralised identity | Petar Radanliev (University of Oxford) | [doi:10.3389/fbloc.2026.1905568](https://doi.org/10.3389/fbloc.2026.1905568) | – | From university of oxford; uses llm agent; touches v2x / cyber-physical security; threat model: spoofing / sybil (score 0.53). |
| 3 | A dynamic mesh temporal graph network for blast load prediction on dynamic unstructured meshes | Ban-Ruo Li, Pu Huo, Jun Yu | [doi:10.1016/j.aei.2026.105478](https://www.semanticscholar.org/paper/dbb34ef1b0ca22f077c5f771b087cb0bc1e5e440) | – | Uses temporal graph network (score 0.50). |
| 4 | RSI-Harness: Optimizing the Harness Optimizer via Recursive Self-Improvement | Shuo Yang, Fan Jiang, Jun Wang et al. (Amazon Science, Carnegie Mellon University) | [doi:10.5281/zenodo.24686628](https://doi.org/10.5281/zenodo.24686628) | – | From amazon science, carnegie mellon university; uses large language model, llm agent; touches smart & sustainable transportation (score 0.49). |
| 5 | Semantic Dynamics in AI Evidence, Prediction, and Uncertainty | Edward Y. Chang (Stanford University) | [doi:10.5281/zenodo.24680154](https://doi.org/10.5281/zenodo.24680154) | – | From stanford university; uses llm agent; touches smart & sustainable transportation (score 0.49). |
| 6 | When is a behavioural baseline ready? Maturity, cold start, sparsity and recovery in per-identity API anomaly detection | Collin Kabwama, Pius Businge, Habineza Ngabo Yves Damas et al. (Carnegie Mellon University) | [doi:10.21203/rs.3.rs-11505284/v1](https://doi.org/10.21203/rs.3.rs-11505284/v1) | – | From carnegie mellon university; touches v2x / cyber-physical security; threat model: intrusion (score 0.48). |
| 7 | Reduce Decision-Model Latency for Agent Security with NVIDIA Groq 3 LPX | Seth Weidman (NVIDIA) | [blog](https://developer.nvidia.com/blog/reduce-decision-model-latency-for-agent-security-with-nvidia-groq-3-lpx/) | – | From nvidia; uses llm agent; same-day lab release (score 0.48). |
| 8 | Time to accelerate or slow down: how the German automotive industry copes with the entry of Chinese electric vehicles in | Qi Song, Karoline S. Rogge, Adrian Ely (University of Cambridge) | [doi:10.1093/icc/dtag060](https://doi.org/10.1093/icc/dtag060) | – | From university of cambridge; touches smart & sustainable transportation (score 0.48). |
| 9 | Patchwork AGI: a safety framework | Nenad Tomašev, Matija Franklin, Julian Jacobs et al. (Google DeepMind) | [doi:10.1038/s41467-026-79141-0](https://doi.org/10.1038/s41467-026-79141-0) | – | From google deepmind; uses llm agent (score 0.46). |
| 10 | Scaling Data Processing for Agentic Workloads with NVIDIA Reference Architecture | Hiral Jasani (NVIDIA) | [blog](https://developer.nvidia.com/blog/scaling-data-processing-for-agentic-workloads-with-nvidia-reference-architecture/) | – | From nvidia; uses llm agent; same-day lab release (score 0.45). |
| 11 | AI-enabled coordination of EV charging and DSM for network-hosting capacity enhancement in distribution grids | Sourav Chakraborty, Subhransu Ranjan Samantaray | [doi:10.1016/j.epsr.2026.114556](https://doi.org/10.1016/j.epsr.2026.114556) | – | Touches ev charging-load forecasting & grid resilience (score 0.45). |
| 12 | Exact finite-time stabilisation for time-varying traffic flow systems | Xiushan Cai, Yuhang Lin, Yue Li et al. (Meta FAIR) | [doi:10.1080/00207179.2026.2769048](https://doi.org/10.1080/00207179.2026.2769048) | – | From meta fair; touches smart & sustainable transportation (score 0.42). |

## 8. Trend Radar

- **Emerging keyphrases:** batteries, nvidia, agents, intrusion detection, data, research, cell, dynamic, learning, help, energy, generative
- **Architectures today:** llm agent (7), large language model (3), temporal graph network (2), federated learning (1), state space model (1)
- **Threat models today:** intrusion (3), spoofing / sybil (1)
- **Datasets mentioned:** –
- **Cluster** (32 papers): batteries, nvidia, agents, data, research, cell
- **Stated limitations / future-work hooks:**
  - *A dual output deep learning framework for enhanced electricity demand and emissi*: "Together, these elements provide an interpretable, rigorously validated framework for data-driven decarbonization planning, while also identifying a specific limitation in emissions forecasting under low-demand condition"
  - *RSI-Harness: Optimizing the Harness Optimizer via Recursive Self-Improvement*: "Self-referential systems relax this restriction by letting the improver update itself, but it remains unclear whether they learn a better improver or merely find a better task harness along one search trajectory."
  - *Patchwork AGI: a safety framework*: "We argue this patchwork AGI hypothesis is plausible, underexplored, and urgent given the rapid deployment of advanced AI agents capable of tool use, communication, and collaboration."
  - *Boundary Interphases in Solid‐State Batteries: From Structural Defects to Design*: "By viewing BIs as dynamic interphases rather than passive structural features, this review provides a perspective for understanding and regulating localized processes that govern battery performance, reliability, and sca"
- **Ranked cross-domain gaps:**
  - temporal graph network × V2X / cyber-physical security: score 4.083 (2 arch papers, 4 domain papers, 0 at the intersection)
  - temporal graph network × EV charging-load forecasting & grid resilience: score 4.003 (2 arch papers, 3 domain papers, 0 at the intersection)
  - temporal graph network × Predictive energy & emissions modeling: score 4.003 (2 arch papers, 3 domain papers, 0 at the intersection)
  - large language model × V2X / cyber-physical security: score 3.9 (3 arch papers, 4 domain papers, 0 at the intersection)
  - llm agent × EV charging-load forecasting & grid resilience: score 3.82 (7 arch papers, 3 domain papers, 0 at the intersection)

## 9. Copy-Paste LaTeX Publication Outline

```latex
\documentclass[journal]{IEEEtran}
\usepackage{amsmath,amssymb,booktabs,graphicx,algorithm,algpseudocode,hyperref}
\title{TRUSTLANE: Attack-Aware Temporal-Graph Forecasting with Agentic Triage for V2X Safety Messages under Network Intrusions}
\author{Author Names\thanks{Affiliations.}}
\begin{document}
\maketitle
\begin{abstract}
Cooperative driving depends on beacons that any compromised on-board unit can falsify. Detectors trained on fixed attack catalogues miss coordinated or slowly drifting attacks, and they rarely run within the latency budget of a safety application. Recent temporal graph network work is aimed at language and generic benchmarks, not at the basic safety message stream under attack. Today's crawl surfaced "A dynamic mesh temporal graph network for blast load prediction on dynamic unstructured meshes", which shows the temporal graph network family moving fast. Of the 36 new papers we screened, none pairs temporal graph networks with V2X security. We propose TRUSTLANE. It couples a temporal graph network with event memory, which keeps a per-node memory updated by timestamped interaction events, with a tool-using LLM agent for operator triage that calls forecasting and detection tools, then explains its decision trace to an operator. A residual-consistency head flags nodes whose readings stop agreeing with their graph neighbours, so the forecaster can down-weight them online. Training mixes clean data with intrusion and spoofing / sybil perturbations drawn from an explicit threat model. The protocol uses VeReMi / VeReMi Extension and Car-Hacking Dataset (HCRL), compares against TGN, Graph WaveNet and DCRNN, and reports F1 / AUROC per attack class together with CRPS for probabilistic forecasts. If the hypothesis holds, operators get one model that forecasts and screens its own inputs. Short version: fewer silent failures. Code, attack scripts and splits will be public.
\end{abstract}
\begin{IEEEkeywords}
temporal graph network, llm agent, V2X security, intrusion, robust forecasting, anomaly detection
\end{IEEEkeywords}

\section{Introduction}
% Motivation: V2X / cyber-physical security; gap: temporal graph network x V2X / cyber-physical security under attack.
% Contributions (3 bullets): model, trust head + threat model, open benchmark protocol.
Recent work \cite{thomas2026dual,radanliev2026never,li2027dynamic,yang2026harness,chang2026semantic} ...

\section{Related Work}
\subsection{Temporal Graph Network for Forecasting}
\subsection{Attacks and Defenses in EV charging-load forecasting \& grid resilience}

\section{Problem Formulation}
\begin{align}
  G_t = (\mathcal{V}, \mathcal{E}_t, \mathbf{A}_t)\ \text{dynamic graph of } N=|\mathcal{V}| \text{ nodes (stations / vehicles / sensors)} \\
  \mathbf{X}_{t-L+1:t} \in \mathbb{R}^{N \times L \times F}\ \text{observed history},\ \mathbf{Y}_{t+1:t+H} \in \mathbb{R}^{N \times H}\ \text{targets} \\
  \tilde{\mathbf{X}} = \mathbf{X} + \boldsymbol{\delta},\ \|\boldsymbol{\delta}\|_{p} \le \epsilon,\ \boldsymbol{\delta} \in \Delta_{\text{threat}}\ \text{(adversarial manipulation)} \\
  f_\theta = h_\phi \circ g_\psi\ \text{with temporal encoder } g_\psi \text{ and graph mixer } h_\phi;\ s_\omega(\tilde{\mathbf{X}}) \in [0,1]^N\ \text{trust scores} \\
  \min_\theta \ \mathbb{E}_{(\mathbf{X},\mathbf{Y})}\Big[\max_{\boldsymbol{\delta}\in\Delta}\ \ell\big(f_\theta(\tilde{\mathbf{X}} \odot s_\omega),\mathbf{Y}\big)\Big] + \lambda\, \mathcal{L}_{\text{detect}}(s_\omega) \\
\end{align}

\section{Method: TRUSTLANE}
\begin{algorithm}[t]
\caption{TRUSTLANE training loop}
\begin{algorithmic}[1]
  \State Ingest: windowed telemetry (basic safety message stream) + road/feeder graph snapshot G\_t.
  \State Temporal encoder: temporal graph network with event memory per node (keeps a per-node memory updated by timestamped interaction events).
  \State Spatial mixer: tool-using LLM agent for operator triage (calls forecasting and detection tools, then explains its decision trace to an operator).
  \State Trust head: residual-consistency scorer s\_\omega comparing each node with its graph neighbours and its own forecast residual.
  \State Gated forecast: down-weight low-trust inputs; output multi-horizon quantiles.
  \State Adversarial curriculum: inner maximisation over intrusion, spoofing / sybil with budget \epsilon ramp.
  \State Operator report: forecast, flagged nodes, and an attribution trace per alert.
\end{algorithmic}
\end{algorithm}

\section{Experimental Setup}
% Datasets: VeReMi / VeReMi Extension; Car-Hacking Dataset (HCRL); F2MD framework; Eclipse SUMO; ACN-Data (Caltech Adaptive Charging Network)
% Baselines: TGN; Graph WaveNet; DCRNN; STAEformer; Time-Series-Library; ART
% Metrics: F1 / AUROC per attack class; detection latency (ms); false-alarm rate per 1k messages; robust accuracy under adaptive attacker; CRPS for probabilistic forecasts

\begin{table}[t]
\centering
\caption{Closest prior work vs.\ TRUSTLANE}
\begin{tabular}{p{2.6cm}p{2.6cm}p{2.6cm}}
\toprule
Prior work & What it does & Our difference \\
\midrule
    EFFICIENT ALGORITHM DESIGN FOR NETWORK ATTACK IDENTIFICATION (2026) & The fast growth of Internet of Vehicles (IoV) and Vehicle-to-Everything (V2X) communicatio & adds llm agent, temporal graph network; joint TGN+Agent forecasting with an online trust h \\
    AI-Driven Anomaly Detection and Risk Early-Warning Across Do (2026) & Anomaly detection and risk early-warning have become a unifying computational problem that & adds temporal graph network, spoofing / sybil; targets V2X / cyber-physical security; join \\
    A Review of Machine Learning and Transfer Learning Strategie (2025) & This review systematically explores the application of machine learning (ML) models in the & adds llm agent, temporal graph network, spoofing / sybil; targets V2X / cyber-physical sec \\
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
@article{thomas2026dual,
  title = {{A dual output deep learning framework for enhanced electricity demand and emissions forecasting for renewable integration}},
  author = {Ann Mary Thomas and Maitreyee Dey and Soumya Prakash Rana and Ramit Debnath},
  year = {2026},
  journal = {PLoS ONE},
  doi = {10.1371/journal.pone.0363536},
  url = {https://doi.org/10.1371/journal.pone.0363536}
}

@article{radanliev2026never,
  title = {{Never give your agent your key: delegation and revocation for AI agents in post-quantum decentralised identity}},
  author = {Petar Radanliev},
  year = {2026},
  journal = {Frontiers in Blockchain},
  doi = {10.3389/fbloc.2026.1905568},
  url = {https://doi.org/10.3389/fbloc.2026.1905568}
}

@article{li2027dynamic,
  title = {{A dynamic mesh temporal graph network for blast load prediction on dynamic unstructured meshes}},
  author = {Ban-Ruo Li and Pu Huo and Jun Yu},
  year = {2027},
  journal = {Advanced Engineering Informatics},
  doi = {10.1016/j.aei.2026.105478},
  url = {https://www.semanticscholar.org/paper/dbb34ef1b0ca22f077c5f771b087cb0bc1e5e440}
}

@article{yang2026harness,
  title = {{RSI-Harness: Optimizing the Harness Optimizer via Recursive Self-Improvement}},
  author = {Shuo Yang and Fan Jiang and Jun Wang and Paul Albert and Caren Han and Eduard H. Hovy and Julien Monteil},
  year = {2026},
  journal = {Zenodo (CERN European Organization for Nuclear Research)},
  doi = {10.5281/zenodo.24686628},
  url = {https://doi.org/10.5281/zenodo.24686628}
}

@article{chang2026semantic,
  title = {{Semantic Dynamics in AI Evidence, Prediction, and Uncertainty}},
  author = {Edward Y. Chang},
  year = {2026},
  journal = {Zenodo (CERN European Organization for Nuclear Research)},
  doi = {10.5281/zenodo.24680154},
  url = {https://doi.org/10.5281/zenodo.24680154}
}

@article{kabwama2026when,
  title = {{When is a behavioural baseline ready? Maturity, cold start, sparsity and recovery in per-identity API anomaly detection}},
  author = {Collin Kabwama and Pius Businge and Habineza Ngabo Yves Damas and Samuel Dushimimana Shyaka},
  year = {2026},
  journal = {Research Square},
  doi = {10.21203/rs.3.rs-11505284/v1},
  url = {https://doi.org/10.21203/rs.3.rs-11505284/v1}
}

@misc{weidman2026reduce,
  title = {{Reduce Decision-Model Latency for Agent Security with NVIDIA Groq 3 LPX}},
  author = {Seth Weidman},
  year = {2026},
  howpublished = {NVIDIA blog},
  url = {https://developer.nvidia.com/blog/reduce-decision-model-latency-for-agent-security-with-nvidia-groq-3-lpx/}
}

@article{song2026time,
  title = {{Time to accelerate or slow down: how the German automotive industry copes with the entry of Chinese electric vehicles into the European market}},
  author = {Qi Song and Karoline S. Rogge and Adrian Ely},
  year = {2026},
  journal = {Industrial and Corporate Change},
  doi = {10.1093/icc/dtag060},
  url = {https://doi.org/10.1093/icc/dtag060}
}

@article{tomaev2026patchwork,
  title = {{Patchwork AGI: a safety framework}},
  author = {Nenad Tomašev and Matija Franklin and Julian Jacobs and Sébastien Krier and Simon Osindero},
  year = {2026},
  journal = {Nature Communications},
  doi = {10.1038/s41467-026-79141-0},
  url = {https://doi.org/10.1038/s41467-026-79141-0}
}

@misc{jasani2026scaling,
  title = {{Scaling Data Processing for Agentic Workloads with NVIDIA Reference Architecture}},
  author = {Hiral Jasani},
  year = {2026},
  howpublished = {NVIDIA blog},
  url = {https://developer.nvidia.com/blog/scaling-data-processing-for-agentic-workloads-with-nvidia-reference-architecture/}
}

@article{chakraborty2027enabled,
  title = {{AI-enabled coordination of EV charging and DSM for network-hosting capacity enhancement in distribution grids}},
  author = {Sourav Chakraborty and Subhransu Ranjan Samantaray},
  year = {2027},
  journal = {Electric Power Systems Research},
  doi = {10.1016/j.epsr.2026.114556},
  url = {https://doi.org/10.1016/j.epsr.2026.114556}
}

@article{cai2026exact,
  title = {{Exact finite-time stabilisation for time-varying traffic flow systems}},
  author = {Xiushan Cai and Yuhang Lin and Yue Li and Le Zhang and Yanhua Deng and Liu Leipo},
  year = {2026},
  journal = {International Journal of Control},
  doi = {10.1080/00207179.2026.2769048},
  url = {https://doi.org/10.1080/00207179.2026.2769048}
}

@article{bhise2026efficient,
  title = {{EFFICIENT ALGORITHM DESIGN FOR NETWORK ATTACK IDENTIFICATION TO ENHANCE V2X COMMUNICATION SECURITY IN INTERNET OF VEHICLES}},
  author = {Rajesh Hanmant Bhise and Gurpreet Singh Saini and Shivaji D. Pawar and Amit Munjal and Shankar Patil},
  year = {2026},
  journal = {International Journal of Computer Information Systems and Industrial Management Applications},
  doi = {10.70917/ijcisim-2026-1985},
  url = {https://doi.org/10.70917/ijcisim-2026-1985}
}

@misc{whitfield2026driven,
  title = {{AI-Driven Anomaly Detection and Risk Early-Warning Across Domains: A Systematic Review of Methods, Architectures, and Deployment Challenges}},
  author = {Daniel R. Whitfield},
  year = {2026},
  howpublished = {Journal of Global Engineering Review},
  url = {https://gereview.com/index.php/jger/article/view/43}
}

@article{noor2025review,
  title = {{A Review of Machine Learning and Transfer Learning Strategies for Intrusion Detection Systems in 5G and Beyond}},
  author = {Kinzah Noor and Agbotiname Lucky Imoize and Chun‐Ta Li and Chi-Yao Weng},
  year = {2025},
  journal = {Mathematics},
  doi = {10.3390/math13071088},
  url = {https://doi.org/10.3390/math13071088}
}
```

---
Machine-readable handoff: [`state/latest_plan.json`](https://raw.githubusercontent.com/faysalchowdhoury/scholar-radar/main/state/latest_plan.json). Figures/tables → `scholar-viz`; prose refinement → `scholar-humanize`.
