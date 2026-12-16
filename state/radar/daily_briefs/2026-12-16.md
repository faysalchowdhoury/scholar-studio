# Scholar Radar Daily Brief: 2026-12-16

> 201 new works screened (openalex: 55, arxiv: 200, semantic_scholar: 100, crossref: 50, rss: 22). Profile: *ML for Smart & Sustainable Transportation and Grid-Interactive Cyber-Physical Systems*. Gap selected: **state space model × V2X / cyber-physical security** (gap score 5.539).

## 1. Working Title & Target Venues

**BEACONGUARD: Attack-Aware State-Space Forecasting with Language-Model Context for V2X Safety Messages under Prompt Injection**

Target venues: IEEE S&P, ACM CCS, NDSS, IEEE T-ITS, IEEE Transactions on Smart Grid

## 2. Structured Abstract Draft

- **Background.** Cooperative driving depends on beacons that any compromised on-board unit can falsify. Detectors trained on fixed attack catalogues miss coordinated or slowly drifting attacks, and they rarely run within the latency budget of a safety application.
- **Gap.** Recent state space model work is aimed at language and generic benchmarks, not at the basic safety message stream under attack. Today's crawl surfaced "Observation-Adaptive Spatiotemporal Positional Encoding: A State-Space Perspective", which shows the state space model family moving fast. Of the 201 new papers we screened, none pairs state space models with V2X security.
- **Method.** We propose BEACONGUARD. It couples a selective state-space (Mamba-style) encoder, which scans long histories in linear time with input-dependent state transitions, with an LLM-conditioned forecaster that conditions numeric forecasts on retrieved event descriptions. A residual-consistency head flags nodes whose readings stop agreeing with their graph neighbours, so the forecaster can down-weight them online. Training mixes clean data with prompt injection / jailbreak and spoofing / sybil perturbations drawn from an explicit threat model.
- **Evaluation.** The protocol uses VeReMi / VeReMi Extension and Car-Hacking Dataset (HCRL), compares against Mamba, S4 and PatchTST, and reports F1 / AUROC per attack class together with CRPS for probabilistic forecasts.
- **Contribution.** If the hypothesis holds, operators get one model that forecasts and screens its own inputs. Short version: fewer silent failures. Code, attack scripts and splits will be public.

**Full paragraph:**

Cooperative driving depends on beacons that any compromised on-board unit can falsify. Detectors trained on fixed attack catalogues miss coordinated or slowly drifting attacks, and they rarely run within the latency budget of a safety application. Recent state space model work is aimed at language and generic benchmarks, not at the basic safety message stream under attack. Today's crawl surfaced "Observation-Adaptive Spatiotemporal Positional Encoding: A State-Space Perspective", which shows the state space model family moving fast. Of the 201 new papers we screened, none pairs state space models with V2X security. We propose BEACONGUARD. It couples a selective state-space (Mamba-style) encoder, which scans long histories in linear time with input-dependent state transitions, with an LLM-conditioned forecaster that conditions numeric forecasts on retrieved event descriptions. A residual-consistency head flags nodes whose readings stop agreeing with their graph neighbours, so the forecaster can down-weight them online. Training mixes clean data with prompt injection / jailbreak and spoofing / sybil perturbations drawn from an explicit threat model. The protocol uses VeReMi / VeReMi Extension and Car-Hacking Dataset (HCRL), compares against Mamba, S4 and PatchTST, and reports F1 / AUROC per attack class together with CRPS for probabilistic forecasts. If the hypothesis holds, operators get one model that forecasts and screens its own inputs. Short version: fewer silent failures. Code, attack scripts and splits will be public.

*Keywords:* state space model, large language model, V2X security, prompt injection, robust forecasting, anomaly detection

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
2. Temporal encoder: selective state-space (Mamba-style) encoder per node (scans long histories in linear time with input-dependent state transitions).
3. Spatial mixer: LLM-conditioned forecaster (conditions numeric forecasts on retrieved event descriptions).
4. Trust head: residual-consistency scorer $s_\omega$ comparing each node with its graph neighbours and its own forecast residual.
5. Gated forecast: down-weight low-trust inputs; output multi-horizon quantiles.
6. Adversarial curriculum: inner maximisation over prompt injection / jailbreak, spoofing / sybil with budget $\epsilon$ ramp.
7. Operator report: forecast, flagged nodes, and an attribution trace per alert.

```text
telemetry + G_t ──► temporal encoder ──► spatial mixer ──► trust head ──► gated quantile forecast
                          ▲                                   │
                          └──── adversarial curriculum ◄──────┘ (inner max over threat set Δ)
```

## 5. Novelty Differentiation Table

Reverse-literature check (live, query: `state space model large language model V2X security prompt injection robust forecasting anomaly detection`, 14 candidates). Minimum novelty distance: **0.971** → clear.

| # | Closest Prior Work | What It Does | Stated Gap | Our Proposed Method | Novelty Distance |
|---|---|---|---|---|---|
| 1 | [An Inline Control Architecture for Language Models in Intelligent Transportation Systems](https://arxiv.org/abs/2608.04065) (2026) | Vehicle-to-everything (V2X) systems increasingly incorporate large language models (LLMs) for semantic tasks such as message summarization, operator assistance, and decision support at roadside units and edge nodes | No stated limitation; method uses large language model | adds state space model, prompt injection / jailbreak, spoofing / sybil; joint SSM+LLM forecasting with an online trust head trained against an explicit threat model | 0.971 |
| 2 | [Ensemble Learning Framework for Anomaly Detection in Autonomous Driving Systems](https://doi.org/10.3390/s25165105) (2025) | The inherent limitations of individual AI models underscore the need for robust anomaly detection techniques for securing autonomous driving systems | The inherent limitations of individual AI models underscore the need for robust anomaly detection techniques for securing autonomous driving systems. | adds large language model, state space model, prompt injection / jailbreak; targets V2X / cyber-physical security; joint SSM+LLM forecasting with an online trust head trained against an explicit threat model | 0.972 |
| 3 | [LLM and AI Agents for Autonomous Systems: A Survey of Applications, Datasets, and Security](https://doi.org/10.1109/ojits.2026.3665677) (2026) | The rapid integration of Large Language Models (LLMs) into autonomous systems marks a significant transition from modular, rule-based approaches to reasoning-driven, agent-based, and multimodal intelligence | No stated limitation; method uses large language model, llm agent, multimodal transformer | adds state space model, spoofing / sybil; joint SSM+LLM forecasting with an online trust head trained against an explicit threat model | 0.975 |

## 6. Datasets, Baselines, Metrics & Ablation Matrix

**Open datasets / simulators**

- [VeReMi / VeReMi Extension](https://veremi-dataset.github.io/): V2X misbehavior (position/speed falsification, Sybil, DoS)
- [Car-Hacking Dataset (HCRL)](https://ocslab.hksecurity.net/Datasets/car-hacking-dataset): in-vehicle CAN intrusion
- [F2MD framework](https://github.com/josephkamel/F2MD): misbehavior-detection simulation on Veins/SUMO
- [Eclipse SUMO](https://github.com/eclipse-sumo/sumo): traffic generation for new attack scenarios
- [ACN-Data (Caltech Adaptive Charging Network)](https://ev.caltech.edu/dataset): session-level charging records

**Open-source baselines**

- [Mamba](https://github.com/state-spaces/mamba)
- [S4](https://github.com/state-spaces/s4)
- [PatchTST](https://github.com/yuqinie98/PatchTST)
- [iTransformer](https://github.com/thuml/iTransformer)
- [Time-Series-Library](https://github.com/thuml/Time-Series-Library)
- [Chronos](https://github.com/amazon-science/chronos-forecasting)

**Metrics:** F1 / AUROC per attack class; detection latency (ms); false-alarm rate per 1k messages; robust accuracy under adaptive attacker; CRPS for probabilistic forecasts

| Variant | Temporal encoder | Spatial mixer | Trust head | Adversarial curriculum |
|---|---|---|---|---|
| Full model | ✓ | ✓ | ✓ | ✓ |
| - trust head | ✓ | ✓ | ✗ | ✓ |
| - adversarial curriculum | ✓ | ✓ | ✓ | ✗ |
| - LLM spatial mixer | ✓ | ✗ | ✓ | ✓ |
| SSM → Transformer encoder | ✗ | ✓ | ✓ | ✓ |

## 7. Today's Top Crawled Papers & Lab Releases

| # | Title | Authors & Lab/University | DOI / arXiv / Blog URL | Code | Why It Matters |
|---|---|---|---|---|---|
| 1 | Leveraging Lifelong Learning for Automated Vehicles with Biological Intelligence: Paradigm and Validation in Motion Fore | Zirui Li, Yunlong Lin, Haohan Yang et al. | [arXiv:2612.24736](https://arxiv.org/abs/2612.24736) | – | Uses multimodal transformer; touches smart & sustainable transportation (score 0.54). |
| 2 | A convolutional neural network approach for short-term meteorological disaster warning in power systems using multimodal | Changlong Gao, Saipeng Zhang, Yufeng Tai et al. | [doi:10.1504/ijetp.2028.10082865](https://doi.org/10.1504/ijetp.2028.10082865) | – | Uses multimodal transformer; touches ev charging-load forecasting & grid resilience (score 0.50). |
| 3 | Observation-Adaptive Spatiotemporal Positional Encoding: A State-Space Perspective | Tianyi Shi, Hangqun Cao, Yuhao Li et al. | [arXiv:2612.24951](https://arxiv.org/abs/2612.24951) | – | Uses state space model, transformer; touches smart & sustainable transportation (score 0.48). |
| 4 | World Model Planning for Autonomous Mobile Energy Storage in Distribution Network Restoration | Taoyuan Yu, Kui Wang, Jian Zhong et al. | [arXiv:2612.25117](https://arxiv.org/abs/2612.25117) | – | Uses state space model, llm agent; touches ev charging-load forecasting & grid resilience (score 0.48). |
| 5 | Highway electric vehicle charging load prediction considering dispatch feedback | Wen-Xiang Luo, Fang-Ming Deng, Ze-Wen Li et al. | [doi:10.1016/j.segan.2026.102670](https://www.semanticscholar.org/paper/d584d911b7030665d77987e41f9188f738c9beef) | – | Touches ev charging-load forecasting & grid resilience (score 0.48). |
| 6 | LLM-guided causal discovery for electric vehicle charging decisions in urban mobility systems | Tong-Tong Shi, Mei-Ting Tu, K. Strunz et al. | [doi:10.1016/j.trc.2026.106186](https://www.semanticscholar.org/paper/b8188ad7ef95c5ef053f66f25a05bc9c3f92e5f2) | – | Uses large language model; touches ev charging-load forecasting & grid resilience (score 0.45). |
| 7 | NVIDIA Nemotron 3.5 Decision Brings Fast, Accurate Decisions to AI Agents | Udi Karpas (NVIDIA) | [blog](https://developer.nvidia.com/blog/nvidia-nemotron-3-5-decision-brings-fast-accurate-decisions-to-ai-agents/) | – | From nvidia; uses llm agent; same-day lab release (score 0.44). |
| 8 | AI use is accelerating. So is the gap between companies. |  (OpenAI) | [blog](https://openai.com/index/enterprise-ai-in-2027) | – | From openai; uses llm agent; same-day lab release (score 0.44). |
| 9 | SEA: Stateful Execution Environment for Conversational Big Data Analytics | Rohit Kumar, Ajay Anil Kumar | [arXiv:2612.24641](https://arxiv.org/abs/2612.24641) | [GitHub](https://github.com/ajayanilkumar/SEA-Stateful-Execution-Environment-for-Conversational-Big-Data-Analytics) [HF](https://huggingface.co/datasets/ajay-anil-kumar/Globo-Mart) | Uses large language model, llm agent; code released (score 0.41). |
| 10 | Confidence-Routed Cascades From Encoders to Large Language Models for Fast Detection of Unsafe and Jailbreak Prompts | Abdulazeez Mohammed, Narin Bilal, Buse Yaren Kazangirler et al. | [arXiv:2612.24715](https://arxiv.org/abs/2612.24715) | – | Uses large language model; touches v2x / cyber-physical security; threat model: prompt injection / jailbreak (score 0.39). |
| 11 | Theta: A Foundation Model of Neural Networks | Boris Knyazev, Urban Lutz, Damian Falk et al. | [arXiv:2612.25075](https://arxiv.org/abs/2612.25075) | [GitHub](https://github.com/weightspacelabs/theta) [HF](https://huggingface.co/collections/weightspacelabs) | Uses foundation model, transformer; code released (score 0.39). |
| 12 | Training for Track & Field: A Benchmark of Machine-Learning-Based Track Finders in High-Luminosity LHC Conditions | Benjamin Huth, Daniel Murnane | [arXiv:2612.25133](https://arxiv.org/abs/2612.25133) | [GitHub](https://github.com/OpenDataDetector/Track-And-Field-Public) | Uses graph neural network, transformer; code released (score 0.38). |

## 8. Trend Radar

- **Emerging keyphrases:** language, learning, agents, training, data, control, memory, network, accuracy, error, benchmark, systems
- **Architectures today:** large language model (71), llm agent (22), multimodal transformer (19), transformer (16), reinforcement learning (15), state space model (7), foundation model (5), mixture of experts (5)
- **Threat models today:** prompt injection / jailbreak (3), spoofing / sybil (1)
- **Datasets mentioned:** INTERACTION (1), GloboMart (1), ColliderML (1), InferenceX (1)
- **Cluster** (189 papers): language, learning, agents, training, data, control
- **Stated limitations / future-work hooks:**
  - *Observation-Adaptive Spatiotemporal Positional Encoding: A State-Space Perspecti*: "A key limitation of using clock time is that the elapsed time does not necessarily reflect the magnitude of state changes in the physical system."
  - *Observation-Adaptive Spatiotemporal Positional Encoding: A State-Space Perspecti*: "To address this limitation, we introduce an intrinsic time coordinate whose increments depend on the magnitude of the system's own state changes."
  - *Predicting Reward Hacking in RLVR Requires Accounting for Gradient Geometry*: "Motivated by this limitation, we advocate for using information about the policy's gradient geometry to improve predictions."
  - *More Agents, More Echo: Why LLM Multi-Agent Systems Overlook What Only One Agent*: "We introduce a back-channel that makes holdings visible, so that each fact reaches the decision once: agents broadcast 8-byte fingerprints of their facts and relay only what some recipient lacks."
- **Ranked cross-domain gaps:**
  - state space model × V2X / cyber-physical security: score 5.539 (7 arch papers, 12 domain papers, 0 at the intersection)
  - foundation model × V2X / cyber-physical security: score 5.539 (5 arch papers, 12 domain papers, 0 at the intersection)
  - foundation model × EV charging-load forecasting & grid resilience: score 5.4 (5 arch papers, 9 domain papers, 0 at the intersection)
  - state space model × Predictive energy & emissions modeling: score 5.02 (7 arch papers, 3 domain papers, 0 at the intersection)
  - multimodal transformer × Predictive energy & emissions modeling: score 5.02 (19 arch papers, 3 domain papers, 0 at the intersection)

## 9. Copy-Paste LaTeX Publication Outline

```latex
\documentclass[journal]{IEEEtran}
\usepackage{amsmath,amssymb,booktabs,graphicx,algorithm,algpseudocode,hyperref}
\title{BEACONGUARD: Attack-Aware State-Space Forecasting with Language-Model Context for V2X Safety Messages under Prompt Injection}
\author{Author Names\thanks{Affiliations.}}
\begin{document}
\maketitle
\begin{abstract}
Cooperative driving depends on beacons that any compromised on-board unit can falsify. Detectors trained on fixed attack catalogues miss coordinated or slowly drifting attacks, and they rarely run within the latency budget of a safety application. Recent state space model work is aimed at language and generic benchmarks, not at the basic safety message stream under attack. Today's crawl surfaced "Observation-Adaptive Spatiotemporal Positional Encoding: A State-Space Perspective", which shows the state space model family moving fast. Of the 201 new papers we screened, none pairs state space models with V2X security. We propose BEACONGUARD. It couples a selective state-space (Mamba-style) encoder, which scans long histories in linear time with input-dependent state transitions, with an LLM-conditioned forecaster that conditions numeric forecasts on retrieved event descriptions. A residual-consistency head flags nodes whose readings stop agreeing with their graph neighbours, so the forecaster can down-weight them online. Training mixes clean data with prompt injection / jailbreak and spoofing / sybil perturbations drawn from an explicit threat model. The protocol uses VeReMi / VeReMi Extension and Car-Hacking Dataset (HCRL), compares against Mamba, S4 and PatchTST, and reports F1 / AUROC per attack class together with CRPS for probabilistic forecasts. If the hypothesis holds, operators get one model that forecasts and screens its own inputs. Short version: fewer silent failures. Code, attack scripts and splits will be public.
\end{abstract}
\begin{IEEEkeywords}
state space model, large language model, V2X security, prompt injection, robust forecasting, anomaly detection
\end{IEEEkeywords}

\section{Introduction}
% Motivation: V2X / cyber-physical security; gap: state space model x V2X / cyber-physical security under attack.
% Contributions (3 bullets): model, trust head + threat model, open benchmark protocol.
Recent work \cite{li2026leveraging,gao2028convolutional,shi2026observation,yu2026world,luo2027highway} ...

\section{Related Work}
\subsection{State Space Model for Forecasting}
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
  \State Temporal encoder: selective state-space (Mamba-style) encoder per node (scans long histories in linear time with input-dependent state transitions).
  \State Spatial mixer: LLM-conditioned forecaster (conditions numeric forecasts on retrieved event descriptions).
  \State Trust head: residual-consistency scorer s\_\omega comparing each node with its graph neighbours and its own forecast residual.
  \State Gated forecast: down-weight low-trust inputs; output multi-horizon quantiles.
  \State Adversarial curriculum: inner maximisation over prompt injection / jailbreak, spoofing / sybil with budget \epsilon ramp.
  \State Operator report: forecast, flagged nodes, and an attribution trace per alert.
\end{algorithmic}
\end{algorithm}

\section{Experimental Setup}
% Datasets: VeReMi / VeReMi Extension; Car-Hacking Dataset (HCRL); F2MD framework; Eclipse SUMO; ACN-Data (Caltech Adaptive Charging Network)
% Baselines: Mamba; S4; PatchTST; iTransformer; Time-Series-Library; Chronos
% Metrics: F1 / AUROC per attack class; detection latency (ms); false-alarm rate per 1k messages; robust accuracy under adaptive attacker; CRPS for probabilistic forecasts

\begin{table}[t]
\centering
\caption{Closest prior work vs.\ BEACONGUARD}
\begin{tabular}{p{2.6cm}p{2.6cm}p{2.6cm}}
\toprule
Prior work & What it does & Our difference \\
\midrule
    An Inline Control Architecture for Language Models in Intell (2026) & Vehicle-to-everything (V2X) systems increasingly incorporate large language models (LLMs)  & adds state space model, prompt injection / jailbreak, spoofing / sybil; joint SSM+LLM fore \\
    Ensemble Learning Framework for Anomaly Detection in Autonom (2025) & The inherent limitations of individual AI models underscore the need for robust anomaly de & adds large language model, state space model, prompt injection / jailbreak; targets V2X /  \\
    LLM and AI Agents for Autonomous Systems: A Survey of Applic (2026) & The rapid integration of Large Language Models (LLMs) into autonomous systems marks a sign & adds state space model, spoofing / sybil; joint SSM+LLM forecasting with an online trust h \\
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
@misc{li2026leveraging,
  title = {{Leveraging Lifelong Learning for Automated Vehicles with Biological Intelligence: Paradigm and Validation in Motion Forecasting}},
  author = {Zirui Li and Yunlong Lin and Haohan Yang and Xiaocong Zhao and Lei Yang and Chen Lv},
  year = {2026},
  eprint = {2612.24736},
  archivePrefix = {arXiv},
  howpublished = {arXiv cs.AI},
  url = {https://arxiv.org/abs/2612.24736}
}

@article{gao2028convolutional,
  title = {{A convolutional neural network approach for short-term meteorological disaster warning in power systems using multimodal weather and grid data}},
  author = {Changlong Gao and Saipeng Zhang and Yufeng Tai and Junbo Liu and Jingyao Luan and Chunshen Wang and Yufeng Liu},
  year = {2028},
  journal = {International Journal of Energy Technology and Policy},
  doi = {10.1504/ijetp.2028.10082865},
  url = {https://doi.org/10.1504/ijetp.2028.10082865}
}

@misc{shi2026observation,
  title = {{Observation-Adaptive Spatiotemporal Positional Encoding: A State-Space Perspective}},
  author = {Tianyi Shi and Hangqun Cao and Yuhao Li and Pheng-Ann Heng and Weitao Du and Shengchao Liu},
  year = {2026},
  eprint = {2612.24951},
  archivePrefix = {arXiv},
  howpublished = {arXiv cs.LG},
  url = {https://arxiv.org/abs/2612.24951}
}

@misc{yu2026world,
  title = {{World Model Planning for Autonomous Mobile Energy Storage in Distribution Network Restoration}},
  author = {Taoyuan Yu and Kui Wang and Jian Zhong and Zongdian Li and Tao Yu and Chen Chen},
  year = {2026},
  eprint = {2612.25117},
  archivePrefix = {arXiv},
  howpublished = {arXiv eess.SY},
  url = {https://arxiv.org/abs/2612.25117}
}

@article{luo2027highway,
  title = {{Highway electric vehicle charging load prediction considering dispatch feedback}},
  author = {Wen-Xiang Luo and Fang-Ming Deng and Ze-Wen Li and Han Zeng and Bao-Quan Wei and Ming-Jian Cui},
  year = {2027},
  journal = {Sustainable Energy, Grids and Networks},
  doi = {10.1016/j.segan.2026.102670},
  url = {https://www.semanticscholar.org/paper/d584d911b7030665d77987e41f9188f738c9beef}
}

@article{shi2027guided,
  title = {{LLM-guided causal discovery for electric vehicle charging decisions in urban mobility systems}},
  author = {Tong-Tong Shi and Mei-Ting Tu and K. Strunz and X. Chu and D. Gruyer and Ye Li},
  year = {2027},
  journal = {Transportation Research Part C: Emerging Technologies},
  doi = {10.1016/j.trc.2026.106186},
  url = {https://www.semanticscholar.org/paper/b8188ad7ef95c5ef053f66f25a05bc9c3f92e5f2}
}

@misc{karpas2026nvidia,
  title = {{NVIDIA Nemotron 3.5 Decision Brings Fast, Accurate Decisions to AI Agents}},
  author = {Udi Karpas},
  year = {2026},
  howpublished = {NVIDIA blog},
  url = {https://developer.nvidia.com/blog/nvidia-nemotron-3-5-decision-brings-fast-accurate-decisions-to-ai-agents/}
}

@misc{anon2026accelerating,
  title = {{AI use is accelerating. So is the gap between companies.}},
  author = {Anonymous},
  year = {2026},
  howpublished = {OpenAI blog},
  url = {https://openai.com/index/enterprise-ai-in-2027}
}

@misc{kumar2026stateful,
  title = {{SEA: Stateful Execution Environment for Conversational Big Data Analytics}},
  author = {Rohit Kumar and Ajay Anil Kumar},
  year = {2026},
  eprint = {2612.24641},
  archivePrefix = {arXiv},
  howpublished = {arXiv cs.AI},
  url = {https://arxiv.org/abs/2612.24641}
}

@misc{mohammed2026confidence,
  title = {{Confidence-Routed Cascades From Encoders to Large Language Models for Fast Detection of Unsafe and Jailbreak Prompts}},
  author = {Abdulazeez Mohammed and Narin Bilal and Buse Yaren Kazangirler and Alimata Olabissi and Dini Zinatou and Ammar Mohammed},
  year = {2026},
  eprint = {2612.24715},
  archivePrefix = {arXiv},
  howpublished = {arXiv cs.CR},
  url = {https://arxiv.org/abs/2612.24715}
}

@misc{knyazev2026theta,
  title = {{Theta: A Foundation Model of Neural Networks}},
  author = {Boris Knyazev and Urban Lutz and Damian Falk and David Jin and Aron Asefaw and Léo Meynent and Moritz Grävinghoff and Tobias Ettling and Konstantinos Tzevelekakis and Rico Städeli and Damian Borth},
  year = {2026},
  eprint = {2612.25075},
  archivePrefix = {arXiv},
  howpublished = {arXiv cs.LG},
  url = {https://arxiv.org/abs/2612.25075}
}

@misc{huth2026training,
  title = {{Training for Track \& Field: A Benchmark of Machine-Learning-Based Track Finders in High-Luminosity LHC Conditions}},
  author = {Benjamin Huth and Daniel Murnane},
  year = {2026},
  eprint = {2612.25133},
  archivePrefix = {arXiv},
  howpublished = {arXiv hep-ex},
  url = {https://arxiv.org/abs/2612.25133}
}

@misc{dewangan2026inline,
  title = {{An Inline Control Architecture for Language Models in Intelligent Transportation Systems}},
  author = {Narendra Kumar Dewangan and Mounira Msahli},
  year = {2026},
  howpublished = {arXiv},
  doi = {10.48550/arxiv.2608.04065},
  url = {https://arxiv.org/abs/2608.04065}
}

@article{nazat2025ensemble,
  title = {{Ensemble Learning Framework for Anomaly Detection in Autonomous Driving Systems}},
  author = {Sazid Nazat and Walaa M. Alayed and Lingxi Li and Mustafa Abdallah},
  year = {2025},
  journal = {Sensors},
  doi = {10.3390/s25165105},
  url = {https://doi.org/10.3390/s25165105}
}

@article{ferrag2026agents,
  title = {{LLM and AI Agents for Autonomous Systems: A Survey of Applications, Datasets, and Security Challenges}},
  author = {Mohamed Amine Ferrag and Abderrahmane Lakas and Norbert Tihanyi and Merouane Abdelkader Debbah},
  year = {2026},
  journal = {IEEE Open Journal of Intelligent Transportation Systems},
  doi = {10.1109/ojits.2026.3665677},
  url = {https://doi.org/10.1109/ojits.2026.3665677}
}
```

---
Machine-readable handoff: [`state/latest_plan.json`](https://raw.githubusercontent.com/faysalchowdhoury/scholar-radar/main/state/latest_plan.json). Figures/tables → `scholar-viz`; prose refinement → `scholar-humanize`.
