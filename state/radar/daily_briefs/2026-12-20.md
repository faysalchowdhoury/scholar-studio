# Scholar Radar Daily Brief: 2026-12-20

> 40 new works screened (openalex: 103, arxiv: 200, semantic_scholar: 100, crossref: 50, rss: 19). Profile: *ML for Smart & Sustainable Transportation and Grid-Interactive Cyber-Physical Systems*. Gap selected: **foundation model × Smart & sustainable transportation** (gap score 5.171).

## 1. Working Title & Target Venues

**TRACE-ST: Attack-Aware Foundation-Model Forecasting with Language-Model Context for Network Traffic under False Data Injection**

Target venues: IEEE T-ITS, KDD, NeurIPS, Transportation Research Part C, IEEE S&P, ACM CCS

## 2. Structured Abstract Draft

- **Background.** Road-network forecasting models are evaluated on a handful of small benchmarks and break when sensors churn, the graph changes, or the model must transfer to a new city.
- **Gap.** Recent foundation model work is aimed at language and generic benchmarks, not at the sensor-level traffic state under attack. Today's crawl surfaced "Faster, lighter, better: compressed earth observation foundation models" (Amazon Science), which shows the foundation model family moving fast. Of the 40 new papers we screened, none pairs foundation models with network traffic.
- **Method.** We propose TRACE-ST. It couples a pretrained time-series foundation model with lightweight adapters, which reuses a model pretrained on billions of time points and adapts it with a few thousand parameters, with an LLM-conditioned forecaster that conditions numeric forecasts on retrieved event descriptions. A residual-consistency head flags nodes whose readings stop agreeing with their graph neighbours, so the forecaster can down-weight them online. Training mixes clean data with false data injection and spoofing / sybil perturbations drawn from an explicit threat model.
- **Evaluation.** The protocol uses METR-LA / PEMS-BAY and LargeST, compares against Chronos, TimesFM and Moirai (uni2ts), and reports MAE / RMSE / MAPE at 15/30/60 min together with detection latency (ms).
- **Contribution.** If the hypothesis holds, operators get one model that forecasts and screens its own inputs. Short version: fewer silent failures. Code, attack scripts and splits will be public.

**Full paragraph:**

Road-network forecasting models are evaluated on a handful of small benchmarks and break when sensors churn, the graph changes, or the model must transfer to a new city. Recent foundation model work is aimed at language and generic benchmarks, not at the sensor-level traffic state under attack. Today's crawl surfaced "Faster, lighter, better: compressed earth observation foundation models" (Amazon Science), which shows the foundation model family moving fast. Of the 40 new papers we screened, none pairs foundation models with network traffic. We propose TRACE-ST. It couples a pretrained time-series foundation model with lightweight adapters, which reuses a model pretrained on billions of time points and adapts it with a few thousand parameters, with an LLM-conditioned forecaster that conditions numeric forecasts on retrieved event descriptions. A residual-consistency head flags nodes whose readings stop agreeing with their graph neighbours, so the forecaster can down-weight them online. Training mixes clean data with false data injection and spoofing / sybil perturbations drawn from an explicit threat model. The protocol uses METR-LA / PEMS-BAY and LargeST, compares against Chronos, TimesFM and Moirai (uni2ts), and reports MAE / RMSE / MAPE at 15/30/60 min together with detection latency (ms). If the hypothesis holds, operators get one model that forecasts and screens its own inputs. Short version: fewer silent failures. Code, attack scripts and splits will be public.

*Keywords:* foundation model, large language model, network traffic, false data injection, robust forecasting, anomaly detection

## 3. Problem Statement & Notation

Given a dynamic graph $G_t$ and a possibly manipulated history $\tilde{X}$, learn $f_\theta$ that forecasts sensor-level traffic state over horizon $H$ while producing per-node trust scores $s_\omega$, such that worst-case error under the threat set $\Delta$ stays within a factor $(1+\kappa)$ of clean error and detection latency stays below a safety budget $\tau$.

```latex
G_t = (\mathcal{V}, \mathcal{E}_t, \mathbf{A}_t)\ \text{dynamic graph of } N=|\mathcal{V}| \text{ nodes (stations / vehicles / sensors)}
\mathbf{X}_{t-L+1:t} \in \mathbb{R}^{N \times L \times F}\ \text{observed history},\ \mathbf{Y}_{t+1:t+H} \in \mathbb{R}^{N \times H}\ \text{targets}
\tilde{\mathbf{X}} = \mathbf{X} + \boldsymbol{\delta},\ \|\boldsymbol{\delta}\|_{p} \le \epsilon,\ \boldsymbol{\delta} \in \Delta_{\text{threat}}\ \text{(adversarial manipulation)}
f_\theta = h_\phi \circ g_\psi\ \text{with temporal encoder } g_\psi \text{ and graph mixer } h_\phi;\ s_\omega(\tilde{\mathbf{X}}) \in [0,1]^N\ \text{trust scores}
\min_\theta \ \mathbb{E}_{(\mathbf{X},\mathbf{Y})}\Big[\max_{\boldsymbol{\delta}\in\Delta}\ \ell\big(f_\theta(\tilde{\mathbf{X}} \odot s_\omega),\mathbf{Y}\big)\Big] + \lambda\, \mathcal{L}_{\text{detect}}(s_\omega)
```

## 4. Proposed System Architecture / Algorithm Pipeline

1. Ingest: windowed telemetry (sensor-level traffic state) + road/feeder graph snapshot $G_t$.
2. Temporal encoder: pretrained time-series foundation model with lightweight adapters per node (reuses a model pretrained on billions of time points and adapts it with a few thousand parameters).
3. Spatial mixer: LLM-conditioned forecaster (conditions numeric forecasts on retrieved event descriptions).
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

Reverse-literature check (live, query: `foundation model large language model network traffic false data injection robust forecasting anomaly detection`, 15 candidates). Minimum novelty distance: **0.942** → clear.

| # | Closest Prior Work | What It Does | Stated Gap | Our Proposed Method | Novelty Distance |
|---|---|---|---|---|---|
| 1 | [A Physics-Informed Context-Aware Approach for Anomaly Detection in Tele-Driving Operations](https://doi.org/10.1109/access.2025.3618211) (2025) | Tele-operated driving (ToD) systems are special types of cyber-physical systems (CPSs) where the operator remotely controls the steering, acceleration, and braking actions of the vehicle | No stated limitation; method uses physics-informed neural network | adds foundation model, large language model, spoofing / sybil; targets Smart & sustainable transportation; joint TSFM+LLM forecasting with an online trust head trained against an explicit threat model | 0.942 |
| 2 | [Smart grid false data injection detection through federated learning with deep learning mo](https://doi.org/10.5267/j.dsl.2026.2.004) (2026) | The security of smart grids is seriously threatened by false data injection (FDI) attacks | No stated limitation; method uses federated learning | adds foundation model, large language model, spoofing / sybil; joint TSFM+LLM forecasting with an online trust head trained against an explicit threat model | 0.948 |
| 3 | [Big Data-Driven Detection of False Data Injection Attacks in Smart Meters](https://doi.org/10.1109/access.2021.3122009) (2021) | Today’s energy resources are closer to consumers thanks to sustainable energy and advanced metering infrastructure (AMI), such as smart meters | No stated limitation; method uses a conventional pipeline | adds foundation model, large language model, spoofing / sybil; joint TSFM+LLM forecasting with an online trust head trained against an explicit threat model | 0.955 |

## 6. Datasets, Baselines, Metrics & Ablation Matrix

**Open datasets / simulators**

- [METR-LA / PEMS-BAY](https://github.com/liyaguang/DCRNN): loop-detector speed benchmarks
- [LargeST](https://github.com/liuxu77/LargeST): 8,600-sensor California benchmark
- [Eclipse SUMO](https://github.com/eclipse-sumo/sumo): counterfactual scenario generation
- [VeReMi / VeReMi Extension](https://veremi-dataset.github.io/): V2X misbehavior (position/speed falsification, Sybil, DoS)

**Open-source baselines**

- [Chronos](https://github.com/amazon-science/chronos-forecasting)
- [TimesFM](https://github.com/google-research/timesfm)
- [Moirai (uni2ts)](https://github.com/SalesforceAIResearch/uni2ts)
- [Time-Series-Library](https://github.com/thuml/Time-Series-Library)

**Metrics:** MAE / RMSE / MAPE at 15/30/60 min; transfer error to unseen city; inference latency per graph; detection latency (ms)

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
| 1 | Optimal planning of off-grid renewable electric vehicle charging stations based on demand side management and smart char | A. Khazali, Y. Al-Wreikat, E. Fraser et al. | [doi:10.1016/j.est.2026.125753](https://www.semanticscholar.org/paper/90a1308ea1b3ce601cc7fb8f304d8d2a49da2b04) | – | Touches ev charging-load forecasting & grid resilience (score 0.59). |
| 2 | The Jacobian Energy Deficit in Generative Modeling | Konpat Preechakul, Jorge Diaz Chao, Donghoon Ahn et al. (UC Berkeley) | [doi:10.48550/arxiv.2612.27729](https://arxiv.org/abs/2612.27729) | – | From uc berkeley; uses multimodal transformer (score 0.50). |
| 3 | RigiTree: Pose-Free 4D Reconstruction of Dynamic Urban Scenes from a Moving Camera Rig | Vladislav Lomtev, Denys Nartsev, Marc Pollefeys et al. (Microsoft Research, ETH Zurich) | [doi:10.48550/arxiv.2612.27727](https://arxiv.org/abs/2612.27727) | [GitHub](https://github.com/Irautak/Panoramic_rec4D) | From microsoft research, eth zurich; touches smart & sustainable transportation; code released (score 0.50). |
| 4 | Mitigating Early-Turn Credit Failure in Agentic RL via Rollout-Free Reattribution | Xuyuan Liu, Yeon Seonwoo, Limeng Cui et al. (Amazon Science) | [doi:10.48550/arxiv.2612.28717](https://arxiv.org/abs/2612.28717) | – | From amazon science; uses large language model, llm agent; touches smart & sustainable transportation (score 0.49). |
| 5 | MetaGrail: An Agent Guardrail via Meta-Reasoning over Meta-Knowledge | Weidi Luo, Tianao Song, Hao Li et al. (UIUC) | [doi:10.48550/arxiv.2612.28644](https://arxiv.org/abs/2612.28644) | – | From uiuc; uses large language model, llm agent; touches v2x / cyber-physical security (score 0.46). |
| 6 | Filling survey gaps in food security monitoring with spatio-temporal additive Gaussian process models | Emma Kopp, Sahoko Ishida, Rebecca Leygonie et al. (University of Oxford) | [doi:10.1038/s41598-026-84339-9](https://doi.org/10.1038/s41598-026-84339-9) | – | From university of oxford; touches smart & sustainable transportation (score 0.44). |
| 7 | When Should an LLM Web-Attack Detector Raise an Alert, and When Should It Be Asked? | Lim Kenny (Carnegie Mellon University) | [doi:10.5281/zenodo.25418769](https://doi.org/10.5281/zenodo.25418769) | – | From carnegie mellon university; uses large language model; touches v2x / cyber-physical security (score 0.44). |
| 8 | Frontier Vision-Language Models Exhibit Jagged Performance Across Varied Representations of the Same Task | Pranav Guruprasad, Arushi Jain, Sean Rivera et al. (Georgia Tech) | [doi:10.48550/arxiv.2612.28098](https://arxiv.org/abs/2612.28098) | – | From georgia tech; uses large language model, llm agent; touches smart & sustainable transportation (score 0.43). |
| 9 | A Compiler for Position-independent KV Cache Reuse | Leonardo Cano, Jacob LoRocco, Hendrik Strobelt et al. (IBM Research) | [doi:10.48550/arxiv.2612.28635](https://arxiv.org/abs/2612.28635) | – | From ibm research; uses large language model (score 0.43). |
| 10 | Faster, lighter, better: compressed earth observation foundation models | Mengting Ai, Alice L. Fan, Xinrui He et al. (Amazon Science, UIUC) | [doi:10.48550/arxiv.2612.28965](https://arxiv.org/abs/2612.28965) | – | From amazon science, uiuc; uses foundation model (score 0.43). |
| 11 | Introduction to the Embodied Artificial Intelligence in Cyber-Physical Systems: Algorithms, Computing Systems, Applicati | Shaoshan Liu, Vijay Janapa Reddi, Xue Liu et al. (Georgia Tech) | [doi:10.1145/3874845](https://doi.org/10.1145/3874845) | – | From georgia tech; touches v2x / cyber-physical security (score 0.41). |
| 12 | Training at the Capability Frontier: Self-Improving Search Agents via Policy-Guided Task Synthesis | Siqi Miao, Xuehan Xiong, Youbao Tang et al. (Google Research, Georgia Tech) | [doi:10.48550/arxiv.2612.28290](https://arxiv.org/abs/2612.28290) | – | From google research, georgia tech; uses llm agent (score 0.40). |

## 8. Trend Radar

- **Emerging keyphrases:** control, training, data, learning, planning, video, world, accuracy, agents, better, latent, test
- **Architectures today:** large language model (10), llm agent (5), multimodal transformer (3), transformer (3), reinforcement learning (2), foundation model (2)
- **Threat models today:** –
- **Datasets mentioned:** CARLA (1), HoloAssist (1), Financial PhraseBank (1)
- **Cluster** (37 papers): control, training, data, learning, planning, video
- **Stated limitations / future-work hooks:**
  - *MetaGrail: An Agent Guardrail via Meta-Reasoning over Meta-Knowledge*: "Existing approaches do not yet meet all three requirements."
  - *Training at the Capability Frontier: Self-Improving Search Agents via Policy-Gui*: "Developing these skills, however, requires repeated, potentially costly searches and questions that remain challenging as the agent improves."
  - *What Context Matters for LLM-Based AR Task Guidance? A Controlled Empirical Stud*: "Without knowledge of a user's ongoing actions, task progress, or surrounding context, LLMs can only produce generic responses, a crucial limitation for augmented reality (AR) assistance and training applications, where u"
  - *Language-Guided Manipulation Planning with Implicit and Explicit Specifications*: "Recent work has used language models (LMs) for both planning and preference reasoning, yet problem formulations seldom make this distinction explicit, and planning under both remains challenging due to costly judgments."
- **Ranked cross-domain gaps:**
  - foundation model × Smart & sustainable transportation: score 5.171 (2 arch papers, 5 domain papers, 0 at the intersection)
  - foundation model × V2X / cyber-physical security: score 5.02 (2 arch papers, 3 domain papers, 0 at the intersection)
  - multimodal transformer × V2X / cyber-physical security: score 5.02 (3 arch papers, 3 domain papers, 0 at the intersection)
  - foundation model × EV charging-load forecasting & grid resilience: score 4.8 (2 arch papers, 1 domain papers, 0 at the intersection)
  - multimodal transformer × EV charging-load forecasting & grid resilience: score 4.8 (3 arch papers, 1 domain papers, 0 at the intersection)

## 9. Copy-Paste LaTeX Publication Outline

```latex
\documentclass[journal]{IEEEtran}
\usepackage{amsmath,amssymb,booktabs,graphicx,algorithm,algpseudocode,hyperref}
\title{TRACE-ST: Attack-Aware Foundation-Model Forecasting with Language-Model Context for Network Traffic under False Data Injection}
\author{Author Names\thanks{Affiliations.}}
\begin{document}
\maketitle
\begin{abstract}
Road-network forecasting models are evaluated on a handful of small benchmarks and break when sensors churn, the graph changes, or the model must transfer to a new city. Recent foundation model work is aimed at language and generic benchmarks, not at the sensor-level traffic state under attack. Today's crawl surfaced "Faster, lighter, better: compressed earth observation foundation models" (Amazon Science), which shows the foundation model family moving fast. Of the 40 new papers we screened, none pairs foundation models with network traffic. We propose TRACE-ST. It couples a pretrained time-series foundation model with lightweight adapters, which reuses a model pretrained on billions of time points and adapts it with a few thousand parameters, with an LLM-conditioned forecaster that conditions numeric forecasts on retrieved event descriptions. A residual-consistency head flags nodes whose readings stop agreeing with their graph neighbours, so the forecaster can down-weight them online. Training mixes clean data with false data injection and spoofing / sybil perturbations drawn from an explicit threat model. The protocol uses METR-LA / PEMS-BAY and LargeST, compares against Chronos, TimesFM and Moirai (uni2ts), and reports MAE / RMSE / MAPE at 15/30/60 min together with detection latency (ms). If the hypothesis holds, operators get one model that forecasts and screens its own inputs. Short version: fewer silent failures. Code, attack scripts and splits will be public.
\end{abstract}
\begin{IEEEkeywords}
foundation model, large language model, network traffic, false data injection, robust forecasting, anomaly detection
\end{IEEEkeywords}

\section{Introduction}
% Motivation: Smart \& sustainable transportation; gap: foundation model x Smart \& sustainable transportation under attack.
% Contributions (3 bullets): model, trust head + threat model, open benchmark protocol.
Recent work \cite{khazali2027optimal,preechakul2026jacobian,lomtev2026rigitree,liu2026mitigating,luo2026metagrail} ...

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

\section{Method: TRACE-ST}
\begin{algorithm}[t]
\caption{TRACE-ST training loop}
\begin{algorithmic}[1]
  \State Ingest: windowed telemetry (sensor-level traffic state) + road/feeder graph snapshot G\_t.
  \State Temporal encoder: pretrained time-series foundation model with lightweight adapters per node (reuses a model pretrained on billions of time points and adapts it with a few thousand parameters).
  \State Spatial mixer: LLM-conditioned forecaster (conditions numeric forecasts on retrieved event descriptions).
  \State Trust head: residual-consistency scorer s\_\omega comparing each node with its graph neighbours and its own forecast residual.
  \State Gated forecast: down-weight low-trust inputs; output multi-horizon quantiles.
  \State Adversarial curriculum: inner maximisation over false data injection, spoofing / sybil with budget \epsilon ramp.
  \State Operator report: forecast, flagged nodes, and an attribution trace per alert.
\end{algorithmic}
\end{algorithm}

\section{Experimental Setup}
% Datasets: METR-LA / PEMS-BAY; LargeST; Eclipse SUMO; VeReMi / VeReMi Extension
% Baselines: Chronos; TimesFM; Moirai (uni2ts); Time-Series-Library
% Metrics: MAE / RMSE / MAPE at 15/30/60 min; transfer error to unseen city; inference latency per graph; detection latency (ms)

\begin{table}[t]
\centering
\caption{Closest prior work vs.\ TRACE-ST}
\begin{tabular}{p{2.6cm}p{2.6cm}p{2.6cm}}
\toprule
Prior work & What it does & Our difference \\
\midrule
    A Physics-Informed Context-Aware Approach for Anomaly Detect (2025) & Tele-operated driving (ToD) systems are special types of cyber-physical systems (CPSs) whe & adds foundation model, large language model, spoofing / sybil; targets Smart \& sustainable \\
    Smart grid false data injection detection through federated  (2026) & The security of smart grids is seriously threatened by false data injection (FDI) attacks & adds foundation model, large language model, spoofing / sybil; joint TSFM+LLM forecasting  \\
    Big Data-Driven Detection of False Data Injection Attacks in (2021) & Today’s energy resources are closer to consumers thanks to sustainable energy and advanced & adds foundation model, large language model, spoofing / sybil; joint TSFM+LLM forecasting  \\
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
@article{khazali2027optimal,
  title = {{Optimal planning of off-grid renewable electric vehicle charging stations based on demand side management and smart charging}},
  author = {A. Khazali and Y. Al-Wreikat and E. Fraser and S. Sharkh and Richard G. Wills and A. Cruden},
  year = {2027},
  journal = {Journal of Energy Storage},
  doi = {10.1016/j.est.2026.125753},
  url = {https://www.semanticscholar.org/paper/90a1308ea1b3ce601cc7fb8f304d8d2a49da2b04}
}

@misc{preechakul2026jacobian,
  title = {{The Jacobian Energy Deficit in Generative Modeling}},
  author = {Konpat Preechakul and Jorge Diaz Chao and Donghoon Ahn and Runqian Wang and A. Sophia Koepke and Nicolas Dufour and Alexei A. Efros},
  year = {2026},
  eprint = {2612.27729},
  archivePrefix = {arXiv},
  howpublished = {arXiv},
  doi = {10.48550/arxiv.2612.27729},
  url = {https://arxiv.org/abs/2612.27729}
}

@misc{lomtev2026rigitree,
  title = {{RigiTree: Pose-Free 4D Reconstruction of Dynamic Urban Scenes from a Moving Camera Rig}},
  author = {Vladislav Lomtev and Denys Nartsev and Marc Pollefeys and Xi Wang},
  year = {2026},
  eprint = {2612.27727},
  archivePrefix = {arXiv},
  howpublished = {arXiv},
  doi = {10.48550/arxiv.2612.27727},
  url = {https://arxiv.org/abs/2612.27727}
}

@misc{liu2026mitigating,
  title = {{Mitigating Early-Turn Credit Failure in Agentic RL via Rollout-Free Reattribution}},
  author = {Xuyuan Liu and Yeon Seonwoo and Limeng Cui and Tianyu Cao and Duanshun Li and Zhenyu Liao and Sheikh Muhammad Sarwar and Haiyang Zhang and Yujun Yan},
  year = {2026},
  eprint = {2612.28717},
  archivePrefix = {arXiv},
  howpublished = {arXiv},
  doi = {10.48550/arxiv.2612.28717},
  url = {https://arxiv.org/abs/2612.28717}
}

@misc{luo2026metagrail,
  title = {{MetaGrail: An Agent Guardrail via Meta-Reasoning over Meta-Knowledge}},
  author = {Weidi Luo and Tianao Song and Hao Li and Xiaogeng Liu and Zixin Rao and Qiming Zhang and Yutao Wu and Zhaorun Chen and Mengqi Liao and Jooyoung Kim and Le Guan and Ning Zhang and others},
  year = {2026},
  eprint = {2612.28644},
  archivePrefix = {arXiv},
  howpublished = {arXiv},
  doi = {10.48550/arxiv.2612.28644},
  url = {https://arxiv.org/abs/2612.28644}
}

@article{kopp2026filling,
  title = {{Filling survey gaps in food security monitoring with spatio-temporal additive Gaussian process models}},
  author = {Emma Kopp and Sahoko Ishida and Rebecca Leygonie and Francesca Panero},
  year = {2026},
  journal = {Scientific Reports},
  doi = {10.1038/s41598-026-84339-9},
  url = {https://doi.org/10.1038/s41598-026-84339-9}
}

@article{kenny2026when,
  title = {{When Should an LLM Web-Attack Detector Raise an Alert, and When Should It Be Asked?}},
  author = {Lim Kenny},
  year = {2026},
  journal = {Zenodo (CERN European Organization for Nuclear Research)},
  doi = {10.5281/zenodo.25418769},
  url = {https://doi.org/10.5281/zenodo.25418769}
}

@misc{guruprasad2026frontier,
  title = {{Frontier Vision-Language Models Exhibit Jagged Performance Across Varied Representations of the Same Task}},
  author = {Pranav Guruprasad and Arushi Jain and Sean Rivera and Helen Lu and Brayan Njoroge and Harshvardhan Sikka},
  year = {2026},
  eprint = {2612.28098},
  archivePrefix = {arXiv},
  howpublished = {arXiv},
  doi = {10.48550/arxiv.2612.28098},
  url = {https://arxiv.org/abs/2612.28098}
}

@misc{cano2026compiler,
  title = {{A Compiler for Position-independent KV Cache Reuse}},
  author = {Leonardo Cano and Jacob LoRocco and Hendrik Strobelt and Armando Solar-Lezama and Nathan Fulton},
  year = {2026},
  eprint = {2612.28635},
  archivePrefix = {arXiv},
  howpublished = {arXiv},
  doi = {10.48550/arxiv.2612.28635},
  url = {https://arxiv.org/abs/2612.28635}
}

@misc{ai2026faster,
  title = {{Faster, lighter, better: compressed earth observation foundation models}},
  author = {Mengting Ai and Alice L. Fan and Xinrui He and Xinyu He and Sirui Chen and Yikun Han and Maggie Zarekarizi and Kommy Weldemariam and Hanghang Tong and Jingrui He},
  year = {2026},
  eprint = {2612.28965},
  archivePrefix = {arXiv},
  howpublished = {arXiv},
  doi = {10.48550/arxiv.2612.28965},
  url = {https://arxiv.org/abs/2612.28965}
}

@article{liu2026introduction,
  title = {{Introduction to the Embodied Artificial Intelligence in Cyber-Physical Systems: Algorithms, Computing Systems, Applications, and Trustworthiness}},
  author = {Shaoshan Liu and Vijay Janapa Reddi and Xue Liu and Arijit Raychowdhury and Jean‐Luc Gaudiot},
  year = {2026},
  journal = {ACM Transactions on Cyber-Physical Systems},
  doi = {10.1145/3874845},
  url = {https://doi.org/10.1145/3874845}
}

@misc{miao2026training,
  title = {{Training at the Capability Frontier: Self-Improving Search Agents via Policy-Guided Task Synthesis}},
  author = {Siqi Miao and Xuehan Xiong and Youbao Tang and Bo Wu and Pan Li and Ting Yu},
  year = {2026},
  eprint = {2612.28290},
  archivePrefix = {arXiv},
  howpublished = {arXiv},
  doi = {10.48550/arxiv.2612.28290},
  url = {https://arxiv.org/abs/2612.28290}
}

@article{ghosh2025physics,
  title = {{A Physics-Informed Context-Aware Approach for Anomaly Detection in Tele-Driving Operations Under False Data Injection Attacks}},
  author = {Subhadip Ghosh and Aydin Zaboli and Junho Hong and Jaerock Kwon},
  year = {2025},
  journal = {IEEE Access},
  doi = {10.1109/access.2025.3618211},
  url = {https://doi.org/10.1109/access.2025.3618211}
}

@article{alshamasi2026smart,
  title = {{Smart grid false data injection detection through federated learning with deep learning models}},
  author = {Raseel Z. Alshamasi and Dina M. Ibrahim},
  year = {2026},
  journal = {Decision Science Letters},
  doi = {10.5267/j.dsl.2026.2.004},
  url = {https://doi.org/10.5267/j.dsl.2026.2.004}
}

@article{unal2021data,
  title = {{Big Data-Driven Detection of False Data Injection Attacks in Smart Meters}},
  author = {Fatih A. Unal and Abdulaziz Almalaq and Sami Ekici and Patrick Glauner},
  year = {2021},
  journal = {IEEE Access},
  doi = {10.1109/access.2021.3122009},
  url = {https://doi.org/10.1109/access.2021.3122009}
}
```

---
Machine-readable handoff: [`state/latest_plan.json`](https://raw.githubusercontent.com/faysalchowdhoury/scholar-radar/main/state/latest_plan.json). Figures/tables → `scholar-viz`; prose refinement → `scholar-humanize`.
