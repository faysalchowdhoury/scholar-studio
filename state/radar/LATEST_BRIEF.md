# Scholar Radar Daily Brief: 2026-12-06

> 9 new works screened (openalex: 90, arxiv: 200, semantic_scholar: 100, crossref: 50, rss: 14). Profile: *ML for Smart & Sustainable Transportation and Grid-Interactive Cyber-Physical Systems*. Gap selected: **state space model × EV charging-load forecasting & grid resilience** (gap score 2.924).

## 1. Working Title & Target Venues

**SAFEFLOW: Attack-Aware State-Space Forecasting with Graph Message Passing for EV Charging Load under False Data Injection**

Target venues: IEEE Transactions on Smart Grid, IEEE T-ITS, Applied Energy, Nature Energy, IEEE S&P, ACM CCS

## 2. Structured Abstract Draft

- **Background.** Public charging demand is bursty, spatially coupled through the road network, and increasingly sets the peak on distribution feeders. Operators need multi-horizon forecasts that stay usable when telemetry is missing or manipulated.
- **Gap.** Recent state space model work is aimed at language and generic benchmarks, not at the station-level charging demand under attack. Today's crawl surfaced "AsMamba: An importance-aware state-space model for class-imbalanced rocky desertification segmentation in remo", which shows the state space model family moving fast. Of the nine new papers we screened, none pairs state space models with EV charging load.
- **Method.** We propose SAFEFLOW. It couples a selective state-space (Mamba-style) encoder, which scans long histories in linear time with input-dependent state transitions, with a spatio-temporal graph neural network that propagates information over a learned adjacency between sensors. A residual-consistency head flags nodes whose readings stop agreeing with their graph neighbours, so the forecaster can down-weight them online. Training mixes clean data with false data injection and spoofing / sybil perturbations drawn from an explicit threat model.
- **Evaluation.** The protocol uses ACN-Data (Caltech Adaptive Charging Network) and UrbanEV (Shenzhen, 1,682 stations), compares against Mamba, S4 and PatchTST, and reports MAE / RMSE / MAPE at 15-min, 1-h, 24-h horizons together with detection latency (ms).
- **Contribution.** If the hypothesis holds, operators get one model that forecasts and screens its own inputs. Short version: fewer silent failures. Code, attack scripts and splits will be public.

**Full paragraph:**

Public charging demand is bursty, spatially coupled through the road network, and increasingly sets the peak on distribution feeders. Operators need multi-horizon forecasts that stay usable when telemetry is missing or manipulated. Recent state space model work is aimed at language and generic benchmarks, not at the station-level charging demand under attack. Today's crawl surfaced "AsMamba: An importance-aware state-space model for class-imbalanced rocky desertification segmentation in remo", which shows the state space model family moving fast. Of the nine new papers we screened, none pairs state space models with EV charging load. We propose SAFEFLOW. It couples a selective state-space (Mamba-style) encoder, which scans long histories in linear time with input-dependent state transitions, with a spatio-temporal graph neural network that propagates information over a learned adjacency between sensors. A residual-consistency head flags nodes whose readings stop agreeing with their graph neighbours, so the forecaster can down-weight them online. Training mixes clean data with false data injection and spoofing / sybil perturbations drawn from an explicit threat model. The protocol uses ACN-Data (Caltech Adaptive Charging Network) and UrbanEV (Shenzhen, 1,682 stations), compares against Mamba, S4 and PatchTST, and reports MAE / RMSE / MAPE at 15-min, 1-h, 24-h horizons together with detection latency (ms). If the hypothesis holds, operators get one model that forecasts and screens its own inputs. Short version: fewer silent failures. Code, attack scripts and splits will be public.

*Keywords:* state space model, graph neural network, EV charging load, false data injection, robust forecasting, anomaly detection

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
2. Temporal encoder: selective state-space (Mamba-style) encoder per node (scans long histories in linear time with input-dependent state transitions).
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

Reverse-literature check (live, query: `state space model graph neural network EV charging load false data injection robust forecasting anomaly detection`, 15 candidates). Minimum novelty distance: **0.953** → clear.

| # | Closest Prior Work | What It Does | Stated Gap | Our Proposed Method | Novelty Distance |
|---|---|---|---|---|---|
| 1 | [AI-Driven Framework for Secure and Efficient Load Management in Multi-Station EV Charging ](https://doi.org/10.3390/wevj16070370) (2025) | This research introduces a comprehensive AI-driven framework for secure and efficient load management in multi-station electric vehicle (EV) charging networks, responding to the increasing demand and operational difficu… | No stated limitation; method uses federated learning, graph neural network, reinforcement learning | adds state space model, false data injection, spoofing / sybil; joint SSM+STGNN forecasting with an online trust head trained against an explicit threat model | 0.953 |
| 2 | [GraphContrast IoT for self supervised graph based anomaly detection in multivariate indust](https://doi.org/10.1007/s10791-026-10794-7) (2026) | To ensure reliability and safety in industrial and cyber-physical systems, anomaly detection in multivariate IoT sensor data is essential | No stated limitation; method uses graph neural network, transformer | adds state space model, false data injection, spoofing / sybil; joint SSM+STGNN forecasting with an online trust head trained against an explicit threat model | 0.953 |
| 3 | [STAG-GuardNet: UAV-Assisted Spatio-Temporal Attack Graph Learning for Secure IoT Communica](https://doi.org/10.3390/s26185898) (2026) | Smart electric vehicle (EV) charging infrastructures are evolving into large-scale cyber-physical Internet of Things (IoT) systems that depend on distributed communication, real-time sensing, and spatially coordinated c… | No stated limitation; method uses a conventional pipeline | adds graph neural network, state space model, false data injection; joint SSM+STGNN forecasting with an online trust head trained against an explicit threat model | 0.955 |

## 6. Datasets, Baselines, Metrics & Ablation Matrix

**Open datasets / simulators**

- [ACN-Data (Caltech Adaptive Charging Network)](https://ev.caltech.edu/dataset): session-level charging records
- [UrbanEV (Shenzhen, 1,682 stations)](https://github.com/IntelligentSystemsLab/UrbanEV): city-scale occupancy/volume time series
- [Open Power System Data - time series](https://data.open-power-system-data.org/time_series/): system load & renewables for grid coupling
- [pandapower (feeder simulation)](https://github.com/e2nIEE/pandapower): distribution-grid impact studies
- [VeReMi / VeReMi Extension](https://veremi-dataset.github.io/): V2X misbehavior (position/speed falsification, Sybil, DoS)

**Open-source baselines**

- [Mamba](https://github.com/state-spaces/mamba)
- [S4](https://github.com/state-spaces/s4)
- [PatchTST](https://github.com/yuqinie98/PatchTST)
- [iTransformer](https://github.com/thuml/iTransformer)
- [Graph WaveNet](https://github.com/nnzhan/Graph-WaveNet)
- [DCRNN](https://github.com/liyaguang/DCRNN)

**Metrics:** MAE / RMSE / MAPE at 15-min, 1-h, 24-h horizons; CRPS for probabilistic forecasts; peak-hour error; feeder overload hours avoided (simulated); detection latency (ms)

| Variant | Temporal encoder | Spatial mixer | Trust head | Adversarial curriculum |
|---|---|---|---|---|
| Full model | ✓ | ✓ | ✓ | ✓ |
| - trust head | ✓ | ✓ | ✗ | ✓ |
| - adversarial curriculum | ✓ | ✓ | ✓ | ✗ |
| - STGNN spatial mixer | ✓ | ✗ | ✓ | ✓ |
| SSM → Transformer encoder | ✗ | ✓ | ✓ | ✓ |

## 7. Today's Top Crawled Papers & Lab Releases

| # | Title | Authors & Lab/University | DOI / arXiv / Blog URL | Code | Why It Matters |
|---|---|---|---|---|---|
| 1 | Price-Based Carbon Policy with Energy Storage | Afzal S. Siddiqui, Ramteen Sioshansi (Carnegie Mellon University) | [doi:10.1177/01956574261473491](https://doi.org/10.1177/01956574261473491) | – | From carnegie mellon university; touches predictive energy & emissions modeling (score 0.55). |
| 2 | The frequency of extreme events determines the value of grid integration: A welfare framework for transmission investmen | Juan Ramon L. Senga, Christopher R. Knittel (MIT) | [doi:10.1016/j.apenergy.2026.129391](https://doi.org/10.1016/j.apenergy.2026.129391) | – | From mit; touches ev charging-load forecasting & grid resilience (score 0.46). |
| 3 | Role of Side Chain Chemistry in Charge Transport and Stability of Molecularly-Doped Conjugated Polymers | Sung‐Joo Kwon, Qianqian Zhang, Rajiv Giridharagopal et al. (University of Washington) | [doi:10.1021/acs.chemmater.6c02079](https://doi.org/10.1021/acs.chemmater.6c02079) | – | From university of washington; touches smart & sustainable transportation (score 0.42). |
| 4 | Ligand‐Modified ZIF Enables Interstitial Engineering for Core‐to‐Interface Electronic Modulation in Lithium–Sulfur Batte | Byeong Jin Kim, Seongwook Chae, J.K. Kim et al. (Georgia Tech) | [doi:10.1002/adfm.80123](https://doi.org/10.1002/adfm.80123) | – | From georgia tech; touches predictive energy & emissions modeling (score 0.41). |
| 5 | Causality-aware active defense strategy against FDIAs in smart grids | Zhi-Xun Zhang, Jian-Quan Lu, Jian-Qiang Hu et al. | [doi:10.1016/j.apenergy.2026.129328](https://www.semanticscholar.org/paper/b52cd742c7c906e8b7fe37508e5ca3b7c707ded3) | – | Touches ev charging-load forecasting & grid resilience (score 0.40). |
| 6 | Whose Taste Is It Anyway? How Visual Preference Models Represent Individuals | Selin Dursun, Mian Irtiza Aftab, Safi Ullah et al. (MIT) | [doi:10.48550/arxiv.2612.05377](https://arxiv.org/abs/2612.05377) | – | From mit (score 0.38). |
| 7 | Federated learning in fetal ultrasound: achieving collaborative and privacy‐preserving artificial intelligence | Aris T. Papageorghiou, Julia Alison Noble (University of Oxford) | [doi:10.1002/uog.70377](https://doi.org/10.1002/uog.70377) | – | From university of oxford; uses federated learning (score 0.33). |
| 8 | Hybrid thermal management strategies for high-power batteries: A review on liquid cooling and phase change material inte | Ning Yang, Yan Zhang, Pengyang Wang et al. (University of Oxford) | [doi:10.1016/j.applthermaleng.2026.134257](https://doi.org/10.1016/j.applthermaleng.2026.134257) | – | From university of oxford (score 0.31). |
| 9 | AsMamba: An importance-aware state-space model for class-imbalanced rocky desertification segmentation in remote sensing | Sheng-Li Du, Jia-Le Zhou, Dong-Dong Wang et al. | [doi:10.1016/j.cageo.2026.106320](https://www.semanticscholar.org/paper/12ba5e9ec972ff45e848920dde1931d180eae498) | – | Uses state space model (score 0.29). |

## 8. Trend Radar

- **Emerging keyphrases:** integration, strategy, batteries, learning, achieving, welfare, carbon, charge, chemistry, energy, systems, electronic
- **Architectures today:** federated learning (1), state space model (1)
- **Threat models today:** –
- **Datasets mentioned:** –
- **Cluster** (3 papers): carbon, energy, systems, behavior, design
- **Cluster** (2 papers): charge, chemistry, electronic, doped, oxidation
- **Cluster** (2 papers): differences, identical
- **Ranked cross-domain gaps:**
  - state space model × EV charging-load forecasting & grid resilience: score 2.924 (1 arch papers, 2 domain papers, 0 at the intersection)
  - state space model × Predictive energy & emissions modeling: score 2.924 (1 arch papers, 2 domain papers, 0 at the intersection)
  - state space model × Smart & sustainable transportation: score 2.8 (1 arch papers, 1 domain papers, 0 at the intersection)
  - state space model × V2X / cyber-physical security: score 2.5 (1 arch papers, 0 domain papers, 0 at the intersection)
  - foundation model × EV charging-load forecasting & grid resilience: score 1.924 (0 arch papers, 2 domain papers, 0 at the intersection)

## 9. Copy-Paste LaTeX Publication Outline

```latex
\documentclass[journal]{IEEEtran}
\usepackage{amsmath,amssymb,booktabs,graphicx,algorithm,algpseudocode,hyperref}
\title{SAFEFLOW: Attack-Aware State-Space Forecasting with Graph Message Passing for EV Charging Load under False Data Injection}
\author{Author Names\thanks{Affiliations.}}
\begin{document}
\maketitle
\begin{abstract}
Public charging demand is bursty, spatially coupled through the road network, and increasingly sets the peak on distribution feeders. Operators need multi-horizon forecasts that stay usable when telemetry is missing or manipulated. Recent state space model work is aimed at language and generic benchmarks, not at the station-level charging demand under attack. Today's crawl surfaced "AsMamba: An importance-aware state-space model for class-imbalanced rocky desertification segmentation in remo", which shows the state space model family moving fast. Of the nine new papers we screened, none pairs state space models with EV charging load. We propose SAFEFLOW. It couples a selective state-space (Mamba-style) encoder, which scans long histories in linear time with input-dependent state transitions, with a spatio-temporal graph neural network that propagates information over a learned adjacency between sensors. A residual-consistency head flags nodes whose readings stop agreeing with their graph neighbours, so the forecaster can down-weight them online. Training mixes clean data with false data injection and spoofing / sybil perturbations drawn from an explicit threat model. The protocol uses ACN-Data (Caltech Adaptive Charging Network) and UrbanEV (Shenzhen, 1,682 stations), compares against Mamba, S4 and PatchTST, and reports MAE / RMSE / MAPE at 15-min, 1-h, 24-h horizons together with detection latency (ms). If the hypothesis holds, operators get one model that forecasts and screens its own inputs. Short version: fewer silent failures. Code, attack scripts and splits will be public.
\end{abstract}
\begin{IEEEkeywords}
state space model, graph neural network, EV charging load, false data injection, robust forecasting, anomaly detection
\end{IEEEkeywords}

\section{Introduction}
% Motivation: EV charging-load forecasting \& grid resilience; gap: state space model x EV charging-load forecasting \& grid resilience under attack.
% Contributions (3 bullets): model, trust head + threat model, open benchmark protocol.
Recent work \cite{siddiqui2026price,senga2026frequency,kwon2026role,kim2026ligand,zhang2027causality} ...

\section{Related Work}
\subsection{State Space Model for Forecasting}
\subsection{Attacks and Defenses in V2X / cyber-physical security}

\section{Problem Formulation}
\begin{align}
  G_t = (\mathcal{V}, \mathcal{E}_t, \mathbf{A}_t)\ \text{dynamic graph of } N=|\mathcal{V}| \text{ nodes (stations / vehicles / sensors)} \\
  \mathbf{X}_{t-L+1:t} \in \mathbb{R}^{N \times L \times F}\ \text{observed history},\ \mathbf{Y}_{t+1:t+H} \in \mathbb{R}^{N \times H}\ \text{targets} \\
  \tilde{\mathbf{X}} = \mathbf{X} + \boldsymbol{\delta},\ \|\boldsymbol{\delta}\|_{p} \le \epsilon,\ \boldsymbol{\delta} \in \Delta_{\text{threat}}\ \text{(adversarial manipulation)} \\
  f_\theta = h_\phi \circ g_\psi\ \text{with temporal encoder } g_\psi \text{ and graph mixer } h_\phi;\ s_\omega(\tilde{\mathbf{X}}) \in [0,1]^N\ \text{trust scores} \\
  \min_\theta \ \mathbb{E}_{(\mathbf{X},\mathbf{Y})}\Big[\max_{\boldsymbol{\delta}\in\Delta}\ \ell\big(f_\theta(\tilde{\mathbf{X}} \odot s_\omega),\mathbf{Y}\big)\Big] + \lambda\, \mathcal{L}_{\text{detect}}(s_\omega) \\
\end{align}

\section{Method: SAFEFLOW}
\begin{algorithm}[t]
\caption{SAFEFLOW training loop}
\begin{algorithmic}[1]
  \State Ingest: windowed telemetry (station-level charging demand) + road/feeder graph snapshot G\_t.
  \State Temporal encoder: selective state-space (Mamba-style) encoder per node (scans long histories in linear time with input-dependent state transitions).
  \State Spatial mixer: spatio-temporal graph neural network (propagates information over a learned adjacency between sensors).
  \State Trust head: residual-consistency scorer s\_\omega comparing each node with its graph neighbours and its own forecast residual.
  \State Gated forecast: down-weight low-trust inputs; output multi-horizon quantiles.
  \State Adversarial curriculum: inner maximisation over false data injection, spoofing / sybil with budget \epsilon ramp.
  \State Operator report: forecast, flagged nodes, and an attribution trace per alert.
\end{algorithmic}
\end{algorithm}

\section{Experimental Setup}
% Datasets: ACN-Data (Caltech Adaptive Charging Network); UrbanEV (Shenzhen, 1,682 stations); Open Power System Data - time series; pandapower (feeder simulation); VeReMi / VeReMi Extension
% Baselines: Mamba; S4; PatchTST; iTransformer; Graph WaveNet; DCRNN
% Metrics: MAE / RMSE / MAPE at 15-min, 1-h, 24-h horizons; CRPS for probabilistic forecasts; peak-hour error; feeder overload hours avoided (simulated); detection latency (ms)

\begin{table}[t]
\centering
\caption{Closest prior work vs.\ SAFEFLOW}
\begin{tabular}{p{2.6cm}p{2.6cm}p{2.6cm}}
\toprule
Prior work & What it does & Our difference \\
\midrule
    AI-Driven Framework for Secure and Efficient Load Management (2025) & This research introduces a comprehensive AI-driven framework for secure and efficient load & adds state space model, false data injection, spoofing / sybil; joint SSM+STGNN forecastin \\
    GraphContrast IoT for self supervised graph based anomaly de (2026) & To ensure reliability and safety in industrial and cyber-physical systems, anomaly detecti & adds state space model, false data injection, spoofing / sybil; joint SSM+STGNN forecastin \\
    STAG-GuardNet: UAV-Assisted Spatio-Temporal Attack Graph Lea (2026) & Smart electric vehicle (EV) charging infrastructures are evolving into large-scale cyber-p & adds graph neural network, state space model, false data injection; joint SSM+STGNN foreca \\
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
@article{siddiqui2026price,
  title = {{Price-Based Carbon Policy with Energy Storage}},
  author = {Afzal S. Siddiqui and Ramteen Sioshansi},
  year = {2026},
  journal = {The Energy Journal},
  doi = {10.1177/01956574261473491},
  url = {https://doi.org/10.1177/01956574261473491}
}

@article{senga2026frequency,
  title = {{The frequency of extreme events determines the value of grid integration: A welfare framework for transmission investment under climate uncertainty}},
  author = {Juan Ramon L. Senga and Christopher R. Knittel},
  year = {2026},
  journal = {Applied Energy},
  doi = {10.1016/j.apenergy.2026.129391},
  url = {https://doi.org/10.1016/j.apenergy.2026.129391}
}

@article{kwon2026role,
  title = {{Role of Side Chain Chemistry in Charge Transport and Stability of Molecularly-Doped Conjugated Polymers}},
  author = {Sung‐Joo Kwon and Qianqian Zhang and Rajiv Giridharagopal and V. Mahdikhah and Yusen Pei and Justin Neu and Seth R. Jackson and Connor G. Bischak and Wei You and Franky F. So and Harald Ade and David S. Ginger},
  year = {2026},
  journal = {Chemistry of Materials},
  doi = {10.1021/acs.chemmater.6c02079},
  url = {https://doi.org/10.1021/acs.chemmater.6c02079}
}

@article{kim2026ligand,
  title = {{Ligand‐Modified ZIF Enables Interstitial Engineering for Core‐to‐Interface Electronic Modulation in Lithium–Sulfur Batteries}},
  author = {Byeong Jin Kim and Seongwook Chae and J.K. Kim and Se Yeong Jung and Jae Bin Park and Taekyun Kwon and 임동혁 and Shin Hwan Park and Junyoung Heo and Jun‐Woo Park and Seung Geol Lee and Jin Hong Lee},
  year = {2026},
  journal = {Advanced Functional Materials},
  doi = {10.1002/adfm.80123},
  url = {https://doi.org/10.1002/adfm.80123}
}

@article{zhang2027causality,
  title = {{Causality-aware active defense strategy against FDIAs in smart grids}},
  author = {Zhi-Xun Zhang and Jian-Quan Lu and Jian-Qiang Hu and J. Guerrero},
  year = {2027},
  journal = {Applied Energy},
  doi = {10.1016/j.apenergy.2026.129328},
  url = {https://www.semanticscholar.org/paper/b52cd742c7c906e8b7fe37508e5ca3b7c707ded3}
}

@misc{dursun2026whose,
  title = {{Whose Taste Is It Anyway? How Visual Preference Models Represent Individuals}},
  author = {Selin Dursun and Mian Irtiza Aftab and Safi Ullah and Dünya Baradari and Pattie Maes},
  year = {2026},
  eprint = {2612.05377},
  archivePrefix = {arXiv},
  howpublished = {arXiv},
  doi = {10.48550/arxiv.2612.05377},
  url = {https://arxiv.org/abs/2612.05377}
}

@article{papageorghiou2026federated,
  title = {{Federated learning in fetal ultrasound: achieving collaborative and privacy‐preserving artificial intelligence}},
  author = {Aris T. Papageorghiou and Julia Alison Noble},
  year = {2026},
  journal = {Ultrasound in Obstetrics and Gynecology},
  doi = {10.1002/uog.70377},
  url = {https://doi.org/10.1002/uog.70377}
}

@article{yang2026hybrid,
  title = {{Hybrid thermal management strategies for high-power batteries: A review on liquid cooling and phase change material integration}},
  author = {Ning Yang and Yan Zhang and Pengyang Wang and Bowen Wang and Zhiming Bao and Yuhang Zhang and Yaoxuan Shang and Binjian Nie and Kui Jiao and Lei Xing},
  year = {2026},
  journal = {Applied Thermal Engineering},
  doi = {10.1016/j.applthermaleng.2026.134257},
  url = {https://doi.org/10.1016/j.applthermaleng.2026.134257}
}

@article{du2027asmamba,
  title = {{AsMamba: An importance-aware state-space model for class-imbalanced rocky desertification segmentation in remote sensing imagery}},
  author = {Sheng-Li Du and Jia-Le Zhou and Dong-Dong Wang and Ge Qiu and Yue Xiao},
  year = {2027},
  journal = {Computers \&amp; Geosciences},
  doi = {10.1016/j.cageo.2026.106320},
  url = {https://www.semanticscholar.org/paper/12ba5e9ec972ff45e848920dde1931d180eae498}
}

@article{hossen2025driven,
  title = {{AI-Driven Framework for Secure and Efficient Load Management in Multi-Station EV Charging Networks}},
  author = {Md Sabbir Hossen and Md Tanjil Sarker and Marran Al Qwaid and Gobbi Ramasamy and Ngu Eng Eng},
  year = {2025},
  journal = {World Electric Vehicle Journal},
  doi = {10.3390/wevj16070370},
  url = {https://doi.org/10.3390/wevj16070370}
}

@article{sarlana2026graphcontrast,
  title = {{GraphContrast IoT for self supervised graph based anomaly detection in multivariate industrial IoT sensor networks}},
  author = {Sandhya Rani Sarlana and M. V. Vijaya Saradhi and N. Murali Krishna and Ch. Bhavani and Katta Nagaraju and Kiran Kumar Reddy Penubaka},
  year = {2026},
  journal = {Discover Computing},
  doi = {10.1007/s10791-026-10794-7},
  url = {https://doi.org/10.1007/s10791-026-10794-7}
}

@article{alshdadi2026stag,
  title = {{STAG-GuardNet: UAV-Assisted Spatio-Temporal Attack Graph Learning for Secure IoT Communication in Smart EV Charging Networks}},
  author = {Abdulrahman A. Alshdadi},
  year = {2026},
  journal = {Sensors},
  doi = {10.3390/s26185898},
  url = {https://doi.org/10.3390/s26185898}
}
```

---
Machine-readable handoff: [`state/latest_plan.json`](https://raw.githubusercontent.com/faysalchowdhoury/scholar-radar/main/state/latest_plan.json). Figures/tables → `scholar-viz`; prose refinement → `scholar-humanize`.
