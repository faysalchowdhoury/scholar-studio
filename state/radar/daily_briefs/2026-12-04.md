# Scholar Radar Daily Brief: 2026-12-04

> 281 new works screened (openalex: 200, arxiv: 200, semantic_scholar: 100, crossref: 50, rss: 30). Profile: *ML for Smart & Sustainable Transportation and Grid-Interactive Cyber-Physical Systems*. Gap selected: **foundation model × V2X / cyber-physical security** (gap score 5.808).

## 1. Working Title & Target Venues

**TRUSTLANE: Attack-Aware Foundation-Model Forecasting with Language-Model Context for V2X Safety Messages under Network Intrusions**

Target venues: IEEE S&P, ACM CCS, NDSS, IEEE T-ITS, IEEE Transactions on Smart Grid

## 2. Structured Abstract Draft

- **Background.** Cooperative driving depends on beacons that any compromised on-board unit can falsify. Detectors trained on fixed attack catalogues miss coordinated or slowly drifting attacks, and they rarely run within the latency budget of a safety application.
- **Gap.** Recent foundation model work is aimed at language and generic benchmarks, not at the basic safety message stream under attack. Today's crawl surfaced "PhotonJEPA: Self-Supervised Learning in Low Light with Single-Photon Cameras" (MIT), which shows the foundation model family moving fast. Of the 281 new papers we screened, none pairs foundation models with V2X security.
- **Method.** We propose TRUSTLANE. It couples a pretrained time-series foundation model with lightweight adapters, which reuses a model pretrained on billions of time points and adapts it with a few thousand parameters, with an LLM-conditioned forecaster that conditions numeric forecasts on retrieved event descriptions. A residual-consistency head flags nodes whose readings stop agreeing with their graph neighbours, so the forecaster can down-weight them online. Training mixes clean data with intrusion and prompt injection / jailbreak perturbations drawn from an explicit threat model.
- **Evaluation.** The protocol uses VeReMi / VeReMi Extension and Car-Hacking Dataset (HCRL), compares against Chronos, TimesFM and Moirai (uni2ts), and reports F1 / AUROC per attack class together with CRPS for probabilistic forecasts.
- **Contribution.** If the hypothesis holds, operators get one model that forecasts and screens its own inputs. Short version: fewer silent failures. Code, attack scripts and splits will be public.

**Full paragraph:**

Cooperative driving depends on beacons that any compromised on-board unit can falsify. Detectors trained on fixed attack catalogues miss coordinated or slowly drifting attacks, and they rarely run within the latency budget of a safety application. Recent foundation model work is aimed at language and generic benchmarks, not at the basic safety message stream under attack. Today's crawl surfaced "PhotonJEPA: Self-Supervised Learning in Low Light with Single-Photon Cameras" (MIT), which shows the foundation model family moving fast. Of the 281 new papers we screened, none pairs foundation models with V2X security. We propose TRUSTLANE. It couples a pretrained time-series foundation model with lightweight adapters, which reuses a model pretrained on billions of time points and adapts it with a few thousand parameters, with an LLM-conditioned forecaster that conditions numeric forecasts on retrieved event descriptions. A residual-consistency head flags nodes whose readings stop agreeing with their graph neighbours, so the forecaster can down-weight them online. Training mixes clean data with intrusion and prompt injection / jailbreak perturbations drawn from an explicit threat model. The protocol uses VeReMi / VeReMi Extension and Car-Hacking Dataset (HCRL), compares against Chronos, TimesFM and Moirai (uni2ts), and reports F1 / AUROC per attack class together with CRPS for probabilistic forecasts. If the hypothesis holds, operators get one model that forecasts and screens its own inputs. Short version: fewer silent failures. Code, attack scripts and splits will be public.

*Keywords:* foundation model, large language model, V2X security, intrusion, robust forecasting, anomaly detection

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
2. Temporal encoder: pretrained time-series foundation model with lightweight adapters per node (reuses a model pretrained on billions of time points and adapts it with a few thousand parameters).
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

Reverse-literature check (live, query: `foundation model large language model V2X security intrusion robust forecasting anomaly detection`, 15 candidates). Minimum novelty distance: **0.967** → clear.

| # | Closest Prior Work | What It Does | Stated Gap | Our Proposed Method | Novelty Distance |
|---|---|---|---|---|---|
| 1 | [An Inline Control Architecture for Language Models in Intelligent Transportation Systems](https://arxiv.org/abs/2608.04065) (2026) | Vehicle-to-everything (V2X) systems increasingly incorporate large language models (LLMs) for semantic tasks such as message summarization, operator assistance, and decision support at roadside units and edge nodes | No stated limitation; method uses large language model | adds foundation model, prompt injection / jailbreak; joint TSFM+LLM forecasting with an online trust head trained against an explicit threat model | 0.967 |
| 2 | [A Scalable Hierarchical Intrusion Detection System for Internet of Vehicles](https://doi.org/10.1109/jiot.2025.3590966) (2025) | Due to its nature of dynamic, mobility, and wireless data transfer, the Internet of Vehicles (IoV) is susceptible to a wide range of cyber threats, including spoofing, Distributed Denial of Service (DDoS) attacks, and m… | Considering the resource limitations of Edge nodes, we employ the Boruta feature selection method to reduce data dimensionality and enhance processing efficiency. | adds foundation model, large language model, prompt injection / jailbreak; targets V2X / cyber-physical security; joint TSFM+LLM forecasting with an online trust head trained against an explicit threat model | 0.97 |
| 3 | [Ensemble Learning Framework for Anomaly Detection in Autonomous Driving Systems](https://doi.org/10.3390/s25165105) (2025) | The inherent limitations of individual AI models underscore the need for robust anomaly detection techniques for securing autonomous driving systems | The inherent limitations of individual AI models underscore the need for robust anomaly detection techniques for securing autonomous driving systems. | adds foundation model, large language model, prompt injection / jailbreak; targets V2X / cyber-physical security; joint TSFM+LLM forecasting with an online trust head trained against an explicit threat model | 0.974 |

## 6. Datasets, Baselines, Metrics & Ablation Matrix

**Open datasets / simulators**

- [VeReMi / VeReMi Extension](https://veremi-dataset.github.io/): V2X misbehavior (position/speed falsification, Sybil, DoS)
- [Car-Hacking Dataset (HCRL)](https://ocslab.hksecurity.net/Datasets/car-hacking-dataset): in-vehicle CAN intrusion
- [F2MD framework](https://github.com/josephkamel/F2MD): misbehavior-detection simulation on Veins/SUMO
- [Eclipse SUMO](https://github.com/eclipse-sumo/sumo): traffic generation for new attack scenarios
- [ACN-Data (Caltech Adaptive Charging Network)](https://ev.caltech.edu/dataset): session-level charging records

**Open-source baselines**

- [Chronos](https://github.com/amazon-science/chronos-forecasting)
- [TimesFM](https://github.com/google-research/timesfm)
- [Moirai (uni2ts)](https://github.com/SalesforceAIResearch/uni2ts)
- [Time-Series-Library](https://github.com/thuml/Time-Series-Library)

**Metrics:** F1 / AUROC per attack class; detection latency (ms); false-alarm rate per 1k messages; robust accuracy under adaptive attacker; CRPS for probabilistic forecasts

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
| 1 | Toward Generalized Hazard Detection via Regulation-grounded Vision-Language Reasoning | Stephanie Ng, Hendrik Zurlinden, CP Lim et al. (Google Research) | [doi:10.21203/rs.3.rs-11670241/v1](https://doi.org/10.21203/rs.3.rs-11670241/v1) | [GitHub](https://github.com/Haruharu-hub/hazard-project) | From google research; uses multimodal transformer; touches smart & sustainable transportation; code released (score 0.59). |
| 2 | The Montage Risk: Probing Emergent Semantic Harms in Text-to-Video Generation | Wenzhe Xu, Yunqi Xue, Zefeng Chen et al. (University of Oxford) | [doi:10.48550/arxiv.2612.03512](https://arxiv.org/abs/2612.03512) | – | From university of oxford; uses large language model; touches smart & sustainable transportation (score 0.51). |
| 3 | LLMDP-U: Compiling LLM Reasoning into Persistent Time-Series Anomaly Detectors | Ziqi Zhu, Guanghui Wang, Zhihao Lin et al. (Amazon Science) | [arXiv:2612.05082](https://arxiv.org/abs/2612.05082) | – | From amazon science; uses large language model; touches v2x / cyber-physical security; threat model: intrusion (score 0.49). |
| 4 | A Systematization of Synthetic Network Data Augmentation | Zerui Chen, Xinchen Zhang, Fenghao Dong et al. (Carnegie Mellon University) | [doi:10.48550/arxiv.2612.03911](https://arxiv.org/abs/2612.03911) | – | From carnegie mellon university; touches v2x / cyber-physical security; threat model: intrusion (score 0.48). |
| 5 | Meta Long Memory Search Modeling: How Meta Is Scaling Extended History Context for Ads Recommendation Modeling |  (Meta FAIR) | [blog](https://engineering.fb.com/2026/12/04/ml-applications/meta-long-memory-search/) | – | From meta fair; uses large language model, retrieval-augmented generation; same-day lab release (score 0.47). |
| 6 | Analysis and Characterization of the Energy Consumption in an Electric Bus Fleet | Sammy Jablonski, Benedikt Tepe, Yuqing Zhao et al. | [arXiv:2612.05539](https://arxiv.org/abs/2612.05539) | – | Touches predictive energy & emissions modeling (score 0.46). |
| 7 | LangSteer: Inference-Time Steering of Generative Policies with Language-Derived Value Maps | Michal Lewkowicz, Aryan Naveen, Nick Walker et al. (MIT) | [arXiv:2612.04646](https://arxiv.org/abs/2612.04646) | [GitHub](https://github.com/MIT-CLEAR-Lab/LangSteer) | From mit; uses large language model, multimodal transformer; code released (score 0.46). |
| 8 | PhotonJEPA: Self-Supervised Learning in Low Light with Single-Photon Cameras | Tzofi Klinghoffer, Siddharth Somasundaram, Paul Pu Liang et al. (MIT) | [arXiv:2612.04983](https://arxiv.org/abs/2612.04983) | – | From mit; uses foundation model; touches smart & sustainable transportation (score 0.45). |
| 9 | Unified Open-Source Framework for Macroscopic Traffic Flow Modelling on Highway Networks | Julius Schlapbach, Michail A. Makridis, Anastasios Kouvelas | [doi:10.3929/ethz-c-000810388](https://arxiv.org/abs/2612.05510) | [GitHub](https://github.com/sjschlapbach/traffic_flow_models) | Touches smart & sustainable transportation; code released (score 0.45). |
| 10 | ReasonGen-R1: CoT for Autoregressive Image generation models through SFT and RL | Zhang, Yu, Yunqi Li, Yifan Yang et al. (Microsoft Research) | [doi:10.48550/arxiv.2505.24875](https://openreview.net/forum?id=YnZJXGd1S7) | – | From microsoft research; uses large language model, multimodal transformer (score 0.45). |
| 11 | AgentGuard-FL: A robust agentic federated intrusion detection system against confidence-aware label-flipping attacks | Hadiseh Rezaei, R. Taheri, Mastaneh Davis | [doi:10.1016/j.eswa.2026.135328](https://www.semanticscholar.org/paper/d224d73dd99019c673a61db7e39bc465bba99d47) | – | Uses llm agent, federated learning; touches v2x / cyber-physical security; threat model: intrusion (score 0.44). |
| 12 | Using AI to Expand the Cryptanalytic Frontiers of AEGIS-128L |  (Meta FAIR) | [blog](https://engineering.fb.com/2026/12/02/security/using-ai-to-expand-the-cryptanalytic-frontiers-of-aegis-128l/) | – | From meta fair; touches v2x / cyber-physical security; same-day lab release (score 0.44). |

## 8. Trend Radar

- **Emerging keyphrases:** training, learning, language, data, reasoning, agents, memory, visual, llms, text, generation, networks
- **Architectures today:** large language model (82), llm agent (33), multimodal transformer (28), reinforcement learning (18), foundation model (14), transformer (10), retrieval-augmented generation (8), diffusion model (8)
- **Threat models today:** intrusion (5), prompt injection / jailbreak (3), V2X misbehavior (1), privacy inference (1)
- **Datasets mentioned:** T2I (1), Text2KGBench (1), ALE (1), English (1), PanTS (1), Human300 (1)
- **Cluster** (257 papers): training, learning, language, data, reasoning, agents
- **Stated limitations / future-work hooks:**
  - *Toward Generalized Hazard Detection via Regulation-grounded Vision-Language Reas*: "To address these limitations, we present the gHazard dataset, the general-purpose hazard dataset, along with a baseline framework for detecting general hazards."
  - *A Systematization of Synthetic Network Data Augmentation*: "Fourth, combining multiple synthesis strategies has strong potential, but selecting effective recipes remains an open problem."
  - *ReasonGen-R1: CoT for Autoregressive Image generation models through SFT and RL*: "Although chain-of-thought reasoning and reinforcement learning (RL) have driven breakthroughs in NLP, their integration into generative vision models remains underexplored."
  - *Proving analog in-memory training with fully parallel outer product in ReRAM cro*: "The proposed approach might make other disturbance-prone non-volatile memory technologies viable for O(1) analog training, overcoming the half-select limitations of state-of-the-art update schemes while providing a 20× r"
- **Ranked cross-domain gaps:**
  - foundation model × V2X / cyber-physical security: score 5.808 (14 arch papers, 19 domain papers, 0 at the intersection)
  - multimodal transformer × Predictive energy & emissions modeling: score 5.539 (28 arch papers, 12 domain papers, 0 at the intersection)
  - foundation model × Predictive energy & emissions modeling: score 5.539 (14 arch papers, 12 domain papers, 0 at the intersection)
  - multimodal transformer × EV charging-load forecasting & grid resilience: score 5.495 (28 arch papers, 11 domain papers, 0 at the intersection)
  - state space model × Smart & sustainable transportation: score 5.054 (1 arch papers, 35 domain papers, 0 at the intersection)

## 9. Copy-Paste LaTeX Publication Outline

```latex
\documentclass[journal]{IEEEtran}
\usepackage{amsmath,amssymb,booktabs,graphicx,algorithm,algpseudocode,hyperref}
\title{TRUSTLANE: Attack-Aware Foundation-Model Forecasting with Language-Model Context for V2X Safety Messages under Network Intrusions}
\author{Author Names\thanks{Affiliations.}}
\begin{document}
\maketitle
\begin{abstract}
Cooperative driving depends on beacons that any compromised on-board unit can falsify. Detectors trained on fixed attack catalogues miss coordinated or slowly drifting attacks, and they rarely run within the latency budget of a safety application. Recent foundation model work is aimed at language and generic benchmarks, not at the basic safety message stream under attack. Today's crawl surfaced "PhotonJEPA: Self-Supervised Learning in Low Light with Single-Photon Cameras" (MIT), which shows the foundation model family moving fast. Of the 281 new papers we screened, none pairs foundation models with V2X security. We propose TRUSTLANE. It couples a pretrained time-series foundation model with lightweight adapters, which reuses a model pretrained on billions of time points and adapts it with a few thousand parameters, with an LLM-conditioned forecaster that conditions numeric forecasts on retrieved event descriptions. A residual-consistency head flags nodes whose readings stop agreeing with their graph neighbours, so the forecaster can down-weight them online. Training mixes clean data with intrusion and prompt injection / jailbreak perturbations drawn from an explicit threat model. The protocol uses VeReMi / VeReMi Extension and Car-Hacking Dataset (HCRL), compares against Chronos, TimesFM and Moirai (uni2ts), and reports F1 / AUROC per attack class together with CRPS for probabilistic forecasts. If the hypothesis holds, operators get one model that forecasts and screens its own inputs. Short version: fewer silent failures. Code, attack scripts and splits will be public.
\end{abstract}
\begin{IEEEkeywords}
foundation model, large language model, V2X security, intrusion, robust forecasting, anomaly detection
\end{IEEEkeywords}

\section{Introduction}
% Motivation: V2X / cyber-physical security; gap: foundation model x V2X / cyber-physical security under attack.
% Contributions (3 bullets): model, trust head + threat model, open benchmark protocol.
Recent work \cite{ng2026generalized,xu2026montage,zhu2026llmdp,chen2026systematization,anon2026meta} ...

\section{Related Work}
\subsection{Foundation Model for Forecasting}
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
  \State Temporal encoder: pretrained time-series foundation model with lightweight adapters per node (reuses a model pretrained on billions of time points and adapts it with a few thousand parameters).
  \State Spatial mixer: LLM-conditioned forecaster (conditions numeric forecasts on retrieved event descriptions).
  \State Trust head: residual-consistency scorer s\_\omega comparing each node with its graph neighbours and its own forecast residual.
  \State Gated forecast: down-weight low-trust inputs; output multi-horizon quantiles.
  \State Adversarial curriculum: inner maximisation over intrusion, prompt injection / jailbreak with budget \epsilon ramp.
  \State Operator report: forecast, flagged nodes, and an attribution trace per alert.
\end{algorithmic}
\end{algorithm}

\section{Experimental Setup}
% Datasets: VeReMi / VeReMi Extension; Car-Hacking Dataset (HCRL); F2MD framework; Eclipse SUMO; ACN-Data (Caltech Adaptive Charging Network)
% Baselines: Chronos; TimesFM; Moirai (uni2ts); Time-Series-Library
% Metrics: F1 / AUROC per attack class; detection latency (ms); false-alarm rate per 1k messages; robust accuracy under adaptive attacker; CRPS for probabilistic forecasts

\begin{table}[t]
\centering
\caption{Closest prior work vs.\ TRUSTLANE}
\begin{tabular}{p{2.6cm}p{2.6cm}p{2.6cm}}
\toprule
Prior work & What it does & Our difference \\
\midrule
    An Inline Control Architecture for Language Models in Intell (2026) & Vehicle-to-everything (V2X) systems increasingly incorporate large language models (LLMs)  & adds foundation model, prompt injection / jailbreak; joint TSFM+LLM forecasting with an on \\
    A Scalable Hierarchical Intrusion Detection System for Inter (2025) & Due to its nature of dynamic, mobility, and wireless data transfer, the Internet of Vehicl & adds foundation model, large language model, prompt injection / jailbreak; targets V2X / c \\
    Ensemble Learning Framework for Anomaly Detection in Autonom (2025) & The inherent limitations of individual AI models underscore the need for robust anomaly de & adds foundation model, large language model, prompt injection / jailbreak; targets V2X / c \\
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
@article{ng2026generalized,
  title = {{Toward Generalized Hazard Detection via Regulation-grounded Vision-Language Reasoning}},
  author = {Stephanie Ng and Hendrik Zurlinden and CP Lim and David Nguyen and SueJen Looi and Lei Wei and Saeid Nahavandi and Hailing Zhou},
  year = {2026},
  journal = {Research Square},
  doi = {10.21203/rs.3.rs-11670241/v1},
  url = {https://doi.org/10.21203/rs.3.rs-11670241/v1}
}

@misc{xu2026montage,
  title = {{The Montage Risk: Probing Emergent Semantic Harms in Text-to-Video Generation}},
  author = {Wenzhe Xu and Yunqi Xue and Zefeng Chen and Zhijiang Li and Jindong Gu},
  year = {2026},
  eprint = {2612.03512},
  archivePrefix = {arXiv},
  howpublished = {arXiv},
  doi = {10.48550/arxiv.2612.03512},
  url = {https://arxiv.org/abs/2612.03512}
}

@misc{zhu2026llmdp,
  title = {{LLMDP-U: Compiling LLM Reasoning into Persistent Time-Series Anomaly Detectors}},
  author = {Ziqi Zhu and Guanghui Wang and Zhihao Lin and Hao Huang and Bing Zhu and Ziyuan Li and Yingli Liu and Zhendong Bei and Peiyang He},
  year = {2026},
  eprint = {2612.05082},
  archivePrefix = {arXiv},
  howpublished = {arXiv},
  url = {https://arxiv.org/abs/2612.05082}
}

@misc{chen2026systematization,
  title = {{A Systematization of Synthetic Network Data Augmentation}},
  author = {Zerui Chen and Xinchen Zhang and Fenghao Dong and Yucheng Yin and Vyas Sekar and Shinan Liu},
  year = {2026},
  eprint = {2612.03911},
  archivePrefix = {arXiv},
  howpublished = {arXiv},
  doi = {10.48550/arxiv.2612.03911},
  url = {https://arxiv.org/abs/2612.03911}
}

@misc{anon2026meta,
  title = {{Meta Long Memory Search Modeling: How Meta Is Scaling Extended History Context for Ads Recommendation Modeling}},
  author = {Anonymous},
  year = {2026},
  howpublished = {Meta FAIR blog},
  url = {https://engineering.fb.com/2026/12/04/ml-applications/meta-long-memory-search/}
}

@misc{jablonski2026analysis,
  title = {{Analysis and Characterization of the Energy Consumption in an Electric Bus Fleet}},
  author = {Sammy Jablonski and Benedikt Tepe and Yuqing Zhao and Andreas Jossen},
  year = {2026},
  eprint = {2612.05539},
  archivePrefix = {arXiv},
  howpublished = {arXiv eess.SY},
  url = {https://arxiv.org/abs/2612.05539}
}

@misc{lewkowicz2026langsteer,
  title = {{LangSteer: Inference-Time Steering of Generative Policies with Language-Derived Value Maps}},
  author = {Michal Lewkowicz and Aryan Naveen and Nick Walker and Nicholas Roy and Andreea Bobu},
  year = {2026},
  eprint = {2612.04646},
  archivePrefix = {arXiv},
  howpublished = {arXiv},
  url = {https://arxiv.org/abs/2612.04646}
}

@misc{klinghoffer2026photonjepa,
  title = {{PhotonJEPA: Self-Supervised Learning in Low Light with Single-Photon Cameras}},
  author = {Tzofi Klinghoffer and Siddharth Somasundaram and Paul Pu Liang and Ramesh Raskar},
  year = {2026},
  eprint = {2612.04983},
  archivePrefix = {arXiv},
  howpublished = {arXiv},
  url = {https://arxiv.org/abs/2612.04983}
}

@misc{schlapbach2026unified,
  title = {{Unified Open-Source Framework for Macroscopic Traffic Flow Modelling on Highway Networks}},
  author = {Julius Schlapbach and Michail A. Makridis and Anastasios Kouvelas},
  year = {2026},
  eprint = {2612.05510},
  archivePrefix = {arXiv},
  howpublished = {arXiv eess.SY},
  doi = {10.3929/ethz-c-000810388},
  url = {https://arxiv.org/abs/2612.05510}
}

@article{yu2026reasongen,
  title = {{ReasonGen-R1: CoT for Autoregressive Image generation models through SFT and RL}},
  author = {Zhang, Yu and Yunqi Li and Yifan Yang and Rui Wang and Yuqing Yang and Dai Qi and Jianmin Bao and Dongdong Chen and Chong Luo and Lili Qiu},
  year = {2026},
  journal = {Transactions on machine learning research},
  doi = {10.48550/arxiv.2505.24875},
  url = {https://openreview.net/forum?id=YnZJXGd1S7}
}

@article{rezaei2027agentguard,
  title = {{AgentGuard-FL: A robust agentic federated intrusion detection system against confidence-aware label-flipping attacks}},
  author = {Hadiseh Rezaei and R. Taheri and Mastaneh Davis},
  year = {2027},
  journal = {Expert systems with applications},
  doi = {10.1016/j.eswa.2026.135328},
  url = {https://www.semanticscholar.org/paper/d224d73dd99019c673a61db7e39bc465bba99d47}
}

@misc{anon2026expand,
  title = {{Using AI to Expand the Cryptanalytic Frontiers of AEGIS-128L}},
  author = {Anonymous},
  year = {2026},
  howpublished = {Meta FAIR blog},
  url = {https://engineering.fb.com/2026/12/02/security/using-ai-to-expand-the-cryptanalytic-frontiers-of-aegis-128l/}
}

@misc{dewangan2026inline,
  title = {{An Inline Control Architecture for Language Models in Intelligent Transportation Systems}},
  author = {Narendra Kumar Dewangan and Mounira Msahli},
  year = {2026},
  howpublished = {arXiv},
  doi = {10.48550/arxiv.2608.04065},
  url = {https://arxiv.org/abs/2608.04065}
}

@article{uddin2025scalable,
  title = {{A Scalable Hierarchical Intrusion Detection System for Internet of Vehicles}},
  author = {Md. Ashraf Uddin and Nam H. Chu and Reza Rafeh and Mutaz Barika},
  year = {2025},
  journal = {IEEE Internet of Things Journal},
  doi = {10.1109/jiot.2025.3590966},
  url = {https://doi.org/10.1109/jiot.2025.3590966}
}

@article{nazat2025ensemble,
  title = {{Ensemble Learning Framework for Anomaly Detection in Autonomous Driving Systems}},
  author = {Sazid Nazat and Walaa M. Alayed and Lingxi Li and Mustafa Abdallah},
  year = {2025},
  journal = {Sensors},
  doi = {10.3390/s25165105},
  url = {https://doi.org/10.3390/s25165105}
}
```

---
Machine-readable handoff: [`state/latest_plan.json`](https://raw.githubusercontent.com/faysalchowdhoury/scholar-radar/main/state/latest_plan.json). Figures/tables → `scholar-viz`; prose refinement → `scholar-humanize`.
