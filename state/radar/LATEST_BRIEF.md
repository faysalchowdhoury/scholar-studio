# Scholar Radar Daily Brief: 2026-12-26

> 20 new works screened (openalex: 133, arxiv: 200, semantic_scholar: 0 (failed), crossref: 50, rss: 3). Profile: *ML for Smart & Sustainable Transportation and Grid-Interactive Cyber-Physical Systems*. Gap selected: **foundation model × EV charging-load forecasting & grid resilience** (gap score 4.924).

## 1. Working Title & Target Venues

**AEGIS-ST: Attack-Aware Foundation-Model Forecasting with Language-Model Context for EV Charging Load under Privacy Inference Attacks**

Target venues: IEEE Transactions on Smart Grid, IEEE T-ITS, Applied Energy, Nature Energy, IEEE S&P, ACM CCS

## 2. Structured Abstract Draft

- **Background.** Public charging demand is bursty, spatially coupled through the road network, and increasingly sets the peak on distribution feeders. Operators need multi-horizon forecasts that stay usable when telemetry is missing or manipulated.
- **Gap.** Recent foundation model work is aimed at language and generic benchmarks, not at the station-level charging demand under attack. Today's crawl surfaced "Rethinking Scene Graphs in the Foundation Model Era: From Visual Relations to World-State Abstractions" (University of Oxford), which shows the foundation model family moving fast. Of the 20 new papers we screened, none pairs foundation models with EV charging load.
- **Method.** We propose AEGIS-ST. It couples a pretrained time-series foundation model with lightweight adapters, which reuses a model pretrained on billions of time points and adapts it with a few thousand parameters, with an LLM-conditioned forecaster that conditions numeric forecasts on retrieved event descriptions. A residual-consistency head flags nodes whose readings stop agreeing with their graph neighbours, so the forecaster can down-weight them online. Training mixes clean data with privacy inference and privacy inference perturbations drawn from an explicit threat model.
- **Evaluation.** The protocol uses ACN-Data (Caltech Adaptive Charging Network) and UrbanEV (Shenzhen, 1,682 stations), compares against Chronos, TimesFM and Moirai (uni2ts), and reports MAE / RMSE / MAPE at 15-min, 1-h, 24-h horizons together with detection latency (ms).
- **Contribution.** If the hypothesis holds, operators get one model that forecasts and screens its own inputs. Short version: fewer silent failures. Code, attack scripts and splits will be public.

**Full paragraph:**

Public charging demand is bursty, spatially coupled through the road network, and increasingly sets the peak on distribution feeders. Operators need multi-horizon forecasts that stay usable when telemetry is missing or manipulated. Recent foundation model work is aimed at language and generic benchmarks, not at the station-level charging demand under attack. Today's crawl surfaced "Rethinking Scene Graphs in the Foundation Model Era: From Visual Relations to World-State Abstractions" (University of Oxford), which shows the foundation model family moving fast. Of the 20 new papers we screened, none pairs foundation models with EV charging load. We propose AEGIS-ST. It couples a pretrained time-series foundation model with lightweight adapters, which reuses a model pretrained on billions of time points and adapts it with a few thousand parameters, with an LLM-conditioned forecaster that conditions numeric forecasts on retrieved event descriptions. A residual-consistency head flags nodes whose readings stop agreeing with their graph neighbours, so the forecaster can down-weight them online. Training mixes clean data with privacy inference and privacy inference perturbations drawn from an explicit threat model. The protocol uses ACN-Data (Caltech Adaptive Charging Network) and UrbanEV (Shenzhen, 1,682 stations), compares against Chronos, TimesFM and Moirai (uni2ts), and reports MAE / RMSE / MAPE at 15-min, 1-h, 24-h horizons together with detection latency (ms). If the hypothesis holds, operators get one model that forecasts and screens its own inputs. Short version: fewer silent failures. Code, attack scripts and splits will be public.

*Keywords:* foundation model, large language model, EV charging load, privacy inference, robust forecasting, anomaly detection

## 3. Problem Statement & Notation

Given a dynamic graph $G_t$ and a possibly manipulated history $\tilde{X}$, learn $f_\theta$ that forecasts station-level charging demand over horizon $H$ while producing per-node trust scores $s_\omega$, such that worst-case error under the threat set $\Delta$ stays within a factor $(1+\kappa)$ of clean error and detection latency stays below a safety budget $\tau$.

```latex
G_t = (\mathcal{V}, \mathcal{E}_t, \mathbf{A}_t)\ \text{dynamic graph of } N=|\mathcal{V}| \text{ nodes (stations / vehicles / sensors)}
\mathbf{X}_{t-L+1:t} \in \mathbb{R}^{N \times L \times F}\ \text{observed history},\ \mathbf{Y}_{t+1:t+H} \in \mathbb{R}^{N \times H}\ \text{targets}
\tilde{\mathbf{X}} = \mathbf{X} + \boldsymbol{\delta},\ \|\boldsymbol{\delta}\|_{p} \le \epsilon,\ \boldsymbol{\delta} \in \Delta_{\text{threat}}\ \text{(adversarial manipulation)}
f_\theta = h_\phi \circ g_\psi\ \text{with temporal encoder } g_\psi \text{ and graph mixer } h_\phi;\ s_\omega(\tilde{\mathbf{X}}) \in [0,1]^N\ \text{trust scores}
\min_\theta \ \mathbb{E}_{(\mathbf{X},\mathbf{Y})}\Big[\max_{\boldsymbol{\delta}\in\Delta}\ \ell\big(f_\theta(\tilde{\mathbf{X}} \odot s_\omega),\mathbf{Y}\big)\Big] + \lambda\, \mathcal{L}_{\text{detect}}(s_\omega)
```

## 4. Proposed System Architecture / Algorithm Pipeline

1. Ingest: windowed telemetry (station-level charging demand) + road/feeder graph snapshot $G_t$.
2. Temporal encoder: pretrained time-series foundation model with lightweight adapters per node (reuses a model pretrained on billions of time points and adapts it with a few thousand parameters).
3. Spatial mixer: LLM-conditioned forecaster (conditions numeric forecasts on retrieved event descriptions).
4. Trust head: residual-consistency scorer $s_\omega$ comparing each node with its graph neighbours and its own forecast residual.
5. Gated forecast: down-weight low-trust inputs; output multi-horizon quantiles.
6. Adversarial curriculum: inner maximisation over privacy inference with budget $\epsilon$ ramp.
7. Operator report: forecast, flagged nodes, and an attribution trace per alert.

```text
telemetry + G_t ──► temporal encoder ──► spatial mixer ──► trust head ──► gated quantile forecast
                          ▲                                   │
                          └──── adversarial curriculum ◄──────┘ (inner max over threat set Δ)
```

## 5. Novelty Differentiation Table

Reverse-literature check (live, query: `foundation model large language model EV charging load privacy inference robust forecasting anomaly detection`, 12 candidates). Minimum novelty distance: **0.953** → clear.

| # | Closest Prior Work | What It Does | Stated Gap | Our Proposed Method | Novelty Distance |
|---|---|---|---|---|---|
| 1 | [Models for Forecasting Electric Vehicle Charging Demand—A Review](https://doi.org/10.3390/en19215219) (2026) | The rapid expansion of electric vehicles (EVs) introduces highly dynamic, unpredictable load profiles that threaten power grid stability and complicate operation across distribution systems and battery swapping faciliti… | No stated limitation; method uses large language model | adds foundation model, privacy inference; joint TSFM+LLM forecasting with an online trust head trained against an explicit threat model | 0.953 |
| 2 | [An Anomaly-Aware, Q-Learning Framework for Real-Time Scheduling in Multi-Station EV Chargi](https://doi.org/10.3390/electronics15112494) (2026) | Electric vehicle (EV) charging networks face major operational challenges, including demand uncertainty, peak-load congestion, and anomalous charging behavior, particularly in multi-station environments | No stated limitation; method uses reinforcement learning | adds foundation model, large language model, privacy inference; joint TSFM+LLM forecasting with an online trust head trained against an explicit threat model | 0.957 |
| 3 | [Adaptive model poisoning detection in federated learning for EV charging networks: a block](https://doi.org/10.1186/s43067-026-00401-6) (2026) | The rapid expansion of electric vehicle charging infrastructure necessitates collaborative machine learning approaches to detect cyber threats across distributed networks while preserving operator privacy | No stated limitation; method uses federated learning | adds foundation model, large language model, privacy inference; joint TSFM+LLM forecasting with an online trust head trained against an explicit threat model | 0.96 |

## 6. Datasets, Baselines, Metrics & Ablation Matrix

**Open datasets / simulators**

- [ACN-Data (Caltech Adaptive Charging Network)](https://ev.caltech.edu/dataset): session-level charging records
- [UrbanEV (Shenzhen, 1,682 stations)](https://github.com/IntelligentSystemsLab/UrbanEV): city-scale occupancy/volume time series
- [Open Power System Data - time series](https://data.open-power-system-data.org/time_series/): system load & renewables for grid coupling
- [pandapower (feeder simulation)](https://github.com/e2nIEE/pandapower): distribution-grid impact studies
- [VeReMi / VeReMi Extension](https://veremi-dataset.github.io/): V2X misbehavior (position/speed falsification, Sybil, DoS)

**Open-source baselines**

- [Chronos](https://github.com/amazon-science/chronos-forecasting)
- [TimesFM](https://github.com/google-research/timesfm)
- [Moirai (uni2ts)](https://github.com/SalesforceAIResearch/uni2ts)
- [Time-Series-Library](https://github.com/thuml/Time-Series-Library)

**Metrics:** MAE / RMSE / MAPE at 15-min, 1-h, 24-h horizons; CRPS for probabilistic forecasts; peak-hour error; feeder overload hours avoided (simulated); detection latency (ms)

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
| 1 | Rethinking Scene Graphs in the Foundation Model Era: From Visual Relations to World-State Abstractions | Shengqiong Wu, Michael Ying Yang, Long Chen et al. (University of Oxford, University of Washington) | [doi:10.48550/arxiv.2612.41457](https://arxiv.org/abs/2612.41457) | – | From university of oxford, university of washington; uses foundation model, multimodal transformer (score 0.45). |
| 2 | Efficient Agnostic Learning of DNFs with Queries | Alexandru Gheorghiu (IBM Research) | [paper](https://hexagonmath.org/2612.07932) | – | From ibm research; touches ev charging-load forecasting & grid resilience (score 0.45). |
| 3 | Adapting Oral Cancer Histopathology Models to Breast Cancer Lymph-Node Metastases Using Unlabeled Target Patches and a S | Abdul Quddus Mozumder, Hasibul Islam, Sharmin Islam et al. (Stanford University) | [doi:10.3390/biomedicines0004787842](https://doi.org/10.3390/biomedicines0004787842) | – | From stanford university; uses large language model; touches v2x / cyber-physical security (score 0.44). |
| 4 | Mixture of Earths: A Layer-Selection Framework for Fusing Geospatial Foundation Models | Georgios Athanasiou, Carmen Oliver Huidobro, Christian Lange et al. (University of Oxford) | [doi:10.48550/arxiv.2612.41252](https://arxiv.org/abs/2612.41252) | – | From university of oxford; uses foundation model (score 0.43). |
| 5 | Scout Knowledge: Evidence-Anchored Feature Ontologies and Code Knowledge Graphs for a Production DBMS | Jyoti Leeka (Microsoft Research) | [doi:10.5281/zenodo.25629984](https://doi.org/10.5281/zenodo.25629984) | – | From microsoft research; uses large language model, llm agent (score 0.43). |
| 6 | Sharp Privacy Costs for Gaussian Posterior Means | Hossein Esfandiari, Mohammad Taghi Hajiaghayi (Google Research) | [paper](https://hexagonmath.org/2612.07933) | – | From google research; touches smart & sustainable transportation; threat model: privacy inference (score 0.41). |
| 7 | Manicraft: Agentic Manipulation of Articulated Objects | Fernando Julio Cendra, Shangzhe Wu, Gül Varol (University of Cambridge) | [doi:10.48550/arxiv.2612.41040](https://arxiv.org/abs/2612.41040) | – | From university of cambridge; uses large language model, llm agent (score 0.41). |
| 8 | Initial Survey of Evaluation Methods for Knowledge Graph RAGs | Chenxi Zhang, Nicola Carboni (UIUC) | [doi:10.1002/pra2.70291](https://doi.org/10.1002/pra2.70291) | – | From uiuc; uses large language model, retrieval-augmented generation (score 0.40). |
| 9 | The First Phase Transition in Rate-Distortion Theory with Bregman Losses: Support Bifurcation Near Zero Rate | Jiayang Zou, Tiancheng Shan, Luyao Fan et al. (Stanford University) | [doi:10.48550/arxiv.2612.40972](https://arxiv.org/abs/2612.40972) | – | From stanford university; touches smart & sustainable transportation (score 0.38). |
| 10 | Allo3DLM: Video-Free Motion Captioning in the Context of Environment | Dominik Hollidt, Christian Holz (ETH Zurich) | [doi:10.48550/arxiv.2612.41351](https://arxiv.org/abs/2612.41351) | – | From eth zurich; uses large language model (score 0.38). |
| 11 | Authorization-Preserving Context Lifecycles for Long-Horizon AI Agents | Genliang Zhu, Chu Wang (Georgia Tech, UIUC) | [doi:10.2139/ssrn.7580538](https://doi.org/10.2139/ssrn.7580538) | – | From georgia tech, uiuc; uses llm agent (score 0.37). |
| 12 | Grid-forming control for non-isolated multiport converters under distribution grid disturbances | Martí Domínguez-Hernàndez, Marc Cheah-Mañé, Robert Griñó et al. | [doi:10.1016/j.epsr.2026.114797](https://doi.org/10.1016/j.epsr.2026.114797) | – | Touches ev charging-load forecasting & grid resilience (score 0.35). |

## 8. Trend Radar

- **Emerging keyphrases:** context, agents, graph, knowledge, control, time, distribution, motion, evaluation, grid, foundation, generation
- **Architectures today:** large language model (5), llm agent (3), foundation model (2), multimodal transformer (1), retrieval-augmented generation (1)
- **Threat models today:** privacy inference (1)
- **Datasets mentioned:** –
- **Cluster** (18 papers): context, agents, graph, knowledge, control, time
- **Cluster** (3 papers): structural
- **Stated limitations / future-work hooks:**
  - *Initial Survey of Evaluation Methods for Knowledge Graph RAGs*: "The contribution further identifies key open challenges in the literature, such as the lack of standardized benchmarks, instability of LLM‐as‐a‐judge evaluation methods, and the lack of user studies."
- **Ranked cross-domain gaps:**
  - foundation model × EV charging-load forecasting & grid resilience: score 4.924 (2 arch papers, 2 domain papers, 0 at the intersection)
  - foundation model × Smart & sustainable transportation: score 4.924 (2 arch papers, 2 domain papers, 0 at the intersection)
  - foundation model × V2X / cyber-physical security: score 4.8 (2 arch papers, 1 domain papers, 0 at the intersection)
  - foundation model × Predictive energy & emissions modeling: score 4.5 (2 arch papers, 0 domain papers, 0 at the intersection)
  - large language model × EV charging-load forecasting & grid resilience: score 3.724 (5 arch papers, 2 domain papers, 0 at the intersection)

## 9. Copy-Paste LaTeX Publication Outline

```latex
\documentclass[journal]{IEEEtran}
\usepackage{amsmath,amssymb,booktabs,graphicx,algorithm,algpseudocode,hyperref}
\title{AEGIS-ST: Attack-Aware Foundation-Model Forecasting with Language-Model Context for EV Charging Load under Privacy Inference Attacks}
\author{Author Names\thanks{Affiliations.}}
\begin{document}
\maketitle
\begin{abstract}
Public charging demand is bursty, spatially coupled through the road network, and increasingly sets the peak on distribution feeders. Operators need multi-horizon forecasts that stay usable when telemetry is missing or manipulated. Recent foundation model work is aimed at language and generic benchmarks, not at the station-level charging demand under attack. Today's crawl surfaced "Rethinking Scene Graphs in the Foundation Model Era: From Visual Relations to World-State Abstractions" (University of Oxford), which shows the foundation model family moving fast. Of the 20 new papers we screened, none pairs foundation models with EV charging load. We propose AEGIS-ST. It couples a pretrained time-series foundation model with lightweight adapters, which reuses a model pretrained on billions of time points and adapts it with a few thousand parameters, with an LLM-conditioned forecaster that conditions numeric forecasts on retrieved event descriptions. A residual-consistency head flags nodes whose readings stop agreeing with their graph neighbours, so the forecaster can down-weight them online. Training mixes clean data with privacy inference and privacy inference perturbations drawn from an explicit threat model. The protocol uses ACN-Data (Caltech Adaptive Charging Network) and UrbanEV (Shenzhen, 1,682 stations), compares against Chronos, TimesFM and Moirai (uni2ts), and reports MAE / RMSE / MAPE at 15-min, 1-h, 24-h horizons together with detection latency (ms). If the hypothesis holds, operators get one model that forecasts and screens its own inputs. Short version: fewer silent failures. Code, attack scripts and splits will be public.
\end{abstract}
\begin{IEEEkeywords}
foundation model, large language model, EV charging load, privacy inference, robust forecasting, anomaly detection
\end{IEEEkeywords}

\section{Introduction}
% Motivation: EV charging-load forecasting \& grid resilience; gap: foundation model x EV charging-load forecasting \& grid resilience under attack.
% Contributions (3 bullets): model, trust head + threat model, open benchmark protocol.
Recent work \cite{wu2026rethinking,gheorghiu2026efficient,mozumder2026adapting,athanasiou2026mixture,leeka2026scout} ...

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
  \State Ingest: windowed telemetry (station-level charging demand) + road/feeder graph snapshot G\_t.
  \State Temporal encoder: pretrained time-series foundation model with lightweight adapters per node (reuses a model pretrained on billions of time points and adapts it with a few thousand parameters).
  \State Spatial mixer: LLM-conditioned forecaster (conditions numeric forecasts on retrieved event descriptions).
  \State Trust head: residual-consistency scorer s\_\omega comparing each node with its graph neighbours and its own forecast residual.
  \State Gated forecast: down-weight low-trust inputs; output multi-horizon quantiles.
  \State Adversarial curriculum: inner maximisation over privacy inference with budget \epsilon ramp.
  \State Operator report: forecast, flagged nodes, and an attribution trace per alert.
\end{algorithmic}
\end{algorithm}

\section{Experimental Setup}
% Datasets: ACN-Data (Caltech Adaptive Charging Network); UrbanEV (Shenzhen, 1,682 stations); Open Power System Data - time series; pandapower (feeder simulation); VeReMi / VeReMi Extension
% Baselines: Chronos; TimesFM; Moirai (uni2ts); Time-Series-Library
% Metrics: MAE / RMSE / MAPE at 15-min, 1-h, 24-h horizons; CRPS for probabilistic forecasts; peak-hour error; feeder overload hours avoided (simulated); detection latency (ms)

\begin{table}[t]
\centering
\caption{Closest prior work vs.\ AEGIS-ST}
\begin{tabular}{p{2.6cm}p{2.6cm}p{2.6cm}}
\toprule
Prior work & What it does & Our difference \\
\midrule
    Models for Forecasting Electric Vehicle Charging Demand—A Re (2026) & The rapid expansion of electric vehicles (EVs) introduces highly dynamic, unpredictable lo & adds foundation model, privacy inference; joint TSFM+LLM forecasting with an online trust  \\
    An Anomaly-Aware, Q-Learning Framework for Real-Time Schedul (2026) & Electric vehicle (EV) charging networks face major operational challenges, including deman & adds foundation model, large language model, privacy inference; joint TSFM+LLM forecasting \\
    Adaptive model poisoning detection in federated learning for (2026) & The rapid expansion of electric vehicle charging infrastructure necessitates collaborative & adds foundation model, large language model, privacy inference; joint TSFM+LLM forecasting \\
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
@misc{wu2026rethinking,
  title = {{Rethinking Scene Graphs in the Foundation Model Era: From Visual Relations to World-State Abstractions}},
  author = {Shengqiong Wu and Michael Ying Yang and Long Chen and Angela Dai and Ranjay Krishna and Hao Fei},
  year = {2026},
  eprint = {2612.41457},
  archivePrefix = {arXiv},
  howpublished = {arXiv},
  doi = {10.48550/arxiv.2612.41457},
  url = {https://arxiv.org/abs/2612.41457}
}

@misc{gheorghiu2026efficient,
  title = {{Efficient Agnostic Learning of DNFs with Queries}},
  author = {Alexandru Gheorghiu},
  year = {2026},
  howpublished = {Hexagon},
  url = {https://hexagonmath.org/2612.07932}
}

@article{mozumder2026adapting,
  title = {{Adapting Oral Cancer Histopathology Models to Breast Cancer Lymph-Node Metastases Using Unlabeled Target Patches and a Small Labeled Selection Set}},
  author = {Abdul Quddus Mozumder and Hasibul Islam and Sharmin Islam and Rashadul Islam Sumon and Samia Allaoua Chelloug and Mohammad Hassan Ali Al-Onaizan and Mohammed Saleh Ali Muthanna},
  year = {2026},
  journal = {Biomedicines},
  doi = {10.3390/biomedicines0004787842},
  url = {https://doi.org/10.3390/biomedicines0004787842}
}

@misc{athanasiou2026mixture,
  title = {{Mixture of Earths: A Layer-Selection Framework for Fusing Geospatial Foundation Models}},
  author = {Georgios Athanasiou and Carmen Oliver Huidobro and Christian Lange and Choukouriyah Arinloye and Ioannis Papoutsis and Oscar J Pellicier and Gustau Camps Valls and Nikolaos Ioannis Bountos and Shruti Nath and Kai Hendrik Cohrs},
  year = {2026},
  eprint = {2612.41252},
  archivePrefix = {arXiv},
  howpublished = {arXiv},
  doi = {10.48550/arxiv.2612.41252},
  url = {https://arxiv.org/abs/2612.41252}
}

@article{leeka2026scout,
  title = {{Scout Knowledge: Evidence-Anchored Feature Ontologies and Code Knowledge Graphs for a Production DBMS}},
  author = {Jyoti Leeka},
  year = {2026},
  journal = {Zenodo (CERN European Organization for Nuclear Research)},
  doi = {10.5281/zenodo.25629984},
  url = {https://doi.org/10.5281/zenodo.25629984}
}

@misc{esfandiari2026sharp,
  title = {{Sharp Privacy Costs for Gaussian Posterior Means}},
  author = {Hossein Esfandiari and Mohammad Taghi Hajiaghayi},
  year = {2026},
  howpublished = {Hexagon},
  url = {https://hexagonmath.org/2612.07933}
}

@misc{cendra2026manicraft,
  title = {{Manicraft: Agentic Manipulation of Articulated Objects}},
  author = {Fernando Julio Cendra and Shangzhe Wu and Gül Varol},
  year = {2026},
  eprint = {2612.41040},
  archivePrefix = {arXiv},
  howpublished = {arXiv},
  doi = {10.48550/arxiv.2612.41040},
  url = {https://arxiv.org/abs/2612.41040}
}

@article{zhang2026initial,
  title = {{Initial Survey of Evaluation Methods for Knowledge Graph RAGs}},
  author = {Chenxi Zhang and Nicola Carboni},
  year = {2026},
  journal = {Proceedings of the Association for Information Science and Technology},
  doi = {10.1002/pra2.70291},
  url = {https://doi.org/10.1002/pra2.70291}
}

@misc{zou2026first,
  title = {{The First Phase Transition in Rate-Distortion Theory with Bregman Losses: Support Bifurcation Near Zero Rate}},
  author = {Jiayang Zou and Tiancheng Shan and Luyao Fan and Jiayang Gao and Wang Jia},
  year = {2026},
  eprint = {2612.40972},
  archivePrefix = {arXiv},
  howpublished = {arXiv},
  doi = {10.48550/arxiv.2612.40972},
  url = {https://arxiv.org/abs/2612.40972}
}

@misc{hollidt2026allo,
  title = {{Allo3DLM: Video-Free Motion Captioning in the Context of Environment}},
  author = {Dominik Hollidt and Christian Holz},
  year = {2026},
  eprint = {2612.41351},
  archivePrefix = {arXiv},
  howpublished = {arXiv},
  doi = {10.48550/arxiv.2612.41351},
  url = {https://arxiv.org/abs/2612.41351}
}

@article{zhu2026authorization,
  title = {{Authorization-Preserving Context Lifecycles for Long-Horizon AI Agents}},
  author = {Genliang Zhu and Chu Wang},
  year = {2026},
  journal = {SSRN Electronic Journal},
  doi = {10.2139/ssrn.7580538},
  url = {https://doi.org/10.2139/ssrn.7580538}
}

@article{domnguezhernndez2027grid,
  title = {{Grid-forming control for non-isolated multiport converters under distribution grid disturbances}},
  author = {Martí Domínguez-Hernàndez and Marc Cheah-Mañé and Robert Griñó and Oriol Gomis-Bellmunt},
  year = {2027},
  journal = {Electric Power Systems Research},
  doi = {10.1016/j.epsr.2026.114797},
  url = {https://doi.org/10.1016/j.epsr.2026.114797}
}

@article{bielecki2026models,
  title = {{Models for Forecasting Electric Vehicle Charging Demand—A Review}},
  author = {Andrzej Bielecki and Marzena Bielecka and Igor Wojnicki and Przemysław Bielecki},
  year = {2026},
  journal = {Energies},
  doi = {10.3390/en19215219},
  url = {https://doi.org/10.3390/en19215219}
}

@article{hossen2026anomaly,
  title = {{An Anomaly-Aware, Q-Learning Framework for Real-Time Scheduling in Multi-Station EV Charging Networks}},
  author = {Md Sabbir Hossen and Gobbi Ramasamy and Ngu Eng Eng and Marran Al Qwaid},
  year = {2026},
  journal = {Electronics},
  doi = {10.3390/electronics15112494},
  url = {https://doi.org/10.3390/electronics15112494}
}

@article{rahmati2026adaptive,
  title = {{Adaptive model poisoning detection in federated learning for EV charging networks: a blockchain-anchored explainable AI approach}},
  author = {Milad Rahmati and Nasrin Rahmati},
  year = {2026},
  journal = {Journal of Electrical Systems and Information Technology},
  doi = {10.1186/s43067-026-00401-6},
  url = {https://doi.org/10.1186/s43067-026-00401-6}
}
```

---
Machine-readable handoff: [`state/latest_plan.json`](https://raw.githubusercontent.com/faysalchowdhoury/scholar-radar/main/state/latest_plan.json). Figures/tables → `scholar-viz`; prose refinement → `scholar-humanize`.
