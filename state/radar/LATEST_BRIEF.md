# Scholar Radar Daily Brief: 2026-12-13

> 26 new works screened (openalex: 86, arxiv: 200, semantic_scholar: 100, crossref: 50, rss: 15). Profile: *ML for Smart & Sustainable Transportation and Grid-Interactive Cyber-Physical Systems*. Gap selected: **large language model × Predictive energy & emissions modeling** (gap score 4.035).

## 1. Working Title & Target Venues

**ECOSCAN: Attack-Aware LLM-Conditioned Forecasting with Agentic Triage for Vehicle Energy and Emissions under False Data Injection**

Target venues: Applied Energy, IEEE T-ITS, Transportation Research Part D, NeurIPS (Datasets & Benchmarks), IEEE S&P, ACM CCS

## 2. Structured Abstract Draft

- **Background.** Energy and emissions estimates drive eco-routing, fleet electrification and carbon accounting, yet most models are fitted per vehicle type and degrade on unseen routes, weather and drivers.
- **Gap.** Recent large language model work is aimed at language and generic benchmarks, not at the trip-level energy and CO2 trace under attack. Today's crawl surfaced "Mechanistic Interpretability of Antibody Language Models Using SAEs" (MIT), which shows the large language model family moving fast. Of the 26 new papers we screened, none pairs large language models with vehicle energy & emissions.
- **Method.** We propose ECOSCAN. It couples an LLM-conditioned forecaster, which conditions numeric forecasts on retrieved event descriptions, with a tool-using LLM agent for operator triage that calls forecasting and detection tools, then explains its decision trace to an operator. A residual-consistency head flags nodes whose readings stop agreeing with their graph neighbours, so the forecaster can down-weight them online. Training mixes clean data with false data injection and spoofing / sybil perturbations drawn from an explicit threat model.
- **Evaluation.** The protocol uses Vehicle Energy Dataset (VED) and eVED (extended VED), compares against Time-Series-Library and Chronos, and reports MAE / MAPE of trip energy (kWh, L) together with detection latency (ms).
- **Contribution.** If the hypothesis holds, operators get one model that forecasts and screens its own inputs. Short version: fewer silent failures. Code, attack scripts and splits will be public.

**Full paragraph:**

Energy and emissions estimates drive eco-routing, fleet electrification and carbon accounting, yet most models are fitted per vehicle type and degrade on unseen routes, weather and drivers. Recent large language model work is aimed at language and generic benchmarks, not at the trip-level energy and CO2 trace under attack. Today's crawl surfaced "Mechanistic Interpretability of Antibody Language Models Using SAEs" (MIT), which shows the large language model family moving fast. Of the 26 new papers we screened, none pairs large language models with vehicle energy & emissions. We propose ECOSCAN. It couples an LLM-conditioned forecaster, which conditions numeric forecasts on retrieved event descriptions, with a tool-using LLM agent for operator triage that calls forecasting and detection tools, then explains its decision trace to an operator. A residual-consistency head flags nodes whose readings stop agreeing with their graph neighbours, so the forecaster can down-weight them online. Training mixes clean data with false data injection and spoofing / sybil perturbations drawn from an explicit threat model. The protocol uses Vehicle Energy Dataset (VED) and eVED (extended VED), compares against Time-Series-Library and Chronos, and reports MAE / MAPE of trip energy (kWh, L) together with detection latency (ms). If the hypothesis holds, operators get one model that forecasts and screens its own inputs. Short version: fewer silent failures. Code, attack scripts and splits will be public.

*Keywords:* large language model, llm agent, vehicle energy & emissions, false data injection, robust forecasting, anomaly detection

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
2. Temporal encoder: LLM-conditioned forecaster per node (conditions numeric forecasts on retrieved event descriptions).
3. Spatial mixer: tool-using LLM agent for operator triage (calls forecasting and detection tools, then explains its decision trace to an operator).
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

Reverse-literature check (live, query: `large language model llm agent vehicle energy & emissions false data injection robust forecasting anomaly detection`, 15 candidates). Minimum novelty distance: **0.961** → clear.

| # | Closest Prior Work | What It Does | Stated Gap | Our Proposed Method | Novelty Distance |
|---|---|---|---|---|---|
| 1 | [Anomaly Detection And Root-Cause Determination For Automotive Applications Using Deep Lear](https://research.sabanciuniv.edu/id/eprint/53593/1/10738637.pdf) (2025) | Anomaly detection in heavy-duty vehicles (HDVs) is crucial for predictive maintenanceand efficient fleet management, yet it poses considerable challenges due to thecomplex interplay between mechanical systems, diverse o… | Excessive fuel consumptionsignificantly impacts operational efficiency and regulatory compliance, whereasAPS failures frequently result in costly breakdowns and downtime. | adds false data injection, spoofing / sybil; joint LLM+Agent forecasting with an online trust head trained against an explicit threat model | 0.961 |
| 2 | [Power-Q: A Hybrid Screener-Analyst Framework Using LLM Agents for Real-Time Grid Monitorin](https://doi.org/10.1109/access.2026.3683539) (2026) | This paper presents Power-Q, a hybrid multi-agent framework that combines rule-based anomaly screening with Large Language Model (LLM)-driven analytical agents to deliver explainable, near real-time supervisory insights… | No stated limitation; method uses large language model, llm agent | adds false data injection, spoofing / sybil; targets Predictive energy & emissions modeling; joint LLM+Agent forecasting with an online trust head trained against an explicit threat model | 0.963 |
| 3 | [Ethical and governance challenges of large language models in power and energy systems: a ](https://doi.org/10.1016/j.nexus.2026.100869) (2026) | Large Language Models (LLMs) are increasingly used for forecasting, monitoring, diagnostics, predictive maintenance, and decision support in power and energy systems, yet their deployment in safety-critical infrastructu… | No stated limitation; method uses large language model, llm agent, multimodal transformer, retrieval-augmented generation | adds false data injection, spoofing / sybil; joint LLM+Agent forecasting with an online trust head trained against an explicit threat model | 0.971 |

## 6. Datasets, Baselines, Metrics & Ablation Matrix

**Open datasets / simulators**

- [Vehicle Energy Dataset (VED)](https://github.com/gsoh/VED): 383 vehicles, fuel/energy + GPS
- [eVED (extended VED)](https://github.com/zhangsl2013/eVED): map-matched VED with road attributes
- [Open Power System Data - time series](https://data.open-power-system-data.org/time_series/): grid carbon intensity proxy
- [VeReMi / VeReMi Extension](https://veremi-dataset.github.io/): V2X misbehavior (position/speed falsification, Sybil, DoS)

**Open-source baselines**

- [Time-Series-Library](https://github.com/thuml/Time-Series-Library)
- [Chronos](https://github.com/amazon-science/chronos-forecasting)
- [ART](https://github.com/Trusted-AI/adversarial-robustness-toolbox)

**Metrics:** MAE / MAPE of trip energy (kWh, L); CO2 error (g/km); zero-shot error on unseen vehicles; calibration (PICP) of prediction intervals; detection latency (ms)

| Variant | Temporal encoder | Spatial mixer | Trust head | Adversarial curriculum |
|---|---|---|---|---|
| Full model | ✓ | ✓ | ✓ | ✓ |
| - trust head | ✓ | ✓ | ✗ | ✓ |
| - adversarial curriculum | ✓ | ✓ | ✓ | ✗ |
| - Agent spatial mixer | ✓ | ✗ | ✓ | ✓ |
| LLM → Transformer encoder | ✗ | ✓ | ✓ | ✓ |

## 7. Today's Top Crawled Papers & Lab Releases

| # | Title | Authors & Lab/University | DOI / arXiv / Blog URL | Code | Why It Matters |
|---|---|---|---|---|---|
| 1 | Data center carbon emissions and water consumption in the USA and China: projections and orbital data centers as a mitig | Rishabh Jha, Rohan Jha (UC Berkeley) | [doi:10.3389/frsus.2026.1949280](https://doi.org/10.3389/frsus.2026.1949280) | – | From uc berkeley; touches predictive energy & emissions modeling (score 0.53). |
| 2 | Mechanistic Interpretability of Antibody Language Models Using SAEs | Rebonto Haque, Oliver M. Turnbull, Anisha Parsan et al. (MIT, University of Oxford) | [doi:10.1093/bioinformatics/btag923](https://doi.org/10.1093/bioinformatics/btag923) | [GitHub](https://github.com/oxpig/plm-sae) | From mit, university of oxford; uses large language model; code released (score 0.50). |
| 3 | Emotion-linked threshold geometry reveals a process-level misalignment between humans and large language models | Zhen Wu, Haotian Tan, Hao Liu et al. (Microsoft Research) | [doi:10.21203/rs.3.rs-11812030/v1](https://doi.org/10.21203/rs.3.rs-11812030/v1) | – | From microsoft research; uses large language model; touches smart & sustainable transportation (score 0.48). |
| 4 | PhysCoder: Monocular Video-to-Simulation via Agentic Algorithm Discovery | David Fox, Kevin Qinghong Lin, Raúl Santos‐Rodríguez et al. (University of Oxford) | [doi:10.48550/arxiv.2612.16566](https://arxiv.org/abs/2612.16566) | [GitHub](https://github.com/davidfox-66/PhysCoder) | From university of oxford; uses llm agent; code released (score 0.47). |
| 5 | MCK Attention: How Agents Interpret and Construct Knowledge | Davide Bragetti, Ada Anastasi, Jiya Manchanda (Anthropic) | [doi:10.5281/zenodo.25108029](https://doi.org/10.5281/zenodo.25108029) | – | From anthropic; uses transformer (score 0.45). |
| 6 | The First Irreversible Token: Exact Online Rejection for Untrusted LLMs | Leonidas Askianakis (Stanford University) | [doi:10.5281/zenodo.25080931](https://doi.org/10.5281/zenodo.25080931) | – | From stanford university; uses large language model; touches smart & sustainable transportation (score 0.45). |
| 7 | Bridging deterministic and stochastic scheduling: Learning risk-aware forecast adjustments for PV-BESS operation | Adriano Valle, D. Borello, R. Bessa | [doi:10.1016/j.apenergy.2026.128975](https://www.semanticscholar.org/paper/91ee0ca34dd17caf46a4ad5f3015d5bb31727be4) | – | Uses reinforcement learning; touches ev charging-load forecasting & grid resilience (score 0.42). |
| 8 | Localized Zincophilicity via Engineered Covalent Triazine Polymers Enables Diffusion‐Constrained Nucleation for Dendrite | Xinliang Fu, Bohao Chen, Shan Chen et al. (University of Oxford) | [doi:10.1002/adfm.80167](https://doi.org/10.1002/adfm.80167) | – | From university of oxford; touches ev charging-load forecasting & grid resilience (score 0.40). |
| 9 | HESTIA: Storage-Centric Algorithm-Hardware Co-Design for Efficient Query Processing on Homomorphically Encrypted Databas | Mayank Kabra, Harshita Gupta, Phillip Widdowson et al. (ETH Zurich) | [doi:10.48550/arxiv.2612.16627](https://arxiv.org/abs/2612.16627) | – | From eth zurich; touches predictive energy & emissions modeling (score 0.40). |
| 10 | W–P Oxoanion‐Coupled Amorphous Interphase Suppresses Chemo‐Mechanical Degradation in Ni‐Rich Cathodes | Yumin Lee, Hyuk Choi, Youngmin Kim et al. (MIT) | [doi:10.1002/adfm.80177](https://doi.org/10.1002/adfm.80177) | – | From mit; touches predictive energy & emissions modeling (score 0.40). |
| 11 | Nonlinear dynamics induced by strong radio-frequency fields in ReBCO high-temperature superconductors | Ankur Dhar, Mitchell Schneider, Emilio Alessandro Nanni et al. (Stanford University) | [doi:10.1103/tjhg-4g8x](https://doi.org/10.1103/tjhg-4g8x) | – | From stanford university; touches smart & sustainable transportation (score 0.39). |
| 12 | AI-Cyber Kill Planes: A Threat Model for AI-Cyber Threats and Vulnerabilities | Çağatay Yücel, Ioannis Agrafiotis, Nick Moffat et al. (University of Oxford) | [doi:10.1145/3873152](https://doi.org/10.1145/3873152) | – | From university of oxford; touches v2x / cyber-physical security (score 0.39). |

## 8. Trend Radar

- **Emerging keyphrases:** data, video, language, generation, learning, four, llms, question answering, agent, mechanisms, batteries, parameters
- **Architectures today:** large language model (5), reinforcement learning (2), llm agent (1), transformer (1), multimodal transformer (1)
- **Threat models today:** –
- **Datasets mentioned:** –
- **Cluster** (25 papers): data, video, language, generation, learning, four
- **Cluster** (3 papers): features
- **Stated limitations / future-work hooks:**
  - *PhysCoder: Monocular Video-to-Simulation via Agentic Algorithm Discovery*: "Hand-designed pipelines are numerically precise but fail to generalise across scenes, whereas agentic approaches can flexibly adapt to individual videos but struggle to set numerical scene values directly, limiting their"
  - *HESTIA: Storage-Centric Algorithm-Hardware Co-Design for Efficient Query Process*: "However, query processing on HE databases suffers from two key limitations."
  - *Do LLMs 'Speak' RTL? A Report on RTL Interpretation and Logic Synthesis Reasonin*: "This report addresses the lack of understanding of how LLMs reason about RTL constructs."
  - *Ethics of large-scale disease surveillance in the United States*: "The tension between public health surveillance and individual privacy has intensified dramatically with the emergence of sophisticated digital monitoring technologies, yet the USA lacks a coherent national framework for "
- **Ranked cross-domain gaps:**
  - large language model × Predictive energy & emissions modeling: score 4.035 (5 arch papers, 6 domain papers, 0 at the intersection)
  - large language model × EV charging-load forecasting & grid resilience: score 3.82 (5 arch papers, 3 domain papers, 0 at the intersection)
  - multimodal transformer × Predictive energy & emissions modeling: score 3.793 (1 arch papers, 6 domain papers, 0 at the intersection)
  - multimodal transformer × Smart & sustainable transportation: score 3.729 (1 arch papers, 5 domain papers, 0 at the intersection)
  - large language model × V2X / cyber-physical security: score 3.6 (5 arch papers, 1 domain papers, 0 at the intersection)

## 9. Copy-Paste LaTeX Publication Outline

```latex
\documentclass[journal]{IEEEtran}
\usepackage{amsmath,amssymb,booktabs,graphicx,algorithm,algpseudocode,hyperref}
\title{ECOSCAN: Attack-Aware LLM-Conditioned Forecasting with Agentic Triage for Vehicle Energy and Emissions under False Data Injection}
\author{Author Names\thanks{Affiliations.}}
\begin{document}
\maketitle
\begin{abstract}
Energy and emissions estimates drive eco-routing, fleet electrification and carbon accounting, yet most models are fitted per vehicle type and degrade on unseen routes, weather and drivers. Recent large language model work is aimed at language and generic benchmarks, not at the trip-level energy and CO2 trace under attack. Today's crawl surfaced "Mechanistic Interpretability of Antibody Language Models Using SAEs" (MIT), which shows the large language model family moving fast. Of the 26 new papers we screened, none pairs large language models with vehicle energy \& emissions. We propose ECOSCAN. It couples an LLM-conditioned forecaster, which conditions numeric forecasts on retrieved event descriptions, with a tool-using LLM agent for operator triage that calls forecasting and detection tools, then explains its decision trace to an operator. A residual-consistency head flags nodes whose readings stop agreeing with their graph neighbours, so the forecaster can down-weight them online. Training mixes clean data with false data injection and spoofing / sybil perturbations drawn from an explicit threat model. The protocol uses Vehicle Energy Dataset (VED) and eVED (extended VED), compares against Time-Series-Library and Chronos, and reports MAE / MAPE of trip energy (kWh, L) together with detection latency (ms). If the hypothesis holds, operators get one model that forecasts and screens its own inputs. Short version: fewer silent failures. Code, attack scripts and splits will be public.
\end{abstract}
\begin{IEEEkeywords}
large language model, llm agent, vehicle energy \& emissions, false data injection, robust forecasting, anomaly detection
\end{IEEEkeywords}

\section{Introduction}
% Motivation: Predictive energy \& emissions modeling; gap: large language model x Predictive energy \& emissions modeling under attack.
% Contributions (3 bullets): model, trust head + threat model, open benchmark protocol.
Recent work \cite{jha2026data,haque2026mechanistic,wu2026emotion,fox2026physcoder,bragetti2026attention} ...

\section{Related Work}
\subsection{Large Language Model for Forecasting}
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
  \State Ingest: windowed telemetry (trip-level energy and CO2 trace) + road/feeder graph snapshot G\_t.
  \State Temporal encoder: LLM-conditioned forecaster per node (conditions numeric forecasts on retrieved event descriptions).
  \State Spatial mixer: tool-using LLM agent for operator triage (calls forecasting and detection tools, then explains its decision trace to an operator).
  \State Trust head: residual-consistency scorer s\_\omega comparing each node with its graph neighbours and its own forecast residual.
  \State Gated forecast: down-weight low-trust inputs; output multi-horizon quantiles.
  \State Adversarial curriculum: inner maximisation over false data injection, spoofing / sybil with budget \epsilon ramp.
  \State Operator report: forecast, flagged nodes, and an attribution trace per alert.
\end{algorithmic}
\end{algorithm}

\section{Experimental Setup}
% Datasets: Vehicle Energy Dataset (VED); eVED (extended VED); Open Power System Data - time series; VeReMi / VeReMi Extension
% Baselines: Time-Series-Library; Chronos; ART
% Metrics: MAE / MAPE of trip energy (kWh, L); CO2 error (g/km); zero-shot error on unseen vehicles; calibration (PICP) of prediction intervals; detection latency (ms)

\begin{table}[t]
\centering
\caption{Closest prior work vs.\ ECOSCAN}
\begin{tabular}{p{2.6cm}p{2.6cm}p{2.6cm}}
\toprule
Prior work & What it does & Our difference \\
\midrule
    Anomaly Detection And Root-Cause Determination For Automotiv (2025) & Anomaly detection in heavy-duty vehicles (HDVs) is crucial for predictive maintenanceand e & adds false data injection, spoofing / sybil; joint LLM+Agent forecasting with an online tr \\
    Power-Q: A Hybrid Screener-Analyst Framework Using LLM Agent (2026) & This paper presents Power-Q, a hybrid multi-agent framework that combines rule-based anoma & adds false data injection, spoofing / sybil; targets Predictive energy \& emissions modelin \\
    Ethical and governance challenges of large language models i (2026) & Large Language Models (LLMs) are increasingly used for forecasting, monitoring, diagnostic & adds false data injection, spoofing / sybil; joint LLM+Agent forecasting with an online tr \\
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
@article{jha2026data,
  title = {{Data center carbon emissions and water consumption in the USA and China: projections and orbital data centers as a mitigation strategy}},
  author = {Rishabh Jha and Rohan Jha},
  year = {2026},
  journal = {Frontiers in Sustainability},
  doi = {10.3389/frsus.2026.1949280},
  url = {https://doi.org/10.3389/frsus.2026.1949280}
}

@article{haque2026mechanistic,
  title = {{Mechanistic Interpretability of Antibody Language Models Using SAEs}},
  author = {Rebonto Haque and Oliver M. Turnbull and Anisha Parsan and Nithin Parsan and John Jeongseok Yang and Anna L Beukenhorst and Charlotte Mary Deane},
  year = {2026},
  journal = {Bioinformatics},
  doi = {10.1093/bioinformatics/btag923},
  url = {https://doi.org/10.1093/bioinformatics/btag923}
}

@article{wu2026emotion,
  title = {{Emotion-linked threshold geometry reveals a process-level misalignment between humans and large language models}},
  author = {Zhen Wu and Haotian Tan and Hao Liu and Yiqing Dai and Shu Yang and Zijie Yu and Dimitar Peshevski and Yu Lei and Yujia Zhou and Mingqing Xiao and Ljupco Kocarev and Kai Du},
  year = {2026},
  journal = {Research Square},
  doi = {10.21203/rs.3.rs-11812030/v1},
  url = {https://doi.org/10.21203/rs.3.rs-11812030/v1}
}

@misc{fox2026physcoder,
  title = {{PhysCoder: Monocular Video-to-Simulation via Agentic Algorithm Discovery}},
  author = {David Fox and Kevin Qinghong Lin and Raúl Santos‐Rodríguez and Mauro Comi and Philip H. S. Torr and Mengyue Yang},
  year = {2026},
  eprint = {2612.16566},
  archivePrefix = {arXiv},
  howpublished = {arXiv},
  doi = {10.48550/arxiv.2612.16566},
  url = {https://arxiv.org/abs/2612.16566}
}

@article{bragetti2026attention,
  title = {{MCK Attention: How Agents Interpret and Construct Knowledge}},
  author = {Davide Bragetti and Ada Anastasi and Jiya Manchanda},
  year = {2026},
  journal = {Zenodo (CERN European Organization for Nuclear Research)},
  doi = {10.5281/zenodo.25108029},
  url = {https://doi.org/10.5281/zenodo.25108029}
}

@article{askianakis2026first,
  title = {{The First Irreversible Token: Exact Online Rejection for Untrusted LLMs}},
  author = {Leonidas Askianakis},
  year = {2026},
  journal = {Zenodo (CERN European Organization for Nuclear Research)},
  doi = {10.5281/zenodo.25080931},
  url = {https://doi.org/10.5281/zenodo.25080931}
}

@article{valle2027bridging,
  title = {{Bridging deterministic and stochastic scheduling: Learning risk-aware forecast adjustments for PV-BESS operation}},
  author = {Adriano Valle and D. Borello and R. Bessa},
  year = {2027},
  journal = {Applied Energy},
  doi = {10.1016/j.apenergy.2026.128975},
  url = {https://www.semanticscholar.org/paper/91ee0ca34dd17caf46a4ad5f3015d5bb31727be4}
}

@article{fu2026localized,
  title = {{Localized Zincophilicity via Engineered Covalent Triazine Polymers Enables Diffusion‐Constrained Nucleation for Dendrite‐Free Zinc Metal Batteries}},
  author = {Xinliang Fu and Bohao Chen and Shan Chen and Yini Zhu and Hanmei Jiang and Yingsheng Xu and Tong Zhou and Jiangbo Chen and Jiaxin Yuan and Yong Hui Zheng and Yu Wang and Zeyu Sun and others},
  year = {2026},
  journal = {Advanced Functional Materials},
  doi = {10.1002/adfm.80167},
  url = {https://doi.org/10.1002/adfm.80167}
}

@misc{kabra2026hestia,
  title = {{HESTIA: Storage-Centric Algorithm-Hardware Co-Design for Efficient Query Processing on Homomorphically Encrypted Databases}},
  author = {Mayank Kabra and Harshita Gupta and Phillip Widdowson and Eirini Tzermpou and Rakesh Nadig and Ataberk Olgun and Rakesh Kumar and Onur Mutlu},
  year = {2026},
  eprint = {2612.16627},
  archivePrefix = {arXiv},
  howpublished = {arXiv},
  doi = {10.48550/arxiv.2612.16627},
  url = {https://arxiv.org/abs/2612.16627}
}

@article{lee2026oxoanion,
  title = {{W–P Oxoanion‐Coupled Amorphous Interphase Suppresses Chemo‐Mechanical Degradation in Ni‐Rich Cathodes}},
  author = {Yumin Lee and Hyuk Choi and Youngmin Kim and Jieun Kim and Minkyung Kim and Dongsoo Lee and Junghyun Choi and Daiha Shin and Nam V. Tran and Ju Li and Shuzhou Li and Moonsu Yoon},
  year = {2026},
  journal = {Advanced Functional Materials},
  doi = {10.1002/adfm.80177},
  url = {https://doi.org/10.1002/adfm.80177}
}

@article{dhar2026nonlinear,
  title = {{Nonlinear dynamics induced by strong radio-frequency fields in ReBCO high-temperature superconductors}},
  author = {Ankur Dhar and Mitchell Schneider and Emilio Alessandro Nanni and J. Golm and Patrick Krkotić and Walter Wuensch and S. Calatroni and N. Lamas and Teresa Puig and J. Gutierrez},
  year = {2026},
  journal = {Physical Review Accelerators and Beams},
  doi = {10.1103/tjhg-4g8x},
  url = {https://doi.org/10.1103/tjhg-4g8x}
}

@article{ycel2026cyber,
  title = {{AI-Cyber Kill Planes: A Threat Model for AI-Cyber Threats and Vulnerabilities}},
  author = {Çağatay Yücel and Ioannis Agrafiotis and Nick Moffat and Ahmed M. Salman and Louise Axon and Michael H. Goldsmith and Sadie Creese},
  year = {2026},
  journal = {Digital Threats Research and Practice},
  doi = {10.1145/3873152},
  url = {https://doi.org/10.1145/3873152}
}

@misc{mumcuolu2025anomaly,
  title = {{Anomaly Detection And Root-Cause Determination For Automotive Applications Using Deep Learning And XAI Models}},
  author = {Mehmet Emin Mumcuoğlu},
  year = {2025},
  howpublished = {Sabanci University},
  url = {https://research.sabanciuniv.edu/id/eprint/53593/1/10738637.pdf}
}

@article{amjad2026power,
  title = {{Power-Q: A Hybrid Screener-Analyst Framework Using LLM Agents for Real-Time Grid Monitoring and Diagnostics}},
  author = {Furqan Amjad and Tarmo Korõtko and Argo Rosin},
  year = {2026},
  journal = {IEEE Access},
  doi = {10.1109/access.2026.3683539},
  url = {https://doi.org/10.1109/access.2026.3683539}
}

@article{sulaima2026ethical,
  title = {{Ethical and governance challenges of large language models in power and energy systems: a review and framework for responsible AI deployment}},
  author = {Mohamad Fani Sulaima and Sunny Arora and Ondřej Krejcar and Lukáš Herout and Hamidreza Namazi},
  year = {2026},
  journal = {Energy Nexus},
  doi = {10.1016/j.nexus.2026.100869},
  url = {https://doi.org/10.1016/j.nexus.2026.100869}
}
```

---
Machine-readable handoff: [`state/latest_plan.json`](https://raw.githubusercontent.com/faysalchowdhoury/scholar-radar/main/state/latest_plan.json). Figures/tables → `scholar-viz`; prose refinement → `scholar-humanize`.
