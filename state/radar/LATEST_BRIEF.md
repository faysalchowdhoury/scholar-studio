# Scholar Radar Daily Brief: 2026-12-25

> 237 new works screened (openalex: 182, arxiv: 200, semantic_scholar: 100, crossref: 50, rss: 8). Profile: *ML for Smart & Sustainable Transportation and Grid-Interactive Cyber-Physical Systems*. Gap selected: **foundation model × V2X / cyber-physical security** (gap score 5.582).

## 1. Working Title & Target Venues

**BEACONGUARD: Attack-Aware Foundation-Model Forecasting with Language-Model Context for V2X Safety Messages under Spoofing and Sybil Attacks**

Target venues: IEEE S&P, ACM CCS, NDSS, IEEE T-ITS, IEEE Transactions on Smart Grid

## 2. Structured Abstract Draft

- **Background.** Cooperative driving depends on beacons that any compromised on-board unit can falsify. Detectors trained on fixed attack catalogues miss coordinated or slowly drifting attacks, and they rarely run within the latency budget of a safety application.
- **Gap.** Recent foundation model work is aimed at language and generic benchmarks, not at the basic safety message stream under attack. Today's crawl surfaced "Thinking Without Speaking: A Survey on Latent and Implicit Reasoning in Multimodal Foundation Models" (Amazon Science), which shows the foundation model family moving fast. Of the 237 new papers we screened, none pairs foundation models with V2X security.
- **Method.** We propose BEACONGUARD. It couples a pretrained time-series foundation model with lightweight adapters, which reuses a model pretrained on billions of time points and adapts it with a few thousand parameters, with an LLM-conditioned forecaster that conditions numeric forecasts on retrieved event descriptions. A residual-consistency head flags nodes whose readings stop agreeing with their graph neighbours, so the forecaster can down-weight them online. Training mixes clean data with spoofing / sybil and prompt injection / jailbreak perturbations drawn from an explicit threat model.
- **Evaluation.** The protocol uses VeReMi / VeReMi Extension and Car-Hacking Dataset (HCRL), compares against Chronos, TimesFM and Moirai (uni2ts), and reports F1 / AUROC per attack class together with CRPS for probabilistic forecasts.
- **Contribution.** If the hypothesis holds, operators get one model that forecasts and screens its own inputs. Short version: fewer silent failures. Code, attack scripts and splits will be public.

**Full paragraph:**

Cooperative driving depends on beacons that any compromised on-board unit can falsify. Detectors trained on fixed attack catalogues miss coordinated or slowly drifting attacks, and they rarely run within the latency budget of a safety application. Recent foundation model work is aimed at language and generic benchmarks, not at the basic safety message stream under attack. Today's crawl surfaced "Thinking Without Speaking: A Survey on Latent and Implicit Reasoning in Multimodal Foundation Models" (Amazon Science), which shows the foundation model family moving fast. Of the 237 new papers we screened, none pairs foundation models with V2X security. We propose BEACONGUARD. It couples a pretrained time-series foundation model with lightweight adapters, which reuses a model pretrained on billions of time points and adapts it with a few thousand parameters, with an LLM-conditioned forecaster that conditions numeric forecasts on retrieved event descriptions. A residual-consistency head flags nodes whose readings stop agreeing with their graph neighbours, so the forecaster can down-weight them online. Training mixes clean data with spoofing / sybil and prompt injection / jailbreak perturbations drawn from an explicit threat model. The protocol uses VeReMi / VeReMi Extension and Car-Hacking Dataset (HCRL), compares against Chronos, TimesFM and Moirai (uni2ts), and reports F1 / AUROC per attack class together with CRPS for probabilistic forecasts. If the hypothesis holds, operators get one model that forecasts and screens its own inputs. Short version: fewer silent failures. Code, attack scripts and splits will be public.

*Keywords:* foundation model, large language model, V2X security, spoofing, robust forecasting, anomaly detection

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
6. Adversarial curriculum: inner maximisation over spoofing / sybil, prompt injection / jailbreak with budget $\epsilon$ ramp.
7. Operator report: forecast, flagged nodes, and an attribution trace per alert.

```text
telemetry + G_t ──► temporal encoder ──► spatial mixer ──► trust head ──► gated quantile forecast
                          ▲                                   │
                          └──── adversarial curriculum ◄──────┘ (inner max over threat set Δ)
```

## 5. Novelty Differentiation Table

Reverse-literature check (live, query: `foundation model large language model V2X security spoofing robust forecasting anomaly detection`, 14 candidates). Minimum novelty distance: **0.964** → clear.

| # | Closest Prior Work | What It Does | Stated Gap | Our Proposed Method | Novelty Distance |
|---|---|---|---|---|---|
| 1 | [Foundation models for autonomous driving: A comprehensive survey](https://doi.org/10.1016/j.engappai.2026.114805) (2026) | Large Language Models (LLMs) have showcased remarkable proficiency in various information-processing tasks | No stated limitation; method uses foundation model, large language model, multimodal transformer, reinforcement learning | adds prompt injection / jailbreak, spoofing / sybil; targets V2X / cyber-physical security; joint TSFM+LLM forecasting with an online trust head trained against an explicit threat model | 0.964 |
| 2 | [Ensemble Learning Framework for Anomaly Detection in Autonomous Driving Systems](https://doi.org/10.3390/s25165105) (2025) | The inherent limitations of individual AI models underscore the need for robust anomaly detection techniques for securing autonomous driving systems | The inherent limitations of individual AI models underscore the need for robust anomaly detection techniques for securing autonomous driving systems. | adds foundation model, large language model, prompt injection / jailbreak; targets V2X / cyber-physical security; joint TSFM+LLM forecasting with an online trust head trained against an explicit threat model | 0.97 |
| 3 | [Safeguarding the V2X Pathways: Exploring the Cybersecurity Landscape Through Systematic Re](https://doi.org/10.1109/access.2024.3402946) (2024) | Vehicle-to-Everything (V2X) communication, essential for enhancing road safety, driving efficiency, and traffic management, must be robust against cybersecurity threats for successful deployment and acceptance | No stated limitation; method uses a conventional pipeline | adds foundation model, large language model, prompt injection / jailbreak; joint TSFM+LLM forecasting with an online trust head trained against an explicit threat model | 0.973 |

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
| 1 | Enhancing LLM Factuality for Structured Data | Kellen Tan Cheng, Anna Lisa Gentile, Chad DeLuca (Microsoft Research, IBM Research) | [arXiv:2612.40200](https://arxiv.org/abs/2612.40200) | – | From microsoft research, ibm research; uses large language model; touches ev charging-load forecasting & grid resilience (score 0.49). |
| 2 | When Tools Drift: Learning Self-Recovery in Multimodal Agents | Jinyoung Park, Dohwan Ko, Jaewon Cho et al. (Amazon Science) | [doi:10.48550/arxiv.2612.38997](https://arxiv.org/abs/2612.38997) | – | From amazon science; uses multimodal transformer; touches smart & sustainable transportation (score 0.49). |
| 3 | System-level impacts of landscape scenicness on onshore wind deployment in a decarbonized European energy system | Meixi Zhang, Evangelos Panos, Ruihong Chen et al. (ETH Zurich) | [doi:10.1088/2753-3751/aec019](https://doi.org/10.1088/2753-3751/aec019) | – | From eth zurich; touches predictive energy & emissions modeling (score 0.48). |
| 4 | Video2Commentary-Bench: Can MLLMs Generate Clue-Grounded Commentary from Streaming Sports Videos? | Lidong Zou, Lidong Lü, Jiaxin Lv et al. (NVIDIA) | [doi:10.48550/arxiv.2612.37119](https://arxiv.org/abs/2612.37119) | – | From nvidia; uses large language model, multimodal transformer; touches smart & sustainable transportation (score 0.48). |
| 5 | Thinking Without Speaking: A Survey on Latent and Implicit Reasoning in Multimodal Foundation Models | Zihan Huang, Cheng Yang, Jing Peng et al. (Amazon Science, Georgia Tech) | [doi:10.5281/zenodo.25585319](https://doi.org/10.5281/zenodo.25585319) | – | From amazon science, georgia tech; uses foundation model, multimodal transformer (score 0.47). |
| 6 | Scalable Benchmarking of Large Language Model Errors of Omission in Longitudinal Electronic Health Records | Scott Fleming, Arjun Beniwal, Shreyas Bhave et al. (Stanford University) | [arXiv:2612.40628](https://arxiv.org/abs/2612.40628) | [GitHub](https://github.com/frieslab-stanford/blindspot) [GitHub](https://github.com/smarterdx/artis) | From stanford university; uses large language model; code released (score 0.46). |
| 7 | ReCycle: Training Visuomotor Diffusion Policies on Unlabeled Data with Cycle-Consistency | Aniket Roy, Yichi Zhang, Van Thanh Le et al. (Carnegie Mellon University) | [doi:10.48550/arxiv.2612.38769](https://arxiv.org/abs/2612.38769) | – | From carnegie mellon university; touches smart & sustainable transportation (score 0.46). |
| 8 | RoboWeave: A Probabilistic Neural Skill Graph for Continual Decoupled Manipulation | Zihao Li, Xihe Shao, Zihan Liu et al. (Carnegie Mellon University) | [doi:10.48550/arxiv.2612.38929](https://arxiv.org/abs/2612.38929) | – | From carnegie mellon university; uses large language model; touches smart & sustainable transportation (score 0.46). |
| 9 | Grid Optimization Foundational Models with Multi-Task Pre-Training | Michael Klamkin, Eric Perim, Christoffel Doorman et al. (Google Research, Google DeepMind) | [arXiv:2612.39979](https://arxiv.org/abs/2612.39979) | – | From google research, google deepmind; touches ev charging-load forecasting & grid resilience (score 0.45). |
| 10 | LiveDraft: Speculative Revision for Streaming Vision-Language Inference | Pengan Chen, Kaisheng Zheng, Liang Hong et al. (Carnegie Mellon University) | [arXiv:2612.40183](https://arxiv.org/abs/2612.40183) | [GitHub](https://github.com/cpa2001/LiveDraft) | From carnegie mellon university; uses temporal graph network, large language model; code released (score 0.45). |
| 11 | Beyond Voting Blocs: Clone-Invariant Metric Entropy for DAO Decentralization | Damien Berriaud, Sven Bruhin, Roger P. Wattenhofer (ETH Zurich) | [arXiv:2612.40031](https://arxiv.org/abs/2612.40031) | – | From eth zurich; touches v2x / cyber-physical security; threat model: spoofing / sybil (score 0.45). |
| 12 | Shutdownable Agents through Length-Neutral Policy Optimization | Alec Harris, Leo Richter, Elliott Thornley (Georgia Tech) | [doi:10.48550/arxiv.2612.39056](https://arxiv.org/abs/2612.39056) | – | From georgia tech; uses llm agent, reinforcement learning; touches ev charging-load forecasting & grid resilience (score 0.44). |

## 8. Trend Radar

- **Emerging keyphrases:** language, agents, data, learning, training, evaluation, text, accuracy, answer, questions, reasoning, llms
- **Architectures today:** large language model (94), llm agent (31), multimodal transformer (22), transformer (15), reinforcement learning (11), foundation model (6), retrieval-augmented generation (3), graph neural network (2)
- **Threat models today:** spoofing / sybil (2), prompt injection / jailbreak (1)
- **Datasets mentioned:** AI-written (1), DexRetargetBench (1), L2RPN (1), ADReSSo (1), ADReSS-M (1)
- **Cluster** (230 papers): language, agents, data, learning, training, evaluation
- **Stated limitations / future-work hooks:**
  - *When Tools Drift: Learning Self-Recovery in Multimodal Agents*: "However, these tools continuously evolve after deployment, while how agents cope with changes in tool behavior remains underexplored."
  - *Video2Commentary-Bench: Can MLLMs Generate Clue-Grounded Commentary from Streami*: "Results reveal substantial limitations in both visual evidence localization and factually reliable commentary generation: the best joint spatiotemporal grounding score reaches only 27.48%, while factual accuracy peaks at"
  - *Shutdownable Agents through Length-Neutral Policy Optimization*: "However, it does not generalize to scenarios where the model is asked explicitly if it would resist shutdown."
  - *TENANT: Tenant-specific Evolution of Nomenclature for Accurate Network Triggerin*: "Enterprise search intent detection suffers from a "vernacular gap" where static admin-defined metadata fails to capture tenant-specific aliases, and privacy constraints prohibit manually tuned per-tenant models."
- **Ranked cross-domain gaps:**
  - foundation model × V2X / cyber-physical security: score 5.582 (6 arch papers, 13 domain papers, 0 at the intersection)
  - foundation model × EV charging-load forecasting & grid resilience: score 5.539 (6 arch papers, 12 domain papers, 0 at the intersection)
  - multimodal transformer × EV charging-load forecasting & grid resilience: score 5.539 (22 arch papers, 12 domain papers, 0 at the intersection)
  - foundation model × Predictive energy & emissions modeling: score 5.235 (6 arch papers, 6 domain papers, 0 at the intersection)
  - multimodal transformer × Predictive energy & emissions modeling: score 5.235 (22 arch papers, 6 domain papers, 0 at the intersection)

## 9. Copy-Paste LaTeX Publication Outline

```latex
\documentclass[journal]{IEEEtran}
\usepackage{amsmath,amssymb,booktabs,graphicx,algorithm,algpseudocode,hyperref}
\title{BEACONGUARD: Attack-Aware Foundation-Model Forecasting with Language-Model Context for V2X Safety Messages under Spoofing and Sybil Attacks}
\author{Author Names\thanks{Affiliations.}}
\begin{document}
\maketitle
\begin{abstract}
Cooperative driving depends on beacons that any compromised on-board unit can falsify. Detectors trained on fixed attack catalogues miss coordinated or slowly drifting attacks, and they rarely run within the latency budget of a safety application. Recent foundation model work is aimed at language and generic benchmarks, not at the basic safety message stream under attack. Today's crawl surfaced "Thinking Without Speaking: A Survey on Latent and Implicit Reasoning in Multimodal Foundation Models" (Amazon Science), which shows the foundation model family moving fast. Of the 237 new papers we screened, none pairs foundation models with V2X security. We propose BEACONGUARD. It couples a pretrained time-series foundation model with lightweight adapters, which reuses a model pretrained on billions of time points and adapts it with a few thousand parameters, with an LLM-conditioned forecaster that conditions numeric forecasts on retrieved event descriptions. A residual-consistency head flags nodes whose readings stop agreeing with their graph neighbours, so the forecaster can down-weight them online. Training mixes clean data with spoofing / sybil and prompt injection / jailbreak perturbations drawn from an explicit threat model. The protocol uses VeReMi / VeReMi Extension and Car-Hacking Dataset (HCRL), compares against Chronos, TimesFM and Moirai (uni2ts), and reports F1 / AUROC per attack class together with CRPS for probabilistic forecasts. If the hypothesis holds, operators get one model that forecasts and screens its own inputs. Short version: fewer silent failures. Code, attack scripts and splits will be public.
\end{abstract}
\begin{IEEEkeywords}
foundation model, large language model, V2X security, spoofing, robust forecasting, anomaly detection
\end{IEEEkeywords}

\section{Introduction}
% Motivation: V2X / cyber-physical security; gap: foundation model x V2X / cyber-physical security under attack.
% Contributions (3 bullets): model, trust head + threat model, open benchmark protocol.
Recent work \cite{cheng2026enhancing,park2026when,zhang2026system,zou2026video,huang2026thinking} ...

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

\section{Method: BEACONGUARD}
\begin{algorithm}[t]
\caption{BEACONGUARD training loop}
\begin{algorithmic}[1]
  \State Ingest: windowed telemetry (basic safety message stream) + road/feeder graph snapshot G\_t.
  \State Temporal encoder: pretrained time-series foundation model with lightweight adapters per node (reuses a model pretrained on billions of time points and adapts it with a few thousand parameters).
  \State Spatial mixer: LLM-conditioned forecaster (conditions numeric forecasts on retrieved event descriptions).
  \State Trust head: residual-consistency scorer s\_\omega comparing each node with its graph neighbours and its own forecast residual.
  \State Gated forecast: down-weight low-trust inputs; output multi-horizon quantiles.
  \State Adversarial curriculum: inner maximisation over spoofing / sybil, prompt injection / jailbreak with budget \epsilon ramp.
  \State Operator report: forecast, flagged nodes, and an attribution trace per alert.
\end{algorithmic}
\end{algorithm}

\section{Experimental Setup}
% Datasets: VeReMi / VeReMi Extension; Car-Hacking Dataset (HCRL); F2MD framework; Eclipse SUMO; ACN-Data (Caltech Adaptive Charging Network)
% Baselines: Chronos; TimesFM; Moirai (uni2ts); Time-Series-Library
% Metrics: F1 / AUROC per attack class; detection latency (ms); false-alarm rate per 1k messages; robust accuracy under adaptive attacker; CRPS for probabilistic forecasts

\begin{table}[t]
\centering
\caption{Closest prior work vs.\ BEACONGUARD}
\begin{tabular}{p{2.6cm}p{2.6cm}p{2.6cm}}
\toprule
Prior work & What it does & Our difference \\
\midrule
    Foundation models for autonomous driving: A comprehensive su (2026) & Large Language Models (LLMs) have showcased remarkable proficiency in various information- & adds prompt injection / jailbreak, spoofing / sybil; targets V2X / cyber-physical security \\
    Ensemble Learning Framework for Anomaly Detection in Autonom (2025) & The inherent limitations of individual AI models underscore the need for robust anomaly de & adds foundation model, large language model, prompt injection / jailbreak; targets V2X / c \\
    Safeguarding the V2X Pathways: Exploring the Cybersecurity L (2024) & Vehicle-to-Everything (V2X) communication, essential for enhancing road safety, driving ef & adds foundation model, large language model, prompt injection / jailbreak; joint TSFM+LLM  \\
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
@misc{cheng2026enhancing,
  title = {{Enhancing LLM Factuality for Structured Data}},
  author = {Kellen Tan Cheng and Anna Lisa Gentile and Chad DeLuca},
  year = {2026},
  eprint = {2612.40200},
  archivePrefix = {arXiv},
  howpublished = {arXiv},
  url = {https://arxiv.org/abs/2612.40200}
}

@misc{park2026when,
  title = {{When Tools Drift: Learning Self-Recovery in Multimodal Agents}},
  author = {Jinyoung Park and Dohwan Ko and Jaewon Cho and Injae Kim and Seoung Choi and Joo-Kyung Kim and Hyunwoo J. Kim},
  year = {2026},
  eprint = {2612.38997},
  archivePrefix = {arXiv},
  howpublished = {arXiv},
  doi = {10.48550/arxiv.2612.38997},
  url = {https://arxiv.org/abs/2612.38997}
}

@article{zhang2026system,
  title = {{System-level impacts of landscape scenicness on onshore wind deployment in a decarbonized European energy system}},
  author = {Meixi Zhang and Evangelos Panos and Ruihong Chen and Anthony Patt and Oskar Vågerö and Marianne Zeyringer and Russell C. McKenna},
  year = {2026},
  journal = {Environmental Research: Energy},
  doi = {10.1088/2753-3751/aec019},
  url = {https://doi.org/10.1088/2753-3751/aec019}
}

@misc{zou2026video,
  title = {{Video2Commentary-Bench: Can MLLMs Generate Clue-Grounded Commentary from Streaming Sports Videos?}},
  author = {Lidong Zou and Lidong Lü and Jiaxin Lv and Xinyi Mao and Liangrui Dong and Zhenquan Li and Tong Lu and Guo Chen},
  year = {2026},
  eprint = {2612.37119},
  archivePrefix = {arXiv},
  howpublished = {arXiv},
  doi = {10.48550/arxiv.2612.37119},
  url = {https://arxiv.org/abs/2612.37119}
}

@article{huang2026thinking,
  title = {{Thinking Without Speaking: A Survey on Latent and Implicit Reasoning in Multimodal Foundation Models}},
  author = {Zihan Huang and Cheng Yang and Jing Peng and Gagan Mundada and Shuying Yu and Rohan Surana and Yan Liang and Taylor Berg-Kirkpatrick and Julian John McAuley and Junda Wu and Lina Yao and Yong Jae Lee and others},
  year = {2026},
  journal = {Zenodo (CERN European Organization for Nuclear Research)},
  doi = {10.5281/zenodo.25585319},
  url = {https://doi.org/10.5281/zenodo.25585319}
}

@misc{fleming2026scalable,
  title = {{Scalable Benchmarking of Large Language Model Errors of Omission in Longitudinal Electronic Health Records}},
  author = {Scott Fleming and Arjun Beniwal and Shreyas Bhave and Minh Phan and Nam Le and Carson Lam and Jason Alan Fries},
  year = {2026},
  eprint = {2612.40628},
  archivePrefix = {arXiv},
  howpublished = {arXiv cs.CL},
  url = {https://arxiv.org/abs/2612.40628}
}

@misc{roy2026recycle,
  title = {{ReCycle: Training Visuomotor Diffusion Policies on Unlabeled Data with Cycle-Consistency}},
  author = {Aniket Roy and Yichi Zhang and Van Thanh Le and Sriram Narayanan and Rajnish Gupta and Ziyu Jiang and Yu-Kai Huang and Zaid Tasneem and Manmohan Krishna Chandraker},
  year = {2026},
  eprint = {2612.38769},
  archivePrefix = {arXiv},
  howpublished = {arXiv},
  doi = {10.48550/arxiv.2612.38769},
  url = {https://arxiv.org/abs/2612.38769}
}

@misc{li2026roboweave,
  title = {{RoboWeave: A Probabilistic Neural Skill Graph for Continual Decoupled Manipulation}},
  author = {Zihao Li and Xihe Shao and Zihan Liu and Muqing Jiang and Ranpeng Qiu and Yincong Chen and Yusen Xie and Guoqiang Ren and Weiming Zhi},
  year = {2026},
  eprint = {2612.38929},
  archivePrefix = {arXiv},
  howpublished = {arXiv},
  doi = {10.48550/arxiv.2612.38929},
  url = {https://arxiv.org/abs/2612.38929}
}

@misc{klamkin2026grid,
  title = {{Grid Optimization Foundational Models with Multi-Task Pre-Training}},
  author = {Michael Klamkin and Eric Perim and Christoffel Doorman and Kyri Baker and M. Zgubič and Steven Bohez and Azzeddine Chenine and Yuan Chen and Sofia Liguori and Çağlar Ünlü and Sophie Elster and Sims Witherspoon and others},
  year = {2026},
  eprint = {2612.39979},
  archivePrefix = {arXiv},
  howpublished = {arXiv},
  url = {https://arxiv.org/abs/2612.39979}
}

@misc{chen2026livedraft,
  title = {{LiveDraft: Speculative Revision for Streaming Vision-Language Inference}},
  author = {Pengan Chen and Kaisheng Zheng and Liang Hong and Lixia Yi and Jiayi Li and Ziqian Lin and Xinyuan Liu and Jiyue Jiang and Yu Li and Zhanqiu Zhang and Yiwen Guo},
  year = {2026},
  eprint = {2612.40183},
  archivePrefix = {arXiv},
  howpublished = {arXiv},
  url = {https://arxiv.org/abs/2612.40183}
}

@misc{berriaud2026beyond,
  title = {{Beyond Voting Blocs: Clone-Invariant Metric Entropy for DAO Decentralization}},
  author = {Damien Berriaud and Sven Bruhin and Roger P. Wattenhofer},
  year = {2026},
  eprint = {2612.40031},
  archivePrefix = {arXiv},
  howpublished = {arXiv},
  url = {https://arxiv.org/abs/2612.40031}
}

@misc{harris2026shutdownable,
  title = {{Shutdownable Agents through Length-Neutral Policy Optimization}},
  author = {Alec Harris and Leo Richter and Elliott Thornley},
  year = {2026},
  eprint = {2612.39056},
  archivePrefix = {arXiv},
  howpublished = {arXiv},
  doi = {10.48550/arxiv.2612.39056},
  url = {https://arxiv.org/abs/2612.39056}
}

@article{fourati2026foundation,
  title = {{Foundation models for autonomous driving: A comprehensive survey}},
  author = {Sonda Fourati and Wael Jaafar and Noura Baccar and Safwan Alfattani and Rami Langar},
  year = {2026},
  journal = {Engineering Applications of Artificial Intelligence},
  doi = {10.1016/j.engappai.2026.114805},
  url = {https://doi.org/10.1016/j.engappai.2026.114805}
}

@article{nazat2025ensemble,
  title = {{Ensemble Learning Framework for Anomaly Detection in Autonomous Driving Systems}},
  author = {Sazid Nazat and Walaa M. Alayed and Lingxi Li and Mustafa Abdallah},
  year = {2025},
  journal = {Sensors},
  doi = {10.3390/s25165105},
  url = {https://doi.org/10.3390/s25165105}
}

@article{gularte2024safeguarding,
  title = {{Safeguarding the V2X Pathways: Exploring the Cybersecurity Landscape Through Systematic Review}},
  author = {Kevin Herman Muraro Gularte and José Alfredo Ruiz Vargas and João Paulo C. L. da Costa and Antonio Silva and Giovanni Almeida Santos and Wang Yu-ming},
  year = {2024},
  journal = {IEEE Access},
  doi = {10.1109/access.2024.3402946},
  url = {https://doi.org/10.1109/access.2024.3402946}
}
```

---
Machine-readable handoff: [`state/latest_plan.json`](https://raw.githubusercontent.com/faysalchowdhoury/scholar-radar/main/state/latest_plan.json). Figures/tables → `scholar-viz`; prose refinement → `scholar-humanize`.
