# Scholar Radar Daily Brief: 2026-11-29

> 12 new works screened (openalex: 41, arxiv: 0, semantic_scholar: 100, crossref: 50, rss: 0). Profile: *ML for Smart & Sustainable Transportation and Grid-Interactive Cyber-Physical Systems*. Gap selected: **multimodal transformer × Predictive energy & emissions modeling** (gap score 3.82).

## 1. Working Title & Target Venues

**FLOWSENTRY: Attack-Aware Multimodal Forecasting with Graph Message Passing for Vehicle Energy and Emissions under False Data Injection**

Target venues: Applied Energy, IEEE T-ITS, Transportation Research Part D, NeurIPS (Datasets & Benchmarks), IEEE S&P, ACM CCS

## 2. Structured Abstract Draft

- **Background.** Energy and emissions estimates drive eco-routing, fleet electrification and carbon accounting, yet most models are fitted per vehicle type and degrade on unseen routes, weather and drivers.
- **Gap.** Recent multimodal transformer work is aimed at language and generic benchmarks, not at the trip-level energy and CO2 trace under attack. Today's crawl surfaced "Sparse Transcoder Circuit Tracing for Causal Validation and Steering of a VLA Action Expert" (Apple), which shows the multimodal transformer family moving fast. Of the 12 new papers we screened, none pairs multimodal transformers with vehicle energy & emissions.
- **Method.** We propose FLOWSENTRY. It couples a multimodal transformer fusing telemetry, maps and text, which aligns time series, road-graph tokens and operator notes in one attention space, with a spatio-temporal graph neural network that propagates information over a learned adjacency between sensors. A residual-consistency head flags nodes whose readings stop agreeing with their graph neighbours, so the forecaster can down-weight them online. Training mixes clean data with false data injection and spoofing / sybil perturbations drawn from an explicit threat model.
- **Evaluation.** The protocol uses Vehicle Energy Dataset (VED) and eVED (extended VED), compares against iTransformer, Time-Series-Library and Chronos, and reports MAE / MAPE of trip energy (kWh, L) together with detection latency (ms).
- **Contribution.** If the hypothesis holds, operators get one model that forecasts and screens its own inputs. Short version: fewer silent failures. Code, attack scripts and splits will be public.

**Full paragraph:**

Energy and emissions estimates drive eco-routing, fleet electrification and carbon accounting, yet most models are fitted per vehicle type and degrade on unseen routes, weather and drivers. Recent multimodal transformer work is aimed at language and generic benchmarks, not at the trip-level energy and CO2 trace under attack. Today's crawl surfaced "Sparse Transcoder Circuit Tracing for Causal Validation and Steering of a VLA Action Expert" (Apple), which shows the multimodal transformer family moving fast. Of the 12 new papers we screened, none pairs multimodal transformers with vehicle energy & emissions. We propose FLOWSENTRY. It couples a multimodal transformer fusing telemetry, maps and text, which aligns time series, road-graph tokens and operator notes in one attention space, with a spatio-temporal graph neural network that propagates information over a learned adjacency between sensors. A residual-consistency head flags nodes whose readings stop agreeing with their graph neighbours, so the forecaster can down-weight them online. Training mixes clean data with false data injection and spoofing / sybil perturbations drawn from an explicit threat model. The protocol uses Vehicle Energy Dataset (VED) and eVED (extended VED), compares against iTransformer, Time-Series-Library and Chronos, and reports MAE / MAPE of trip energy (kWh, L) together with detection latency (ms). If the hypothesis holds, operators get one model that forecasts and screens its own inputs. Short version: fewer silent failures. Code, attack scripts and splits will be public.

*Keywords:* multimodal transformer, graph neural network, vehicle energy & emissions, false data injection, robust forecasting, anomaly detection

## 3. Problem Statement & Notation

Given a dynamic graph $G_t$ and a possibly manipulated history $\tilde{X}$, learn $f_\theta$ that forecasts trip-level energy and CO2 trace over horizon $H$ while producing per-node trust scores $s_\omega$, such that worst-case error under the threat set $\Delta$ stays within a factor $(1+\kappa)$ of clean error and detection latency stays below a safety budget $\tau$.

```latex
G_t = (\mathcal{V}, \mathcal{E}_t, \mathbf{A}_t)\ \text{dynamic graph of } N=|\mathcal{V}| \text{ nodes (stations / vehicles / sensors)}
\mathbf{X}_{t-L+1:t} \in \mathbb{R}^{N \times L \times F}\ \text{observed history},\ \mathbf{Y}_{t+1:t+H} \in \mathbb{R}^{N \times H}\ \text{targets}
\tilde{\mathbf{X}} = \mathbf{X} + \boldsymbol{\delta},\ \|\boldsymbol{\delta}\|_{p} \le \epsilon,\ \boldsymbol{\delta} \in \Delta_{\text{threat}}\ \text{(adversarial manipulation)}
f_\theta = h_\phi \circ g_\psi\ \text{with temporal encoder } g_\psi \text{ and graph mixer } h_\phi;\ s_\omega(\tilde{\mathbf{X}}) \in [0,1]^N\ \text{trust scores}
\min_\theta \ \mathbb{E}_{(\mathbf{X},\mathbf{Y})}\Big[\max_{\boldsymbol{\delta}\in\Delta}\ \ell\big(f_\theta(\tilde{\mathbf{X}} \odot s_\omega),\mathbf{Y}\big)\Big] + \lambda\, \mathcal{L}_{\text{detect}}(s_\omega)
```

## 4. Proposed System Architecture / Algorithm Pipeline

1. Ingest: windowed telemetry (trip-level energy and CO2 trace) + road/feeder graph snapshot $G_t$.
2. Temporal encoder: multimodal transformer fusing telemetry, maps and text per node (aligns time series, road-graph tokens and operator notes in one attention space).
3. Spatial mixer: spatio-temporal graph neural network (propagates information over a learned adjacency between sensors).
4. Trust head: residual-consistency scorer $s_\omega$ comparing each node with its graph neighbours and its own forecast residual.
5. Gated forecast: down-weight low-trust inputs; output multi-horizon quantiles.
6. Adversarial curriculum: inner maximisation over false data injection, spoofing / sybil with budget $\epsilon$ ramp.
7. Operator report: forecast, flagged nodes, and an attribution trace per alert.

```text
telemetry + G_t ──► temporal encoder ──► spatial mixer ──► trust head ──► gated quantile forecast
                          ▲                                   │
                          └──── adversarial curriculum ◄──────┘ (inner max over threat set Δ)
```

## 5. Novelty Differentiation Table

Reverse-literature check (live, query: `multimodal transformer graph neural network vehicle energy & emissions false data injection robust forecasting anomaly detection`, 15 candidates). Minimum novelty distance: **0.957** → clear.

| # | Closest Prior Work | What It Does | Stated Gap | Our Proposed Method | Novelty Distance |
|---|---|---|---|---|---|
| 1 | [Enhancing Smart Grid Security and Efficiency: AI, Energy Routing, and T&D Innovations (A R](https://doi.org/10.3390/en18174747) (2025) | This paper presents an in-depth review of cybersecurity challenges and advanced solutions in modern power-generation systems, with particular emphasis on smart grids | Future research directions include high-resolution forecasting, adaptive optimization, and the integration of quantum–AI methods to improve scalability, reliability, and resilience. | adds graph neural network, spoofing / sybil; targets Predictive energy & emissions modeling; joint MMT+STGNN forecasting with an online trust head trained against an explicit threat model | 0.957 |
| 2 | [Recent Advances in Transformer and Large Language Models for UAV Applications](https://doi.org/10.1145/3828658) (2026) | The rapid advancement of Transformer-based models has reshaped the landscape of uncrewed aerial vehicle (UAV) systems by enhancing perception, decision-making, and autonomy | No stated limitation; method uses large language model, reinforcement learning, transformer | adds graph neural network, multimodal transformer, false data injection; targets Predictive energy & emissions modeling; joint MMT+STGNN forecasting with an online trust head trained against an explicit threat model | 0.965 |
| 3 | [Deep learning for multivariate time series anomaly detection: an evaluation of reconstruct](https://doi.org/10.1007/s10462-025-11401-9) (2025) | In the field of anomaly detection in time series, remarkable advances based on deep learning methodologies and, more specifically, reconstruction-based methods have been proposed | No stated limitation; method uses a conventional pipeline | adds graph neural network, multimodal transformer, false data injection; targets Predictive energy & emissions modeling; joint MMT+STGNN forecasting with an online trust head trained against an explicit threat model | 0.968 |

## 6. Datasets, Baselines, Metrics & Ablation Matrix

**Open datasets / simulators**

- [Vehicle Energy Dataset (VED)](https://github.com/gsoh/VED): 383 vehicles, fuel/energy + GPS
- [eVED (extended VED)](https://github.com/zhangsl2013/eVED): map-matched VED with road attributes
- [Open Power System Data - time series](https://data.open-power-system-data.org/time_series/): grid carbon intensity proxy
- [VeReMi / VeReMi Extension](https://veremi-dataset.github.io/): V2X misbehavior (position/speed falsification, Sybil, DoS)

**Open-source baselines**

- [iTransformer](https://github.com/thuml/iTransformer)
- [Time-Series-Library](https://github.com/thuml/Time-Series-Library)
- [Chronos](https://github.com/amazon-science/chronos-forecasting)
- [Graph WaveNet](https://github.com/nnzhan/Graph-WaveNet)
- [DCRNN](https://github.com/liyaguang/DCRNN)
- [PyTorch Geometric](https://github.com/pyg-team/pytorch_geometric)

**Metrics:** MAE / MAPE of trip energy (kWh, L); CO2 error (g/km); zero-shot error on unseen vehicles; calibration (PICP) of prediction intervals; detection latency (ms)

| Variant | Temporal encoder | Spatial mixer | Trust head | Adversarial curriculum |
|---|---|---|---|---|
| Full model | ✓ | ✓ | ✓ | ✓ |
| - trust head | ✓ | ✓ | ✗ | ✓ |
| - adversarial curriculum | ✓ | ✓ | ✓ | ✗ |
| - STGNN spatial mixer | ✓ | ✗ | ✓ | ✓ |
| MMT → Transformer encoder | ✗ | ✓ | ✓ | ✓ |

## 7. Today's Top Crawled Papers & Lab Releases

| # | Title | Authors & Lab/University | DOI / arXiv / Blog URL | Code | Why It Matters |
|---|---|---|---|---|---|
| 1 | Performance of Lithium-ion and Sodium-ion batteries for fast charging of electric vehicles: State-of-the-art review | Nosrat Jahan, Yasser A. Hassan, Fares A. AlMomani et al. (MIT) | [doi:10.1016/j.clema.2026.100450](https://doi.org/10.1016/j.clema.2026.100450) | – | From mit; touches predictive energy & emissions modeling (score 0.71). |
| 2 | Fuel-price dynamics and technology deployment in the UK power sector toward carbon neutrality | Roghayeh Yousef, David M. Reiner, Niall Mac Dowell (University of Cambridge) | [doi:10.1016/j.isci.2026.118306](https://doi.org/10.1016/j.isci.2026.118306) | – | From university of cambridge; touches predictive energy & emissions modeling (score 0.49). |
| 3 | Sustainable energy management of renewable resources integration using temporal evolution Network-Learning in smart grid | H. Alnuman, A. Fathy, K. Kaâniche et al. | [doi:10.1016/j.asej.2026.104529](https://www.semanticscholar.org/paper/9f433ded363d6722d8fa278cfc1b8f8a5276b491) | – | Touches ev charging-load forecasting & grid resilience (score 0.46). |
| 4 | Sparse Transcoder Circuit Tracing for Causal Validation and Steering of a VLA Action Expert | Ahmed Khidre, Junyi Li, Sai Kavya Marthala et al. (Apple) | [doi:10.5281/zenodo.24623549](https://doi.org/10.5281/zenodo.24623549) | – | From apple; uses multimodal transformer (score 0.42). |
| 5 | Sharp‐Interface NbO x /HfO 2 Bilayer Memristor Enabling Multilevel States and Synaptic Plasticity for Neuromorphic Compu | Muhammad Wajid Zulfiqar, Rimsha Zulfiqar, Sobia Nisar et al. (MIT) | [doi:10.1002/adfm.79872](https://doi.org/10.1002/adfm.79872) | – | From mit (score 0.36). |
| 6 | Digital twin and 5G NR V2X enabled vehicular fog computing framework for delay-sensitive distributed applications | Ayaz Ahmad, Wilayat Khan | [doi:10.1016/j.compeleceng.2026.111695](https://www.semanticscholar.org/paper/a9b10e9c3f9746ece4fde8618ac6616913cdcec6) | – | Touches v2x / cyber-physical security (score 0.35). |
| 7 | Optimizing Flexible Complex Systems With Coupled and Co‐Evolving Subsystems Under Operational Uncertainties | Koki Ho, Masafumi Isaji, Malav Patel et al. (Georgia Tech) | [doi:10.1002/sys.70099](https://doi.org/10.1002/sys.70099) | – | From georgia tech (score 0.33). |
| 8 | Expressiveness, Separation and Complexity Analyses on Multiparty Session Types: Invited Presentation at the Combined 33r | Nobuko Yoshida (University of Oxford) | [doi:10.4204/eptcs.458.1](https://doi.org/10.4204/eptcs.458.1) | – | From university of oxford (score 0.31). |
| 9 | A 10-year breast cancer risk model based on image-data mediates modifiable risk factors of breast cancer | Mikael Eriksson, Kamila Czene, Per Hall et al. (University of Cambridge) | [doi:10.1038/s41523-026-01083-z](https://doi.org/10.1038/s41523-026-01083-z) | – | From university of cambridge (score 0.31). |
| 10 | DIELECTRIC PROPERTY MEASUREMENT OF VITRIFICATION SOLUTIONS TO IMPROVE ELECTROMAGNETIC REWARMING FOR CRYOPRESERVATION | Wenzhao Wang, Tianpu Li, Zihan Diao et al. (University of Washington) | [doi:10.1016/j.cryobiol.2026.105834](https://doi.org/10.1016/j.cryobiol.2026.105834) | – | From university of washington (score 0.31). |
| 11 | BUILDING AN AI-DRIVEN DISCOVERY ENGINE FOR CRYOBIOLOGY | Matthew J. Powell-Palm, Markus J. Buehler, Jonathan L. Belof et al. (MIT) | [doi:10.1016/j.cryobiol.2026.105731](https://doi.org/10.1016/j.cryobiol.2026.105731) | – | From mit (score 0.31). |
| 12 | Surface Modification of Zn Anodes by Phosphoric Acid Etching for Stable Zn Plating/Stripping in Aqueous Electrolytes | Chaerin Moon, Oh‐Hyun Kwon, 원종호 et al. (Georgia Tech) | [doi:10.1007/s11814-026-00895-w](https://doi.org/10.1007/s11814-026-00895-w) | – | From georgia tech (score 0.31). |

## 8. Trend Radar

- **Emerging keyphrases:** energy, discovery, computing, operational, improve, management, sustainable, stable, deployment, applications, resources, systems
- **Architectures today:** multimodal transformer (1)
- **Threat models today:** –
- **Datasets mentioned:** MNIST (1)
- **Cluster** (8 papers): energy, improve, management, sustainable, stable, deployment
- **Ranked cross-domain gaps:**
  - multimodal transformer × Predictive energy & emissions modeling: score 3.82 (1 arch papers, 3 domain papers, 0 at the intersection)
  - multimodal transformer × EV charging-load forecasting & grid resilience: score 3.724 (1 arch papers, 2 domain papers, 0 at the intersection)
  - multimodal transformer × V2X / cyber-physical security: score 3.6 (1 arch papers, 1 domain papers, 0 at the intersection)
  - multimodal transformer × Smart & sustainable transportation: score 3.6 (1 arch papers, 1 domain papers, 0 at the intersection)
  - foundation model × Predictive energy & emissions modeling: score 2.02 (0 arch papers, 3 domain papers, 0 at the intersection)

## 9. Copy-Paste LaTeX Publication Outline

```latex
\documentclass[journal]{IEEEtran}
\usepackage{amsmath,amssymb,booktabs,graphicx,algorithm,algpseudocode,hyperref}
\title{FLOWSENTRY: Attack-Aware Multimodal Forecasting with Graph Message Passing for Vehicle Energy and Emissions under False Data Injection}
\author{Author Names\thanks{Affiliations.}}
\begin{document}
\maketitle
\begin{abstract}
Energy and emissions estimates drive eco-routing, fleet electrification and carbon accounting, yet most models are fitted per vehicle type and degrade on unseen routes, weather and drivers. Recent multimodal transformer work is aimed at language and generic benchmarks, not at the trip-level energy and CO2 trace under attack. Today's crawl surfaced "Sparse Transcoder Circuit Tracing for Causal Validation and Steering of a VLA Action Expert" (Apple), which shows the multimodal transformer family moving fast. Of the 12 new papers we screened, none pairs multimodal transformers with vehicle energy \& emissions. We propose FLOWSENTRY. It couples a multimodal transformer fusing telemetry, maps and text, which aligns time series, road-graph tokens and operator notes in one attention space, with a spatio-temporal graph neural network that propagates information over a learned adjacency between sensors. A residual-consistency head flags nodes whose readings stop agreeing with their graph neighbours, so the forecaster can down-weight them online. Training mixes clean data with false data injection and spoofing / sybil perturbations drawn from an explicit threat model. The protocol uses Vehicle Energy Dataset (VED) and eVED (extended VED), compares against iTransformer, Time-Series-Library and Chronos, and reports MAE / MAPE of trip energy (kWh, L) together with detection latency (ms). If the hypothesis holds, operators get one model that forecasts and screens its own inputs. Short version: fewer silent failures. Code, attack scripts and splits will be public.
\end{abstract}
\begin{IEEEkeywords}
multimodal transformer, graph neural network, vehicle energy \& emissions, false data injection, robust forecasting, anomaly detection
\end{IEEEkeywords}

\section{Introduction}
% Motivation: Predictive energy \& emissions modeling; gap: multimodal transformer x Predictive energy \& emissions modeling under attack.
% Contributions (3 bullets): model, trust head + threat model, open benchmark protocol.
Recent work \cite{jahan2026performance,yousef2026fuel,alnuman2027sustainable,khidre2026sparse,zulfiqar2026sharp} ...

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
  \State Ingest: windowed telemetry (trip-level energy and CO2 trace) + road/feeder graph snapshot G\_t.
  \State Temporal encoder: multimodal transformer fusing telemetry, maps and text per node (aligns time series, road-graph tokens and operator notes in one attention space).
  \State Spatial mixer: spatio-temporal graph neural network (propagates information over a learned adjacency between sensors).
  \State Trust head: residual-consistency scorer s\_\omega comparing each node with its graph neighbours and its own forecast residual.
  \State Gated forecast: down-weight low-trust inputs; output multi-horizon quantiles.
  \State Adversarial curriculum: inner maximisation over false data injection, spoofing / sybil with budget \epsilon ramp.
  \State Operator report: forecast, flagged nodes, and an attribution trace per alert.
\end{algorithmic}
\end{algorithm}

\section{Experimental Setup}
% Datasets: Vehicle Energy Dataset (VED); eVED (extended VED); Open Power System Data - time series; VeReMi / VeReMi Extension
% Baselines: iTransformer; Time-Series-Library; Chronos; Graph WaveNet; DCRNN; PyTorch Geometric
% Metrics: MAE / MAPE of trip energy (kWh, L); CO2 error (g/km); zero-shot error on unseen vehicles; calibration (PICP) of prediction intervals; detection latency (ms)

\begin{table}[t]
\centering
\caption{Closest prior work vs.\ FLOWSENTRY}
\begin{tabular}{p{2.6cm}p{2.6cm}p{2.6cm}}
\toprule
Prior work & What it does & Our difference \\
\midrule
    Enhancing Smart Grid Security and Efficiency: AI, Energy Rou (2025) & This paper presents an in-depth review of cybersecurity challenges and advanced solutions  & adds graph neural network, spoofing / sybil; targets Predictive energy \& emissions modelin \\
    Recent Advances in Transformer and Large Language Models for (2026) & The rapid advancement of Transformer-based models has reshaped the landscape of uncrewed a & adds graph neural network, multimodal transformer, false data injection; targets Predictiv \\
    Deep learning for multivariate time series anomaly detection (2025) & In the field of anomaly detection in time series, remarkable advances based on deep learni & adds graph neural network, multimodal transformer, false data injection; targets Predictiv \\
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
@article{jahan2026performance,
  title = {{Performance of Lithium-ion and Sodium-ion batteries for fast charging of electric vehicles: State-of-the-art review}},
  author = {Nosrat Jahan and Yasser A. Hassan and Fares A. AlMomani and Ju Li and Khalid Abualsaud and Ahmed Khalifa and Ahmed Mohamed Massoud},
  year = {2026},
  journal = {Cleaner Materials},
  doi = {10.1016/j.clema.2026.100450},
  url = {https://doi.org/10.1016/j.clema.2026.100450}
}

@article{yousef2026fuel,
  title = {{Fuel-price dynamics and technology deployment in the UK power sector toward carbon neutrality}},
  author = {Roghayeh Yousef and David M. Reiner and Niall Mac Dowell},
  year = {2026},
  journal = {iScience},
  doi = {10.1016/j.isci.2026.118306},
  url = {https://doi.org/10.1016/j.isci.2026.118306}
}

@article{alnuman2027sustainable,
  title = {{Sustainable energy management of renewable resources integration using temporal evolution Network-Learning in smart grids}},
  author = {H. Alnuman and A. Fathy and K. Kaâniche and Ahmed Alshahir and Shahr A. Alshahr and Ghulam Abbas and Amr H. Yousef and E. Touti},
  year = {2027},
  journal = {Ain Shams Engineering Journal},
  doi = {10.1016/j.asej.2026.104529},
  url = {https://www.semanticscholar.org/paper/9f433ded363d6722d8fa278cfc1b8f8a5276b491}
}

@article{khidre2026sparse,
  title = {{Sparse Transcoder Circuit Tracing for Causal Validation and Steering of a VLA Action Expert}},
  author = {Ahmed Khidre and Junyi Li and Sai Kavya Marthala and Marquise Rosier and Edric Castel Hao},
  year = {2026},
  journal = {Zenodo (CERN European Organization for Nuclear Research)},
  doi = {10.5281/zenodo.24623549},
  url = {https://doi.org/10.5281/zenodo.24623549}
}

@article{zulfiqar2026sharp,
  title = {{Sharp‐Interface NbO x /HfO 2 Bilayer Memristor Enabling Multilevel States and Synaptic Plasticity for Neuromorphic Computing}},
  author = {Muhammad Wajid Zulfiqar and Rimsha Zulfiqar and Sobia Nisar and Rana Faryad Ali and Abdul Rehman and Muneeb Ahmad and Muhammad Rabeel and Hammad Ghazanfar and Jaehyun Park and Honggyun Kim and Ali Alsalme and Ghulam Dastgeer and others},
  year = {2026},
  journal = {Advanced Functional Materials},
  doi = {10.1002/adfm.79872},
  url = {https://doi.org/10.1002/adfm.79872}
}

@article{ahmad2027digital,
  title = {{Digital twin and 5G NR V2X enabled vehicular fog computing framework for delay-sensitive distributed applications}},
  author = {Ayaz Ahmad and Wilayat Khan},
  year = {2027},
  journal = {Computers \& electrical engineering},
  doi = {10.1016/j.compeleceng.2026.111695},
  url = {https://www.semanticscholar.org/paper/a9b10e9c3f9746ece4fde8618ac6616913cdcec6}
}

@article{ho2026optimizing,
  title = {{Optimizing Flexible Complex Systems With Coupled and Co‐Evolving Subsystems Under Operational Uncertainties}},
  author = {Koki Ho and Masafumi Isaji and Malav Patel and Kayla Garoust},
  year = {2026},
  journal = {Systems Engineering},
  doi = {10.1002/sys.70099},
  url = {https://doi.org/10.1002/sys.70099}
}

@article{yoshida2026expressiveness,
  title = {{Expressiveness, Separation and Complexity Analyses on Multiparty Session Types: Invited Presentation at the Combined 33rd International Workshop on Expressiveness in Concurrency and 23rd Workshop on Structural Operational Semantics}},
  author = {Nobuko Yoshida},
  year = {2026},
  journal = {Electronic Proceedings in Theoretical Computer Science},
  doi = {10.4204/eptcs.458.1},
  url = {https://doi.org/10.4204/eptcs.458.1}
}

@article{eriksson2026year,
  title = {{A 10-year breast cancer risk model based on image-data mediates modifiable risk factors of breast cancer}},
  author = {Mikael Eriksson and Kamila Czene and Per Hall and Antonis C. Antoniou},
  year = {2026},
  journal = {npj Breast Cancer},
  doi = {10.1038/s41523-026-01083-z},
  url = {https://doi.org/10.1038/s41523-026-01083-z}
}

@article{wang2026dielectric,
  title = {{DIELECTRIC PROPERTY MEASUREMENT OF VITRIFICATION SOLUTIONS TO IMPROVE ELECTROMAGNETIC REWARMING FOR CRYOPRESERVATION}},
  author = {Wenzhao Wang and Tianpu Li and Zihan Diao and Hailey J. Sato and Chinmayee Kuntulu and Taiyi Feng and Xiao Ma and Ruidong Ma and Shen Ren and Zhiquan Shu and Dayong Gao},
  year = {2026},
  journal = {Cryobiology},
  doi = {10.1016/j.cryobiol.2026.105834},
  url = {https://doi.org/10.1016/j.cryobiol.2026.105834}
}

@article{powellpalm2026building,
  title = {{BUILDING AN AI-DRIVEN DISCOVERY ENGINE FOR CRYOBIOLOGY}},
  author = {Matthew J. Powell-Palm and Markus J. Buehler and Jonathan L. Belof and Christopher Austin and Sebastian Eriksson Giwa and Adam Z. Higgins},
  year = {2026},
  journal = {Cryobiology},
  doi = {10.1016/j.cryobiol.2026.105731},
  url = {https://doi.org/10.1016/j.cryobiol.2026.105731}
}

@article{moon2026surface,
  title = {{Surface Modification of Zn Anodes by Phosphoric Acid Etching for Stable Zn Plating/Stripping in Aqueous Electrolytes}},
  author = {Chaerin Moon and Oh‐Hyun Kwon and 원종호 and Jihyeon Kang and Hojong Eom and Doehyeob Yoo and Inho Nam},
  year = {2026},
  journal = {Korean Journal of Chemical Engineering},
  doi = {10.1007/s11814-026-00895-w},
  url = {https://doi.org/10.1007/s11814-026-00895-w}
}

@article{ishfaq2025enhancing,
  title = {{Enhancing Smart Grid Security and Efficiency: AI, Energy Routing, and T\&D Innovations (A Review)}},
  author = {Hassam Ishfaq and Sania Kanwal and Sadeed Anwar and Mubarak Abdussalam and Waqas Amin},
  year = {2025},
  journal = {Energies},
  doi = {10.3390/en18174747},
  url = {https://doi.org/10.3390/en18174747}
}

@article{kheddar2026recent,
  title = {{Recent Advances in Transformer and Large Language Models for UAV Applications}},
  author = {Hamza Kheddar and Yassine Habchi and Mohamed Chahine Ghanem and Mustapha Hemis and Dusit Tao Niyato},
  year = {2026},
  journal = {ACM Computing Surveys},
  doi = {10.1145/3828658},
  url = {https://doi.org/10.1145/3828658}
}

@article{yahya2025deep,
  title = {{Deep learning for multivariate time series anomaly detection: an evaluation of reconstruction-based methods}},
  author = {Mohammed A. Yahya and Antonio R. Moya and Sebastián Ventura},
  year = {2025},
  journal = {Artificial Intelligence Review},
  doi = {10.1007/s10462-025-11401-9},
  url = {https://doi.org/10.1007/s10462-025-11401-9}
}
```

---
Machine-readable handoff: [`state/latest_plan.json`](https://raw.githubusercontent.com/faysalchowdhoury/scholar-radar/main/state/latest_plan.json). Figures/tables → `scholar-viz`; prose refinement → `scholar-humanize`.
