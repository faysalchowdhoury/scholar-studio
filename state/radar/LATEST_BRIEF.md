# Scholar Radar Daily Brief: 2026-12-08

> 114 new works screened (openalex: 18, arxiv: 99, semantic_scholar: 100, crossref: 50, rss: 3). Profile: *ML for Smart & Sustainable Transportation and Grid-Interactive Cyber-Physical Systems*. Gap selected: **foundation model × V2X / cyber-physical security** (gap score 5.662).

## 1. Working Title & Target Venues

**AEGIS-ST: Attack-Aware Foundation-Model Forecasting with Language-Model Context for V2X Safety Messages under Network Intrusions**

Target venues: IEEE S&P, ACM CCS, NDSS, IEEE T-ITS, IEEE Transactions on Smart Grid

## 2. Structured Abstract Draft

- **Background.** Cooperative driving depends on beacons that any compromised on-board unit can falsify. Detectors trained on fixed attack catalogues miss coordinated or slowly drifting attacks, and they rarely run within the latency budget of a safety application.
- **Gap.** Recent foundation model work is aimed at language and generic benchmarks, not at the basic safety message stream under attack. Today's crawl surfaced "The AI Factory Survey: Scale-Up, Scale-Out, and Scale-Across via Infrastructure–Algorithm Co-Design for Trilli" (Google DeepMind), which shows the foundation model family moving fast. Of the 114 new papers we screened, none pairs foundation models with V2X security.
- **Method.** We propose AEGIS-ST. It couples a pretrained time-series foundation model with lightweight adapters, which reuses a model pretrained on billions of time points and adapts it with a few thousand parameters, with an LLM-conditioned forecaster that conditions numeric forecasts on retrieved event descriptions. A residual-consistency head flags nodes whose readings stop agreeing with their graph neighbours, so the forecaster can down-weight them online. Training mixes clean data with intrusion and data poisoning / backdoor perturbations drawn from an explicit threat model.
- **Evaluation.** The protocol uses VeReMi / VeReMi Extension and Car-Hacking Dataset (HCRL), compares against Chronos, TimesFM and Moirai (uni2ts), and reports F1 / AUROC per attack class together with CRPS for probabilistic forecasts.
- **Contribution.** If the hypothesis holds, operators get one model that forecasts and screens its own inputs. Short version: fewer silent failures. Code, attack scripts and splits will be public.

**Full paragraph:**

Cooperative driving depends on beacons that any compromised on-board unit can falsify. Detectors trained on fixed attack catalogues miss coordinated or slowly drifting attacks, and they rarely run within the latency budget of a safety application. Recent foundation model work is aimed at language and generic benchmarks, not at the basic safety message stream under attack. Today's crawl surfaced "The AI Factory Survey: Scale-Up, Scale-Out, and Scale-Across via Infrastructure–Algorithm Co-Design for Trilli" (Google DeepMind), which shows the foundation model family moving fast. Of the 114 new papers we screened, none pairs foundation models with V2X security. We propose AEGIS-ST. It couples a pretrained time-series foundation model with lightweight adapters, which reuses a model pretrained on billions of time points and adapts it with a few thousand parameters, with an LLM-conditioned forecaster that conditions numeric forecasts on retrieved event descriptions. A residual-consistency head flags nodes whose readings stop agreeing with their graph neighbours, so the forecaster can down-weight them online. Training mixes clean data with intrusion and data poisoning / backdoor perturbations drawn from an explicit threat model. The protocol uses VeReMi / VeReMi Extension and Car-Hacking Dataset (HCRL), compares against Chronos, TimesFM and Moirai (uni2ts), and reports F1 / AUROC per attack class together with CRPS for probabilistic forecasts. If the hypothesis holds, operators get one model that forecasts and screens its own inputs. Short version: fewer silent failures. Code, attack scripts and splits will be public.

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
6. Adversarial curriculum: inner maximisation over intrusion, data poisoning / backdoor with budget $\epsilon$ ramp.
7. Operator report: forecast, flagged nodes, and an attribution trace per alert.

```text
telemetry + G_t ──► temporal encoder ──► spatial mixer ──► trust head ──► gated quantile forecast
                          ▲                                   │
                          └──── adversarial curriculum ◄──────┘ (inner max over threat set Δ)
```

## 5. Novelty Differentiation Table

Reverse-literature check (live, query: `foundation model large language model V2X security intrusion robust forecasting anomaly detection`, 14 candidates). Minimum novelty distance: **0.968** → clear.

| # | Closest Prior Work | What It Does | Stated Gap | Our Proposed Method | Novelty Distance |
|---|---|---|---|---|---|
| 1 | [An Inline Control Architecture for Language Models in Intelligent Transportation Systems](https://arxiv.org/abs/2608.04065) (2026) | Vehicle-to-everything (V2X) systems increasingly incorporate large language models (LLMs) for semantic tasks such as message summarization, operator assistance, and decision support at roadside units and edge nodes | No stated limitation; method uses large language model | adds foundation model, data poisoning / backdoor; joint TSFM+LLM forecasting with an online trust head trained against an explicit threat model | 0.968 |
| 2 | [A Scalable Hierarchical Intrusion Detection System for Internet of Vehicles](https://doi.org/10.1109/jiot.2025.3590966) (2025) | Due to its nature of dynamic, mobility, and wireless data transfer, the Internet of Vehicles (IoV) is susceptible to a wide range of cyber threats, including spoofing, Distributed Denial of Service (DDoS) attacks, and m… | Considering the resource limitations of Edge nodes, we employ the Boruta feature selection method to reduce data dimensionality and enhance processing efficiency. | adds foundation model, large language model, data poisoning / backdoor; targets V2X / cyber-physical security; joint TSFM+LLM forecasting with an online trust head trained against an explicit threat model | 0.97 |
| 3 | [Mastering Intrusion Detection for Cybersecurity](https://doi.org/10.5772/intechopen.1005986) (2025) | In a digital age marked by increasingly sophisticated cyber threats, Mastering Intrusion Detection for Cybersecurity offers a vital, up-to-date guide for researchers, cybersecurity professionals, and advanced learners s… | No stated limitation; method uses a conventional pipeline | adds foundation model, large language model, data poisoning / backdoor; targets V2X / cyber-physical security; joint TSFM+LLM forecasting with an online trust head trained against an explicit threat model | 0.976 |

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
| 1 | The impact of electric tariffs on medium- and heavy-duty vehicle electrification | Elisheba Spiller, Ruolin Zhang, Elizabeth Stein et al. (UIUC) | [doi:10.1016/j.trip.2026.102394](https://doi.org/10.1016/j.trip.2026.102394) | – | From uiuc; touches ev charging-load forecasting & grid resilience (score 0.54). |
| 2 | A state-of-the-art review of electric vehicle load forecasting and charging schedule optimization | Rahul Sagwal, Janakarajan Ramkumar, Sri Niwas Singh | [doi:10.1016/j.epsr.2026.114711](https://doi.org/10.1016/j.epsr.2026.114711) | – | Touches ev charging-load forecasting & grid resilience (score 0.53). |
| 3 | Meta Is Contributing Velox to the Linux Foundation |  (Meta FAIR) | [blog](https://engineering.fb.com/2026/12/07/open-source/meta-is-contributing-velox-to-the-linux-foundation/) | [GitHub](https://github.com/velox-foundation/velox) | From meta fair; code released; same-day lab release (score 0.48). |
| 4 | Detecting and locating false data injection attacks in smart grids: A sparrow search algorithm-optimized dual-channel de | Xin-Yu Wang, Ya-Tao Zhang, Xiao-Yuan Luo et al. | [doi:10.1016/j.ress.2026.113095](https://www.semanticscholar.org/paper/59e64e626fa38aa295d1bc8d4603d328e4aa9e73) | – | Touches ev charging-load forecasting & grid resilience; threat model: false data injection (score 0.47). |
| 5 | From Domain Expertise to AI Agents: Scaling Ads Inference Fleet Optimization at Meta |  (Meta FAIR) | [blog](https://engineering.fb.com/2026/12/07/ml-applications/from-domain-expertise-to-ai-agents-scaling-ads-inference-fleet-optimization-at-meta/) | – | From meta fair; uses llm agent; same-day lab release (score 0.44). |
| 6 | The AI Factory Survey: Scale-Up, Scale-Out, and Scale-Across via Infrastructure–Algorithm Co-Design for Trillion-Paramet | Samantha Condessa, Katharine Schmidtke, Isabela Albuquerque et al. (Google DeepMind, NVIDIA) | [doi:10.5281/zenodo.24908212](https://doi.org/10.5281/zenodo.24908212) | – | From google deepmind, nvidia; uses foundation model, llm agent (score 0.43). |
| 7 | Lightweight intrusion detection for vehicular networks via heterogeneous spatial-semantic feature fusion | Shao-Qiang Wang, Long Chen, Lei Kang et al. | [doi:10.1016/j.adhoc.2026.104454](https://www.semanticscholar.org/paper/8d2936d9fa0ffabf85e8d96eb2bd48e8a45f31c3) | – | Touches v2x / cyber-physical security; threat model: intrusion (score 0.42). |
| 8 | Time-to-aging-failure prediction of software systems via multi-scale spatio-temporal graph learning and frequency-domain | Kai Jia, Yang-Xiao Gong, Ming Hui et al. | [doi:10.1016/j.jss.2026.113070](https://www.semanticscholar.org/paper/78c365034ffa6632e877282ff137248a07d4355c) | – | Uses temporal graph network, transformer; touches smart & sustainable transportation (score 0.42). |
| 9 | STGRL: Spatio-Temporal graph link prediction based on group reinforcement learning | Peng You, Xiao-Hu Zhao | [doi:10.1016/j.ins.2026.124341](https://www.semanticscholar.org/paper/87177085744013eed5f7678e746dac5cbe5400f5) | – | Uses temporal graph network, reinforcement learning; touches smart & sustainable transportation (score 0.41). |
| 10 | Techno-economic assessment of solar photovoltaic and battery storage configurations to maximise savings and the resilien | Obinna Eloagu, Satvir Singh, Alan Brent | [doi:10.1016/j.ref.2026.100985](https://doi.org/10.1016/j.ref.2026.100985) | – | Touches ev charging-load forecasting & grid resilience (score 0.40). |
| 11 | Rapid generative design of task-tailored manipulators | Jonathan Külz, Sehoon Ha, Matthias Althoff (Georgia Tech) | [doi:10.1177/02783649261507695](https://doi.org/10.1177/02783649261507695) | – | From georgia tech; uses transformer (score 0.39). |
| 12 | How the AIs Kill | Chris Jay Hoofnagle (UC Berkeley) | [doi:10.55574/haup4301](https://doi.org/10.55574/haup4301) | – | From uc berkeley; touches smart & sustainable transportation (score 0.39). |

## 8. Trend Radar

- **Emerging keyphrases:** learning, foundation, data, agents, prediction, detection, systems, language, network, training, error, evaluation
- **Architectures today:** large language model (28), llm agent (15), foundation model (15), multimodal transformer (9), transformer (8), reinforcement learning (8), mixture of experts (3), diffusion model (3)
- **Threat models today:** intrusion (5), data poisoning / backdoor (2), false data injection (1), spoofing / sybil (1)
- **Datasets mentioned:** Imagenet-100 (1), English-Chinese (1), DAGPap24 (1), Chrome (1), Earnings2Insights (1)
- **Cluster** (111 papers): learning, foundation, data, agents, prediction, detection
- **Stated limitations / future-work hooks:**
  - *Rapid generative design of task-tailored manipulators*: "This often leads to suboptimal performance, as general-purpose designs fail to exploit particularities of tasks."
  - *Physics-guided machine-learning prediction of spontaneous energy localization in*: "The localization site is fixed by the initial state, so prediction is limited by measurement precision, not by chaos."
  - *GameRecon: Benchmarking and Advancing Interactive World Reconstruction through R*: "To address these limitations, we propose ReconEvolve-rsi, a recursive self-improvement framework that operates without updating model weights."
  - *Integrating Public Key Cryptography into IEEE C37.118 for Secure Synchrophasors*: "This paper integrates public key cryptography (PKC) into the C37.118 session-establishment phase, confining costly asymmetric operations to a one-time handshake and using symmetric encryption for the high-rate data strea"
- **Ranked cross-domain gaps:**
  - foundation model × V2X / cyber-physical security: score 5.662 (15 arch papers, 15 domain papers, 0 at the intersection)
  - multimodal transformer × EV charging-load forecasting & grid resilience: score 5.4 (9 arch papers, 9 domain papers, 0 at the intersection)
  - multimodal transformer × Predictive energy & emissions modeling: score 5.02 (9 arch papers, 3 domain papers, 0 at the intersection)
  - temporal graph network × V2X / cyber-physical security: score 4.662 (2 arch papers, 15 domain papers, 0 at the intersection)
  - state space model × Smart & sustainable transportation: score 4.662 (2 arch papers, 15 domain papers, 0 at the intersection)

## 9. Copy-Paste LaTeX Publication Outline

```latex
\documentclass[journal]{IEEEtran}
\usepackage{amsmath,amssymb,booktabs,graphicx,algorithm,algpseudocode,hyperref}
\title{AEGIS-ST: Attack-Aware Foundation-Model Forecasting with Language-Model Context for V2X Safety Messages under Network Intrusions}
\author{Author Names\thanks{Affiliations.}}
\begin{document}
\maketitle
\begin{abstract}
Cooperative driving depends on beacons that any compromised on-board unit can falsify. Detectors trained on fixed attack catalogues miss coordinated or slowly drifting attacks, and they rarely run within the latency budget of a safety application. Recent foundation model work is aimed at language and generic benchmarks, not at the basic safety message stream under attack. Today's crawl surfaced "The AI Factory Survey: Scale-Up, Scale-Out, and Scale-Across via Infrastructure–Algorithm Co-Design for Trilli" (Google DeepMind), which shows the foundation model family moving fast. Of the 114 new papers we screened, none pairs foundation models with V2X security. We propose AEGIS-ST. It couples a pretrained time-series foundation model with lightweight adapters, which reuses a model pretrained on billions of time points and adapts it with a few thousand parameters, with an LLM-conditioned forecaster that conditions numeric forecasts on retrieved event descriptions. A residual-consistency head flags nodes whose readings stop agreeing with their graph neighbours, so the forecaster can down-weight them online. Training mixes clean data with intrusion and data poisoning / backdoor perturbations drawn from an explicit threat model. The protocol uses VeReMi / VeReMi Extension and Car-Hacking Dataset (HCRL), compares against Chronos, TimesFM and Moirai (uni2ts), and reports F1 / AUROC per attack class together with CRPS for probabilistic forecasts. If the hypothesis holds, operators get one model that forecasts and screens its own inputs. Short version: fewer silent failures. Code, attack scripts and splits will be public.
\end{abstract}
\begin{IEEEkeywords}
foundation model, large language model, V2X security, intrusion, robust forecasting, anomaly detection
\end{IEEEkeywords}

\section{Introduction}
% Motivation: V2X / cyber-physical security; gap: foundation model x V2X / cyber-physical security under attack.
% Contributions (3 bullets): model, trust head + threat model, open benchmark protocol.
Recent work \cite{spiller2026impact,sagwal2027state,anon2026meta,wang2027detecting,anon2026domain} ...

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

\section{Method: AEGIS-ST}
\begin{algorithm}[t]
\caption{AEGIS-ST training loop}
\begin{algorithmic}[1]
  \State Ingest: windowed telemetry (basic safety message stream) + road/feeder graph snapshot G\_t.
  \State Temporal encoder: pretrained time-series foundation model with lightweight adapters per node (reuses a model pretrained on billions of time points and adapts it with a few thousand parameters).
  \State Spatial mixer: LLM-conditioned forecaster (conditions numeric forecasts on retrieved event descriptions).
  \State Trust head: residual-consistency scorer s\_\omega comparing each node with its graph neighbours and its own forecast residual.
  \State Gated forecast: down-weight low-trust inputs; output multi-horizon quantiles.
  \State Adversarial curriculum: inner maximisation over intrusion, data poisoning / backdoor with budget \epsilon ramp.
  \State Operator report: forecast, flagged nodes, and an attribution trace per alert.
\end{algorithmic}
\end{algorithm}

\section{Experimental Setup}
% Datasets: VeReMi / VeReMi Extension; Car-Hacking Dataset (HCRL); F2MD framework; Eclipse SUMO; ACN-Data (Caltech Adaptive Charging Network)
% Baselines: Chronos; TimesFM; Moirai (uni2ts); Time-Series-Library
% Metrics: F1 / AUROC per attack class; detection latency (ms); false-alarm rate per 1k messages; robust accuracy under adaptive attacker; CRPS for probabilistic forecasts

\begin{table}[t]
\centering
\caption{Closest prior work vs.\ AEGIS-ST}
\begin{tabular}{p{2.6cm}p{2.6cm}p{2.6cm}}
\toprule
Prior work & What it does & Our difference \\
\midrule
    An Inline Control Architecture for Language Models in Intell (2026) & Vehicle-to-everything (V2X) systems increasingly incorporate large language models (LLMs)  & adds foundation model, data poisoning / backdoor; joint TSFM+LLM forecasting with an onlin \\
    A Scalable Hierarchical Intrusion Detection System for Inter (2025) & Due to its nature of dynamic, mobility, and wireless data transfer, the Internet of Vehicl & adds foundation model, large language model, data poisoning / backdoor; targets V2X / cybe \\
    Mastering Intrusion Detection for Cybersecurity (2025) & In a digital age marked by increasingly sophisticated cyber threats, Mastering Intrusion D & adds foundation model, large language model, data poisoning / backdoor; targets V2X / cybe \\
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
@article{spiller2026impact,
  title = {{The impact of electric tariffs on medium- and heavy-duty vehicle electrification}},
  author = {Elisheba Spiller and Ruolin Zhang and Elizabeth Stein and Eleftheria Kontou and Alexander Yoshizumi},
  year = {2026},
  journal = {Transportation Research Interdisciplinary Perspectives},
  doi = {10.1016/j.trip.2026.102394},
  url = {https://doi.org/10.1016/j.trip.2026.102394}
}

@article{sagwal2027state,
  title = {{A state-of-the-art review of electric vehicle load forecasting and charging schedule optimization}},
  author = {Rahul Sagwal and Janakarajan Ramkumar and Sri Niwas Singh},
  year = {2027},
  journal = {Electric Power Systems Research},
  doi = {10.1016/j.epsr.2026.114711},
  url = {https://doi.org/10.1016/j.epsr.2026.114711}
}

@misc{anon2026meta,
  title = {{Meta Is Contributing Velox to the Linux Foundation}},
  author = {Anonymous},
  year = {2026},
  howpublished = {Meta FAIR blog},
  url = {https://engineering.fb.com/2026/12/07/open-source/meta-is-contributing-velox-to-the-linux-foundation/}
}

@article{wang2027detecting,
  title = {{Detecting and locating false data injection attacks in smart grids: A sparrow search algorithm-optimized dual-channel deep learning approach}},
  author = {Xin-Yu Wang and Ya-Tao Zhang and Xiao-Yuan Luo and Xin-Ping Guan},
  year = {2027},
  journal = {Reliability Engineering \& System Safety},
  doi = {10.1016/j.ress.2026.113095},
  url = {https://www.semanticscholar.org/paper/59e64e626fa38aa295d1bc8d4603d328e4aa9e73}
}

@misc{anon2026domain,
  title = {{From Domain Expertise to AI Agents: Scaling Ads Inference Fleet Optimization at Meta}},
  author = {Anonymous},
  year = {2026},
  howpublished = {Meta FAIR blog},
  url = {https://engineering.fb.com/2026/12/07/ml-applications/from-domain-expertise-to-ai-agents-scaling-ads-inference-fleet-optimization-at-meta/}
}

@article{condessa2026factory,
  title = {{The AI Factory Survey: Scale-Up, Scale-Out, and Scale-Across via Infrastructure–Algorithm Co-Design for Trillion-Parameter Foundation Models}},
  author = {Samantha Condessa and Katharine Schmidtke and Isabela Albuquerque and Sergei K. Turitsyn and James Harley and Abhinava Sadasivarao and Pedro Freire},
  year = {2026},
  journal = {Zenodo (CERN European Organization for Nuclear Research)},
  doi = {10.5281/zenodo.24908212},
  url = {https://doi.org/10.5281/zenodo.24908212}
}

@article{wang2027lightweight,
  title = {{Lightweight intrusion detection for vehicular networks via heterogeneous spatial-semantic feature fusion}},
  author = {Shao-Qiang Wang and Long Chen and Lei Kang and Yi-Zhe Wang and Yin-Fei Dai},
  year = {2027},
  journal = {Ad hoc networks},
  doi = {10.1016/j.adhoc.2026.104454},
  url = {https://www.semanticscholar.org/paper/8d2936d9fa0ffabf85e8d96eb2bd48e8a45f31c3}
}

@article{jia2027time,
  title = {{Time-to-aging-failure prediction of software systems via multi-scale spatio-temporal graph learning and frequency-domain transformer}},
  author = {Kai Jia and Yang-Xiao Gong and Ming Hui and Jian-Wen Xiang and Chen Zhang and E. Vicario},
  year = {2027},
  journal = {Journal of Systems and Software},
  doi = {10.1016/j.jss.2026.113070},
  url = {https://www.semanticscholar.org/paper/78c365034ffa6632e877282ff137248a07d4355c}
}

@article{you2027stgrl,
  title = {{STGRL: Spatio-Temporal graph link prediction based on group reinforcement learning}},
  author = {Peng You and Xiao-Hu Zhao},
  year = {2027},
  journal = {Information Sciences},
  doi = {10.1016/j.ins.2026.124341},
  url = {https://www.semanticscholar.org/paper/87177085744013eed5f7678e746dac5cbe5400f5}
}

@article{eloagu2027techno,
  title = {{Techno-economic assessment of solar photovoltaic and battery storage configurations to maximise savings and the resilience of an industrial facility under block tariff pricing and insecure grid supply}},
  author = {Obinna Eloagu and Satvir Singh and Alan Brent},
  year = {2027},
  journal = {Renewable Energy Focus},
  doi = {10.1016/j.ref.2026.100985},
  url = {https://doi.org/10.1016/j.ref.2026.100985}
}

@article{klz2026rapid,
  title = {{Rapid generative design of task-tailored manipulators}},
  author = {Jonathan Külz and Sehoon Ha and Matthias Althoff},
  year = {2026},
  journal = {The International Journal of Robotics Research},
  doi = {10.1177/02783649261507695},
  url = {https://doi.org/10.1177/02783649261507695}
}

@article{hoofnagle2026kill,
  title = {{How the AIs Kill}},
  author = {Chris Jay Hoofnagle},
  year = {2026},
  journal = {International Journal of Law Ethics and Technology},
  doi = {10.55574/haup4301},
  url = {https://doi.org/10.55574/haup4301}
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

@article{bhardwaj2025mastering,
  title = {{Mastering Intrusion Detection for Cybersecurity}},
  author = {Akashdeep Bhardwaj},
  year = {2025},
  journal = {IntechOpen eBooks},
  doi = {10.5772/intechopen.1005986},
  url = {https://doi.org/10.5772/intechopen.1005986}
}
```

---
Machine-readable handoff: [`state/latest_plan.json`](https://raw.githubusercontent.com/faysalchowdhoury/scholar-radar/main/state/latest_plan.json). Figures/tables → `scholar-viz`; prose refinement → `scholar-humanize`.
