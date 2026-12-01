# Scholar Radar Daily Brief: 2026-12-01

> 113 new works screened (openalex: 24, arxiv: 113, semantic_scholar: 100, crossref: 50, rss: 6). Profile: *ML for Smart & Sustainable Transportation and Grid-Interactive Cyber-Physical Systems*. Gap selected: **foundation model × V2X / cyber-physical security** (gap score 5.294).

## 1. Working Title & Target Venues

**SENTRY-ST: Attack-Aware Foundation-Model Forecasting with Language-Model Context for V2X Safety Messages under Privacy Inference Attacks**

Target venues: IEEE S&P, ACM CCS, NDSS, IEEE T-ITS, IEEE Transactions on Smart Grid

## 2. Structured Abstract Draft

- **Background.** Cooperative driving depends on beacons that any compromised on-board unit can falsify. Detectors trained on fixed attack catalogues miss coordinated or slowly drifting attacks, and they rarely run within the latency budget of a safety application.
- **Gap.** Recent foundation model work is aimed at language and generic benchmarks, not at the basic safety message stream under attack. Today's crawl surfaced "SafeCasa: A Benchmark Dataset for Physical Safety in Household Robotic Manipulation", which shows the foundation model family moving fast. Of the 113 new papers we screened, none pairs foundation models with V2X security.
- **Method.** We propose SENTRY-ST. It couples a pretrained time-series foundation model with lightweight adapters, which reuses a model pretrained on billions of time points and adapts it with a few thousand parameters, with an LLM-conditioned forecaster that conditions numeric forecasts on retrieved event descriptions. A residual-consistency head flags nodes whose readings stop agreeing with their graph neighbours, so the forecaster can down-weight them online. Training mixes clean data with privacy inference and intrusion perturbations drawn from an explicit threat model.
- **Evaluation.** The protocol uses VeReMi / VeReMi Extension and Car-Hacking Dataset (HCRL), compares against Chronos, TimesFM and Moirai (uni2ts), and reports F1 / AUROC per attack class together with CRPS for probabilistic forecasts.
- **Contribution.** If the hypothesis holds, operators get one model that forecasts and screens its own inputs. Short version: fewer silent failures. Code, attack scripts and splits will be public.

**Full paragraph:**

Cooperative driving depends on beacons that any compromised on-board unit can falsify. Detectors trained on fixed attack catalogues miss coordinated or slowly drifting attacks, and they rarely run within the latency budget of a safety application. Recent foundation model work is aimed at language and generic benchmarks, not at the basic safety message stream under attack. Today's crawl surfaced "SafeCasa: A Benchmark Dataset for Physical Safety in Household Robotic Manipulation", which shows the foundation model family moving fast. Of the 113 new papers we screened, none pairs foundation models with V2X security. We propose SENTRY-ST. It couples a pretrained time-series foundation model with lightweight adapters, which reuses a model pretrained on billions of time points and adapts it with a few thousand parameters, with an LLM-conditioned forecaster that conditions numeric forecasts on retrieved event descriptions. A residual-consistency head flags nodes whose readings stop agreeing with their graph neighbours, so the forecaster can down-weight them online. Training mixes clean data with privacy inference and intrusion perturbations drawn from an explicit threat model. The protocol uses VeReMi / VeReMi Extension and Car-Hacking Dataset (HCRL), compares against Chronos, TimesFM and Moirai (uni2ts), and reports F1 / AUROC per attack class together with CRPS for probabilistic forecasts. If the hypothesis holds, operators get one model that forecasts and screens its own inputs. Short version: fewer silent failures. Code, attack scripts and splits will be public.

*Keywords:* foundation model, large language model, V2X security, privacy inference, robust forecasting, anomaly detection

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
6. Adversarial curriculum: inner maximisation over privacy inference, intrusion with budget $\epsilon$ ramp.
7. Operator report: forecast, flagged nodes, and an attribution trace per alert.

```text
telemetry + G_t ──► temporal encoder ──► spatial mixer ──► trust head ──► gated quantile forecast
                          ▲                                   │
                          └──── adversarial curriculum ◄──────┘ (inner max over threat set Δ)
```

## 5. Novelty Differentiation Table

Reverse-literature check (live, query: `foundation model large language model V2X security privacy inference robust forecasting anomaly detection`, 14 candidates). Minimum novelty distance: **0.963** → clear.

| # | Closest Prior Work | What It Does | Stated Gap | Our Proposed Method | Novelty Distance |
|---|---|---|---|---|---|
| 1 | [An Inline Control Architecture for Language Models in Intelligent Transportation Systems](https://arxiv.org/abs/2608.04065) (2026) | Vehicle-to-everything (V2X) systems increasingly incorporate large language models (LLMs) for semantic tasks such as message summarization, operator assistance, and decision support at roadside units and edge nodes | No stated limitation; method uses large language model | adds foundation model, privacy inference; joint TSFM+LLM forecasting with an online trust head trained against an explicit threat model | 0.963 |
| 2 | [FEDERATED LEARNING MODELS FOR PRIVACY-PRESERVING AI IN ENTERPRISE DECISION SYSTEMS](https://doi.org/10.63125/ry033286) (2025) | This systematic review examines the role of federated learning (FL) as a privacy-preserving paradigm for enterprise decision systems, synthesizing evidence from 187 peer-reviewed studies | No stated limitation; method uses federated learning | adds foundation model, large language model; targets V2X / cyber-physical security; joint TSFM+LLM forecasting with an online trust head trained against an explicit threat model | 0.978 |
| 3 | [Multi-Agent Embodied Autonomous Driving (MAEAD): From V2X Information Exchange to Shared W](https://arxiv.org/abs/2606.13840) (2026) | Autonomous driving is shifting from isolated vehicle intelligence toward multi-agent embodied systems that share perception, infer intent, and coordinate action under uncertainty | Foundation-model-based coordination also lacks verifiable real-time safety guarantees in open traffic. | adds foundation model, large language model, intrusion; joint TSFM+LLM forecasting with an online trust head trained against an explicit threat model | 0.983 |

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
| 1 | Bringing climate risk into focus with GenFocal |  (Google Research) | [blog](https://research.google/blog/bringing-climate-risk-into-focus-with-genfocal/) | – | From google research; touches predictive energy & emissions modeling; same-day lab release (score 0.44). |
| 2 | Netomi unlocks the agentic web for the enterprise |  (OpenAI) | [blog](https://openai.com/business/customer-stories/netomi-2026) | – | From openai; uses llm agent; same-day lab release (score 0.44). |
| 3 | Smart Biz iT builds a cyber coach for small businesses with dots |  (OpenAI) | [blog](https://openai.com/business/customer-stories/smart-biz-it-dots) | – | From openai; same-day lab release (score 0.42). |
| 4 | VeSGA: Microsecond, Microjoule Hyperdimensional Graph Classification through Algorithm-Hardware Co-Design | Ahmad Tahmasivand, Hamed Poursiami, Guojing Cong et al. | [arXiv:2611.38453](https://arxiv.org/abs/2611.38453) | – | Uses graph neural network; touches predictive energy & emissions modeling (score 0.40). |
| 5 | Detecting Security Threats from Logon Data: A Technical Framework for Baseline-Relative Anomaly Detection with Expert-De | Naga Lakshmi Subha Pavan Kumar Ghantasala, Saibala Lakkaraju, Srinivas Chava et al. | [arXiv:2611.38480](https://arxiv.org/abs/2611.38480) | – | Touches v2x / cyber-physical security; threat model: intrusion (score 0.40). |
| 6 | Forgotten, or just hidden? Stress testing how AI models unlearn | Ayush Gupta, Hima Varshini Surisetty Surisetty, Sreevidya Bollineni, Varad Ingale, Tuhina Tripathi, Abhishek Lalwani, Somya Chatterjee, Sadid Hasan (Microsoft Research) | [blog](https://www.microsoft.com/en-us/research/blog/forgotten-or-just-hidden-stress-testing-how-ai-models-unlearn/) | – | From microsoft research; same-day lab release (score 0.38). |
| 7 | Post-Train NVIDIA Nemotron 3.5 Super VL for Specialized Computer-Use Agents | Chris Alexiuk (NVIDIA) | [blog](https://developer.nvidia.com/blog/post-train-nvidia-nemotron-3-5-super-vl-for-specialized-computer-use-agents/) | – | From nvidia; same-day lab release (score 0.38). |
| 8 | Literal Integrity Is Not Semantic Integrity: How Unrelated Notes Reverse Authorized AI Actions | Edward Y. Chang, Ethan Chang (Stanford University) | [doi:10.5281/zenodo.24641419](https://doi.org/10.5281/zenodo.24641419) | – | From stanford university; uses llm agent (score 0.37). |
| 9 | One Checkpoint for Every Quantizer: Format Lock-In and Zero-Drift Preparation of Open-Weight Releases | Armin Stamate, Jacob Aronow (Stanford University) | [doi:10.5281/zenodo.24665149](https://doi.org/10.5281/zenodo.24665149) | – | From stanford university; uses large language model (score 0.36). |
| 10 | Fitting Bayesian stable isotope mixing models in under a second with prior-data fitted networks | Andrew C. Parnell, Richard Inger, Brice X. Semmens et al. | [arXiv:2611.38583](https://arxiv.org/abs/2611.38583) | [GitHub](https://github.com/andrewcparnell/MixSIARPFN) | Uses transformer; code released (score 0.36). |
| 11 | Mining and Simulating Engineer Workflows for Agentic CAD Modeling | Sunqi Fan, Runqi Yin, Lingshan Chen et al. | [arXiv:2611.38444](https://arxiv.org/abs/2611.38444) | [GitHub](https://github.com/workflowcad/Workflow-CAD) | Uses large language model, llm agent; code released (score 0.35). |
| 12 | SLAI T-Rex-V2: Full-Stack Post-Training, RL Infrastructure, and Agentic Modeling for Operations Research on Ascend Super | SLAI AI Training Platform Team, Xuhui Chen, Sihang Chen et al. | [arXiv:2611.38571](https://arxiv.org/abs/2611.38571) | – | Uses llm agent, mixture of experts; touches smart & sustainable transportation (score 0.35). |

## 8. Trend Radar

- **Emerging keyphrases:** data, learning, control, training, agents, accuracy, policy, trained, neural, agentic, four, analysis
- **Architectures today:** large language model (32), llm agent (16), reinforcement learning (10), transformer (7), multimodal transformer (7), foundation model (4), mixture of experts (3), graph neural network (2)
- **Threat models today:** privacy inference (3), intrusion (1), prompt injection / jailbreak (1)
- **Datasets mentioned:** CAD Modeling (1), Aerial ObjectNav (1), Avila (1), MAGIC (1), Dry Bean (1)
- **Cluster** (111 papers): data, learning, control, training, agents, accuracy
- **Stated limitations / future-work hooks:**
  - *Fitting Bayesian stable isotope mixing models in under a second with prior-data *: "MixSIAR fits each model by Markov chain Monte Carlo (MCMC), which takes minutes to hours and often fails to converge at standard run lengths."
  - *Mining and Simulating Engineer Workflows for Agentic CAD Modeling*: "To overcome these limitations, we present Workflow-CAD, a closed-loop agentic CAD modeling system whose action space consists of engineer-level workflows extracted from massive feature trees and assembly relations."
  - *GUIOpsBench: Evaluating Multimodal Agents on GUI-Centric Cloud Operations*: "Evaluations of seven proprietary and open-source models reveal substantial limitations in domain-specific understanding and precise visual interaction."
  - *SafeCasa: A Benchmark Dataset for Physical Safety in Household Robotic Manipulat*: "However, the remaining gap on the Policy-Rollout test set shows that physical safety reasoning remains challenging, positioning SafeCasa as a useful benchmark for evaluating safety-aware embodied foundation models."
- **Ranked cross-domain gaps:**
  - foundation model × V2X / cyber-physical security: score 5.294 (4 arch papers, 7 domain papers, 0 at the intersection)
  - multimodal transformer × V2X / cyber-physical security: score 5.294 (7 arch papers, 7 domain papers, 0 at the intersection)
  - foundation model × EV charging-load forecasting & grid resilience: score 5.02 (4 arch papers, 3 domain papers, 0 at the intersection)
  - foundation model × Predictive energy & emissions modeling: score 5.02 (4 arch papers, 3 domain papers, 0 at the intersection)
  - multimodal transformer × EV charging-load forecasting & grid resilience: score 5.02 (7 arch papers, 3 domain papers, 0 at the intersection)

## 9. Copy-Paste LaTeX Publication Outline

```latex
\documentclass[journal]{IEEEtran}
\usepackage{amsmath,amssymb,booktabs,graphicx,algorithm,algpseudocode,hyperref}
\title{SENTRY-ST: Attack-Aware Foundation-Model Forecasting with Language-Model Context for V2X Safety Messages under Privacy Inference Attacks}
\author{Author Names\thanks{Affiliations.}}
\begin{document}
\maketitle
\begin{abstract}
Cooperative driving depends on beacons that any compromised on-board unit can falsify. Detectors trained on fixed attack catalogues miss coordinated or slowly drifting attacks, and they rarely run within the latency budget of a safety application. Recent foundation model work is aimed at language and generic benchmarks, not at the basic safety message stream under attack. Today's crawl surfaced "SafeCasa: A Benchmark Dataset for Physical Safety in Household Robotic Manipulation", which shows the foundation model family moving fast. Of the 113 new papers we screened, none pairs foundation models with V2X security. We propose SENTRY-ST. It couples a pretrained time-series foundation model with lightweight adapters, which reuses a model pretrained on billions of time points and adapts it with a few thousand parameters, with an LLM-conditioned forecaster that conditions numeric forecasts on retrieved event descriptions. A residual-consistency head flags nodes whose readings stop agreeing with their graph neighbours, so the forecaster can down-weight them online. Training mixes clean data with privacy inference and intrusion perturbations drawn from an explicit threat model. The protocol uses VeReMi / VeReMi Extension and Car-Hacking Dataset (HCRL), compares against Chronos, TimesFM and Moirai (uni2ts), and reports F1 / AUROC per attack class together with CRPS for probabilistic forecasts. If the hypothesis holds, operators get one model that forecasts and screens its own inputs. Short version: fewer silent failures. Code, attack scripts and splits will be public.
\end{abstract}
\begin{IEEEkeywords}
foundation model, large language model, V2X security, privacy inference, robust forecasting, anomaly detection
\end{IEEEkeywords}

\section{Introduction}
% Motivation: V2X / cyber-physical security; gap: foundation model x V2X / cyber-physical security under attack.
% Contributions (3 bullets): model, trust head + threat model, open benchmark protocol.
Recent work \cite{anon2026bringing,anon2026netomi,anon2026smart,tahmasivand2026vesga,ghantasala2026detecting} ...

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

\section{Method: SENTRY-ST}
\begin{algorithm}[t]
\caption{SENTRY-ST training loop}
\begin{algorithmic}[1]
  \State Ingest: windowed telemetry (basic safety message stream) + road/feeder graph snapshot G\_t.
  \State Temporal encoder: pretrained time-series foundation model with lightweight adapters per node (reuses a model pretrained on billions of time points and adapts it with a few thousand parameters).
  \State Spatial mixer: LLM-conditioned forecaster (conditions numeric forecasts on retrieved event descriptions).
  \State Trust head: residual-consistency scorer s\_\omega comparing each node with its graph neighbours and its own forecast residual.
  \State Gated forecast: down-weight low-trust inputs; output multi-horizon quantiles.
  \State Adversarial curriculum: inner maximisation over privacy inference, intrusion with budget \epsilon ramp.
  \State Operator report: forecast, flagged nodes, and an attribution trace per alert.
\end{algorithmic}
\end{algorithm}

\section{Experimental Setup}
% Datasets: VeReMi / VeReMi Extension; Car-Hacking Dataset (HCRL); F2MD framework; Eclipse SUMO; ACN-Data (Caltech Adaptive Charging Network)
% Baselines: Chronos; TimesFM; Moirai (uni2ts); Time-Series-Library
% Metrics: F1 / AUROC per attack class; detection latency (ms); false-alarm rate per 1k messages; robust accuracy under adaptive attacker; CRPS for probabilistic forecasts

\begin{table}[t]
\centering
\caption{Closest prior work vs.\ SENTRY-ST}
\begin{tabular}{p{2.6cm}p{2.6cm}p{2.6cm}}
\toprule
Prior work & What it does & Our difference \\
\midrule
    An Inline Control Architecture for Language Models in Intell (2026) & Vehicle-to-everything (V2X) systems increasingly incorporate large language models (LLMs)  & adds foundation model, privacy inference; joint TSFM+LLM forecasting with an online trust  \\
    FEDERATED LEARNING MODELS FOR PRIVACY-PRESERVING AI IN ENTER (2025) & This systematic review examines the role of federated learning (FL) as a privacy-preservin & adds foundation model, large language model; targets V2X / cyber-physical security; joint  \\
    Multi-Agent Embodied Autonomous Driving (MAEAD): From V2X In (2026) & Autonomous driving is shifting from isolated vehicle intelligence toward multi-agent embod & adds foundation model, large language model, intrusion; joint TSFM+LLM forecasting with an \\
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
@misc{anon2026bringing,
  title = {{Bringing climate risk into focus with GenFocal}},
  author = {Anonymous},
  year = {2026},
  howpublished = {Google Research blog},
  url = {https://research.google/blog/bringing-climate-risk-into-focus-with-genfocal/}
}

@misc{anon2026netomi,
  title = {{Netomi unlocks the agentic web for the enterprise}},
  author = {Anonymous},
  year = {2026},
  howpublished = {OpenAI blog},
  url = {https://openai.com/business/customer-stories/netomi-2026}
}

@misc{anon2026smart,
  title = {{Smart Biz iT builds a cyber coach for small businesses with dots}},
  author = {Anonymous},
  year = {2026},
  howpublished = {OpenAI blog},
  url = {https://openai.com/business/customer-stories/smart-biz-it-dots}
}

@misc{tahmasivand2026vesga,
  title = {{VeSGA: Microsecond, Microjoule Hyperdimensional Graph Classification through Algorithm-Hardware Co-Design}},
  author = {Ahmad Tahmasivand and Hamed Poursiami and Guojing Cong and Catherine Schuman and Gina Adam and Thomas Potok and Khaled N. Khasawneh and Maryam Parsa},
  year = {2026},
  eprint = {2611.38453},
  archivePrefix = {arXiv},
  howpublished = {arXiv cs.AR},
  url = {https://arxiv.org/abs/2611.38453}
}

@misc{ghantasala2026detecting,
  title = {{Detecting Security Threats from Logon Data: A Technical Framework for Baseline-Relative Anomaly Detection with Expert-Derived Threat Tagging in SaaS Systems}},
  author = {Naga Lakshmi Subha Pavan Kumar Ghantasala and Saibala Lakkaraju and Srinivas Chava and Kristine Wetch and Moshe Adam Van Berg and Elvis Dang and Vamsi Kadiyala and Satish Raj Katakam},
  year = {2026},
  eprint = {2611.38480},
  archivePrefix = {arXiv},
  howpublished = {arXiv cs.CR},
  url = {https://arxiv.org/abs/2611.38480}
}

@misc{hasan2026forgotten,
  title = {{Forgotten, or just hidden? Stress testing how AI models unlearn}},
  author = {Ayush Gupta, Hima Varshini Surisetty Surisetty, Sreevidya Bollineni, Varad Ingale, Tuhina Tripathi, Abhishek Lalwani, Somya Chatterjee, Sadid Hasan},
  year = {2026},
  howpublished = {Microsoft Research blog},
  url = {https://www.microsoft.com/en-us/research/blog/forgotten-or-just-hidden-stress-testing-how-ai-models-unlearn/}
}

@misc{alexiuk2026post,
  title = {{Post-Train NVIDIA Nemotron 3.5 Super VL for Specialized Computer-Use Agents}},
  author = {Chris Alexiuk},
  year = {2026},
  howpublished = {NVIDIA blog},
  url = {https://developer.nvidia.com/blog/post-train-nvidia-nemotron-3-5-super-vl-for-specialized-computer-use-agents/}
}

@article{chang2026literal,
  title = {{Literal Integrity Is Not Semantic Integrity: How Unrelated Notes Reverse Authorized AI Actions}},
  author = {Edward Y. Chang and Ethan Chang},
  year = {2026},
  journal = {Zenodo (CERN European Organization for Nuclear Research)},
  doi = {10.5281/zenodo.24641419},
  url = {https://doi.org/10.5281/zenodo.24641419}
}

@article{stamate2026checkpoint,
  title = {{One Checkpoint for Every Quantizer: Format Lock-In and Zero-Drift Preparation of Open-Weight Releases}},
  author = {Armin Stamate and Jacob Aronow},
  year = {2026},
  journal = {Zenodo (CERN European Organization for Nuclear Research)},
  doi = {10.5281/zenodo.24665149},
  url = {https://doi.org/10.5281/zenodo.24665149}
}

@misc{parnell2026fitting,
  title = {{Fitting Bayesian stable isotope mixing models in under a second with prior-data fitted networks}},
  author = {Andrew C. Parnell and Richard Inger and Brice X. Semmens and Eric J. Ward and Andrew L. Jackson and Brian C. Stock},
  year = {2026},
  eprint = {2611.38583},
  archivePrefix = {arXiv},
  howpublished = {arXiv stat.AP},
  url = {https://arxiv.org/abs/2611.38583}
}

@misc{fan2026mining,
  title = {{Mining and Simulating Engineer Workflows for Agentic CAD Modeling}},
  author = {Sunqi Fan and Runqi Yin and Lingshan Chen and Zhiguang Liu and Yongming Rao and Qunce Xu and Shi-Min Hu},
  year = {2026},
  eprint = {2611.38444},
  archivePrefix = {arXiv},
  howpublished = {arXiv cs.AI},
  url = {https://arxiv.org/abs/2611.38444}
}

@misc{team2026slai,
  title = {{SLAI T-Rex-V2: Full-Stack Post-Training, RL Infrastructure, and Agentic Modeling for Operations Research on Ascend SuperPOD}},
  author = {SLAI AI Training Platform Team and Xuhui Chen and Sihang Chen and Tianxiang Fang and Wenlong Jin and Weiyan Kong and Jiajun Liu and Zhengxuan Lu and Zhuohan Wang and Jinmin Xiang and Yucheng Xie and Mingzhe Yang and others},
  year = {2026},
  eprint = {2611.38571},
  archivePrefix = {arXiv},
  howpublished = {arXiv cs.CL},
  url = {https://arxiv.org/abs/2611.38571}
}

@misc{dewangan2026inline,
  title = {{An Inline Control Architecture for Language Models in Intelligent Transportation Systems}},
  author = {Narendra Kumar Dewangan and Mounira Msahli},
  year = {2026},
  howpublished = {arXiv},
  doi = {10.48550/arxiv.2608.04065},
  url = {https://arxiv.org/abs/2608.04065}
}

@misc{management2025federated,
  title = {{FEDERATED LEARNING MODELS FOR PRIVACY-PRESERVING AI IN ENTERPRISE DECISION SYSTEMS}},
  author = {Master in Project Management and Md Mohaiminul Hasan},
  year = {2025},
  howpublished = {Online},
  doi = {10.63125/ry033286},
  url = {https://doi.org/10.63125/ry033286}
}

@misc{s2026multi,
  title = {{Multi-Agent Embodied Autonomous Driving (MAEAD): From V2X Information Exchange to Shared World Models}},
  author = {Hu S and Zhengru Fang and Yihang Tao and Zihan Fang and Yiqin Deng and Yuguang Michael Fang},
  year = {2026},
  howpublished = {arXiv},
  doi = {10.48550/arxiv.2606.13840},
  url = {https://arxiv.org/abs/2606.13840}
}
```

---
Machine-readable handoff: [`state/latest_plan.json`](https://raw.githubusercontent.com/faysalchowdhoury/scholar-radar/main/state/latest_plan.json). Figures/tables → `scholar-viz`; prose refinement → `scholar-humanize`.
