# Scholar Radar Daily Brief: 2026-12-21

> 220 new works screened (openalex: 62, arxiv: 200, semantic_scholar: 100, crossref: 50, rss: 16). Profile: *ML for Smart & Sustainable Transportation and Grid-Interactive Cyber-Physical Systems*. Gap selected: **foundation model × Smart & sustainable transportation** (gap score 5.773).

## 1. Working Title & Target Venues

**AEGIS-ST: Attack-Aware Foundation-Model Forecasting with Language-Model Context for Network Traffic under Network Intrusions**

Target venues: IEEE T-ITS, KDD, NeurIPS, Transportation Research Part C, IEEE S&P, ACM CCS

## 2. Structured Abstract Draft

- **Background.** Road-network forecasting models are evaluated on a handful of small benchmarks and break when sensors churn, the graph changes, or the model must transfer to a new city.
- **Gap.** Recent foundation model work is aimed at language and generic benchmarks, not at the sensor-level traffic state under attack. Today's crawl surfaced "Shallow-Wide Fine-Tuning for Continual Learning with Pre-Trained Models", which shows the foundation model family moving fast. Of the 220 new papers we screened, none pairs foundation models with network traffic.
- **Method.** We propose AEGIS-ST. It couples a pretrained time-series foundation model with lightweight adapters, which reuses a model pretrained on billions of time points and adapts it with a few thousand parameters, with an LLM-conditioned forecaster that conditions numeric forecasts on retrieved event descriptions. A residual-consistency head flags nodes whose readings stop agreeing with their graph neighbours, so the forecaster can down-weight them online. Training mixes clean data with intrusion and data poisoning / backdoor perturbations drawn from an explicit threat model.
- **Evaluation.** The protocol uses METR-LA / PEMS-BAY and LargeST, compares against Chronos, TimesFM and Moirai (uni2ts), and reports MAE / RMSE / MAPE at 15/30/60 min together with detection latency (ms).
- **Contribution.** If the hypothesis holds, operators get one model that forecasts and screens its own inputs. Short version: fewer silent failures. Code, attack scripts and splits will be public.

**Full paragraph:**

Road-network forecasting models are evaluated on a handful of small benchmarks and break when sensors churn, the graph changes, or the model must transfer to a new city. Recent foundation model work is aimed at language and generic benchmarks, not at the sensor-level traffic state under attack. Today's crawl surfaced "Shallow-Wide Fine-Tuning for Continual Learning with Pre-Trained Models", which shows the foundation model family moving fast. Of the 220 new papers we screened, none pairs foundation models with network traffic. We propose AEGIS-ST. It couples a pretrained time-series foundation model with lightweight adapters, which reuses a model pretrained on billions of time points and adapts it with a few thousand parameters, with an LLM-conditioned forecaster that conditions numeric forecasts on retrieved event descriptions. A residual-consistency head flags nodes whose readings stop agreeing with their graph neighbours, so the forecaster can down-weight them online. Training mixes clean data with intrusion and data poisoning / backdoor perturbations drawn from an explicit threat model. The protocol uses METR-LA / PEMS-BAY and LargeST, compares against Chronos, TimesFM and Moirai (uni2ts), and reports MAE / RMSE / MAPE at 15/30/60 min together with detection latency (ms). If the hypothesis holds, operators get one model that forecasts and screens its own inputs. Short version: fewer silent failures. Code, attack scripts and splits will be public.

*Keywords:* foundation model, large language model, network traffic, intrusion, robust forecasting, anomaly detection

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
6. Adversarial curriculum: inner maximisation over intrusion, data poisoning / backdoor with budget $\epsilon$ ramp.
7. Operator report: forecast, flagged nodes, and an attribution trace per alert.

```text
telemetry + G_t ──► temporal encoder ──► spatial mixer ──► trust head ──► gated quantile forecast
                          ▲                                   │
                          └──── adversarial curriculum ◄──────┘ (inner max over threat set Δ)
```

## 5. Novelty Differentiation Table

Reverse-literature check (live, query: `foundation model large language model network traffic intrusion robust forecasting anomaly detection`, 14 candidates). Minimum novelty distance: **0.943** → clear.

| # | Closest Prior Work | What It Does | Stated Gap | Our Proposed Method | Novelty Distance |
|---|---|---|---|---|---|
| 1 | [Time-Series Foundation Models for ISP Traffic Forecasting](https://doi.org/10.1109/noms69089.2026.11668147) (2026) | Accurate network-traffic forecasting enables proactive capacity planning and anomaly detection in Internet Service Provider (ISP) networks | No stated limitation; method uses foundation model | adds large language model, data poisoning / backdoor; targets Smart & sustainable transportation; joint TSFM+LLM forecasting with an online trust head trained against an explicit threat model | 0.943 |
| 2 | [Network traffic foundation models: A systematic review](https://doi.org/10.1016/j.comnet.2026.111998) (2026) | Network Traffic Foundation Models (NT-FMs) aim to enable a “train-once, adapt-anywhere” paradigm for automated traffic management, yet current research remains fragmented | Taken together, these findings indicate that NT-FM development is feasible but currently constrained by data scale and transfer limitations. | adds large language model, data poisoning / backdoor, intrusion; targets Smart & sustainable transportation; joint TSFM+LLM forecasting with an online trust head trained against an explicit threat model | 0.954 |
| 3 | [A parallel algorithm for network traffic anomaly detection based on Isolation Forest](https://doi.org/10.1177/1550147718814471) (2018) | With the rapid development of large-scale complex networks and proliferation of various social network applications, the amount of network traffic data generated is increasing tremendously, and efficient anomaly detecti… | No stated limitation; method uses a conventional pipeline | adds foundation model, large language model, data poisoning / backdoor; targets Smart & sustainable transportation; joint TSFM+LLM forecasting with an online trust head trained against an explicit threat model | 0.958 |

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
| 1 | EAGLE: Scalable Privacy-Preserving Graph-based Anomaly Detection with Practical Cross-silo Partitioning | Chenang Li, Yu Zheng, Tianyi Liu et al. (UC Berkeley, UIUC) | [arXiv:2612.30363](https://arxiv.org/abs/2612.30363) | – | From uc berkeley, uiuc; uses graph neural network; touches v2x / cyber-physical security; threat model: intrusion (score 0.57). |
| 2 | Etak: General Embodied Navigation with Evolving Associative Memory and Agentic Harness | Yuxuan Yan, Shiqi Jiang, Siru Chen et al. (Microsoft Research) | [arXiv:2612.30218](https://arxiv.org/abs/2612.30218) | [GitHub](https://github.com/I-ESC/Etak) [HF](https://huggingface.co/datasets/iesc/MMI-Nav) | From microsoft research; uses large language model, llm agent; code released (score 0.56). |
| 3 | PromptDub: Multimodal Director Prompts for Expressive Dubbing Resynthesis | Waris Quamer, Fanjie Kong (Amazon Science) | [arXiv:2612.29967](https://arxiv.org/abs/2612.29967) | – | From amazon science; uses large language model, multimodal transformer; touches smart & sustainable transportation (score 0.50). |
| 4 | Fast, Cheap, and Faithful: A Regional Sandbox for Autonomous RecSys Research | Yi Wu, Klemen Kloboves, Ruixiao Sun et al. (Google DeepMind) | [arXiv:2612.30146](https://arxiv.org/abs/2612.30146) | – | From google deepmind; uses large language model, llm agent; touches smart & sustainable transportation (score 0.49). |
| 5 | iMS Priority: A Resilient Scheduler for Chains of Intelligent Microservices | Sajad H. Al Hamada, Arvind Krishnamurthy, Dongfang Zhao (University of Washington) | [arXiv:2612.29803](https://arxiv.org/abs/2612.29803) | – | From university of washington; uses large language model, llm agent; touches ev charging-load forecasting & grid resilience (score 0.48). |
| 6 | Aligning Flow Models with Pairwise Trajectory Optimization | Zhenghe Zhao, Zhenyu Zhou, Jiawei Chen et al. (UC Berkeley) | [arXiv:2612.30285](https://arxiv.org/abs/2612.30285) | [GitHub](https://github.com/zju-pi/PTO) | From uc berkeley; uses reinforcement learning; touches smart & sustainable transportation; code released (score 0.46). |
| 7 | Accelerating Meta’s Migration to Post-Quantum Cryptography |  (Meta FAIR) | [blog](https://engineering.fb.com/2026/12/21/security/accelerating-metas-migration-to-post-quantum-cryptography/) | – | From meta fair; touches smart & sustainable transportation; same-day lab release (score 0.45). |
| 8 | TrustGateBench: An Empirical Study of Quality and Privacy Release Gates for Tabular Machine Learning | Himanshu Pathak (Meta FAIR) | [doi:10.5281/zenodo.25440179](https://doi.org/10.5281/zenodo.25440179) | – | From meta fair; touches v2x / cyber-physical security (score 0.44). |
| 9 | DARL: Efficient Document-to-Markup Generation via Look-Ahead Diffusion Trajectory Sampling | Wentao Yang, Yongxin Shi, Rui Tang et al. | [arXiv:2612.30164](https://arxiv.org/abs/2612.30164) | [GitHub](https://github.com/SCUT-DLVCLab/DARL) | Uses large language model, multimodal transformer; touches smart & sustainable transportation; code released (score 0.43). |
| 10 | Early Memories Don't Fade Easily: On the Difficulty of Unlearning Pretraining Knowledge | Ali Ebrahimpour Boroojeny, Yian Wang, Varun Chandrasekaran (UIUC) | [arXiv:2612.29954](https://arxiv.org/abs/2612.29954) | – | From uiuc; uses large language model; touches smart & sustainable transportation (score 0.43). |
| 11 | Shallow-Wide Fine-Tuning for Continual Learning with Pre-Trained Models | Aojun Lu, Tao Feng, Yanan Sun | [arXiv:2612.30871](https://arxiv.org/abs/2612.30871) | [GitHub](https://github.com/byyx666/SW-Tune) | Uses foundation model; touches ev charging-load forecasting & grid resilience; code released (score 0.42). |
| 12 | Musical Concepts in the Latent Space of Symbolic Music LLMs | Federico Simonetta, J. J. Morgado-Vega, Esteban \maketitle | [arXiv:2612.30933](https://arxiv.org/abs/2612.30933) | [GitHub](https://github.com/LaudareProject/music_llm_understanding) | Uses large language model; touches ev charging-load forecasting & grid resilience; code released (score 0.41). |

## 8. Trend Radar

- **Emerging keyphrases:** language, data, training, agents, learning, time, system, information, accuracy, reasoning, network, control
- **Architectures today:** large language model (88), llm agent (29), multimodal transformer (17), reinforcement learning (11), transformer (11), foundation model (7), graph neural network (3), physics-informed neural network (3)
- **Threat models today:** intrusion (4), data poisoning / backdoor (1), spoofing / sybil (1), prompt injection / jailbreak (1)
- **Datasets mentioned:** MELD-ST (1), MSWAL (1), Canadian FireMPC (1), FI-2010 (1), Video2World (1), CrisiText (1)
- **Cluster** (215 papers): language, data, training, agents, learning, time
- **Stated limitations / future-work hooks:**
  - *TrustGateBench: An Empirical Study of Quality and Privacy Release Gates for Tabu*: "It addresses an important limitation of conventional ML testing: models with high overall performance scores may still fail individual quality or privacy requirements."
  - *Shallow-Wide Fine-Tuning for Continual Learning with Pre-Trained Models*: "To address these limitations, we propose Shallow-Wide Fine-Tuning (SW-Tune), which enables stable backbone updates without any auxiliary components."
  - *ELIZA 1966 vs. 2026: Operational Empathy, Positive Prompt Architecture, and the *: "Most fundamentally, ELIZA concealed its lack of understanding, whereas an LLM can only be told to hide the understanding it has."
  - *One Lesion, Many Views: Disentangled Vision-Language Pretraining for Multi-Dimen*: "However, existing medical VLP methods often fall short in fine-grained lesion understanding, primarily due to the inherent sparsity of lesion-specific information within free-text reports and the lack of explicit lesion-"
- **Ranked cross-domain gaps:**
  - foundation model × Smart & sustainable transportation: score 5.773 (7 arch papers, 18 domain papers, 0 at the intersection)
  - graph neural network × Smart & sustainable transportation: score 4.573 (3 arch papers, 18 domain papers, 0 at the intersection)
  - llm agent × V2X / cyber-physical security: score 4.382 (29 arch papers, 13 domain papers, 0 at the intersection)
  - transformer × V2X / cyber-physical security: score 4.382 (11 arch papers, 13 domain papers, 0 at the intersection)
  - mixture of experts × EV charging-load forecasting & grid resilience: score 4.346 (3 arch papers, 15 domain papers, 0 at the intersection)

## 9. Copy-Paste LaTeX Publication Outline

```latex
\documentclass[journal]{IEEEtran}
\usepackage{amsmath,amssymb,booktabs,graphicx,algorithm,algpseudocode,hyperref}
\title{AEGIS-ST: Attack-Aware Foundation-Model Forecasting with Language-Model Context for Network Traffic under Network Intrusions}
\author{Author Names\thanks{Affiliations.}}
\begin{document}
\maketitle
\begin{abstract}
Road-network forecasting models are evaluated on a handful of small benchmarks and break when sensors churn, the graph changes, or the model must transfer to a new city. Recent foundation model work is aimed at language and generic benchmarks, not at the sensor-level traffic state under attack. Today's crawl surfaced "Shallow-Wide Fine-Tuning for Continual Learning with Pre-Trained Models", which shows the foundation model family moving fast. Of the 220 new papers we screened, none pairs foundation models with network traffic. We propose AEGIS-ST. It couples a pretrained time-series foundation model with lightweight adapters, which reuses a model pretrained on billions of time points and adapts it with a few thousand parameters, with an LLM-conditioned forecaster that conditions numeric forecasts on retrieved event descriptions. A residual-consistency head flags nodes whose readings stop agreeing with their graph neighbours, so the forecaster can down-weight them online. Training mixes clean data with intrusion and data poisoning / backdoor perturbations drawn from an explicit threat model. The protocol uses METR-LA / PEMS-BAY and LargeST, compares against Chronos, TimesFM and Moirai (uni2ts), and reports MAE / RMSE / MAPE at 15/30/60 min together with detection latency (ms). If the hypothesis holds, operators get one model that forecasts and screens its own inputs. Short version: fewer silent failures. Code, attack scripts and splits will be public.
\end{abstract}
\begin{IEEEkeywords}
foundation model, large language model, network traffic, intrusion, robust forecasting, anomaly detection
\end{IEEEkeywords}

\section{Introduction}
% Motivation: Smart \& sustainable transportation; gap: foundation model x Smart \& sustainable transportation under attack.
% Contributions (3 bullets): model, trust head + threat model, open benchmark protocol.
Recent work \cite{li2026eagle,yan2026etak,quamer2026promptdub,wu2026fast,hamada2026priority} ...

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
  \State Ingest: windowed telemetry (sensor-level traffic state) + road/feeder graph snapshot G\_t.
  \State Temporal encoder: pretrained time-series foundation model with lightweight adapters per node (reuses a model pretrained on billions of time points and adapts it with a few thousand parameters).
  \State Spatial mixer: LLM-conditioned forecaster (conditions numeric forecasts on retrieved event descriptions).
  \State Trust head: residual-consistency scorer s\_\omega comparing each node with its graph neighbours and its own forecast residual.
  \State Gated forecast: down-weight low-trust inputs; output multi-horizon quantiles.
  \State Adversarial curriculum: inner maximisation over intrusion, data poisoning / backdoor with budget \epsilon ramp.
  \State Operator report: forecast, flagged nodes, and an attribution trace per alert.
\end{algorithmic}
\end{algorithm}

\section{Experimental Setup}
% Datasets: METR-LA / PEMS-BAY; LargeST; Eclipse SUMO; VeReMi / VeReMi Extension
% Baselines: Chronos; TimesFM; Moirai (uni2ts); Time-Series-Library
% Metrics: MAE / RMSE / MAPE at 15/30/60 min; transfer error to unseen city; inference latency per graph; detection latency (ms)

\begin{table}[t]
\centering
\caption{Closest prior work vs.\ AEGIS-ST}
\begin{tabular}{p{2.6cm}p{2.6cm}p{2.6cm}}
\toprule
Prior work & What it does & Our difference \\
\midrule
    Time-Series Foundation Models for ISP Traffic Forecasting (2026) & Accurate network-traffic forecasting enables proactive capacity planning and anomaly detec & adds large language model, data poisoning / backdoor; targets Smart \& sustainable transpor \\
    Network traffic foundation models: A systematic review (2026) & Network Traffic Foundation Models (NT-FMs) aim to enable a “train-once, adapt-anywhere” pa & adds large language model, data poisoning / backdoor, intrusion; targets Smart \& sustainab \\
    A parallel algorithm for network traffic anomaly detection b (2018) & With the rapid development of large-scale complex networks and proliferation of various so & adds foundation model, large language model, data poisoning / backdoor; targets Smart \& su \\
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
@misc{li2026eagle,
  title = {{EAGLE: Scalable Privacy-Preserving Graph-based Anomaly Detection with Practical Cross-silo Partitioning}},
  author = {Chenang Li and Yu Zheng and Tianyi Liu and Yupeng Zhang and Zhou Li},
  year = {2026},
  eprint = {2612.30363},
  archivePrefix = {arXiv},
  howpublished = {arXiv},
  url = {https://arxiv.org/abs/2612.30363}
}

@misc{yan2026etak,
  title = {{Etak: General Embodied Navigation with Evolving Associative Memory and Agentic Harness}},
  author = {Yuxuan Yan and Shiqi Jiang and Siru Chen and Ruichun Ma and Yifan Yang and Xin Ding and Ting Cao and Qianqian Yang and Zhiguo Shi and Yuanchao Shu},
  year = {2026},
  eprint = {2612.30218},
  archivePrefix = {arXiv},
  howpublished = {arXiv},
  url = {https://arxiv.org/abs/2612.30218}
}

@misc{quamer2026promptdub,
  title = {{PromptDub: Multimodal Director Prompts for Expressive Dubbing Resynthesis}},
  author = {Waris Quamer and Fanjie Kong},
  year = {2026},
  eprint = {2612.29967},
  archivePrefix = {arXiv},
  howpublished = {arXiv},
  url = {https://arxiv.org/abs/2612.29967}
}

@misc{wu2026fast,
  title = {{Fast, Cheap, and Faithful: A Regional Sandbox for Autonomous RecSys Research}},
  author = {Yi Wu and Klemen Kloboves and Ruixiao Sun and Daokun Jiang and Mengyu Fu and Yujie Zhou and Libo Wang and Yincheng Mao and Zhenrui Yue and Bhaswati Das Gupta and Sagar Savla and Xiaojie Dai and others},
  year = {2026},
  eprint = {2612.30146},
  archivePrefix = {arXiv},
  howpublished = {arXiv},
  url = {https://arxiv.org/abs/2612.30146}
}

@misc{hamada2026priority,
  title = {{iMS Priority: A Resilient Scheduler for Chains of Intelligent Microservices}},
  author = {Sajad H. Al Hamada and Arvind Krishnamurthy and Dongfang Zhao},
  year = {2026},
  eprint = {2612.29803},
  archivePrefix = {arXiv},
  howpublished = {arXiv},
  url = {https://arxiv.org/abs/2612.29803}
}

@misc{zhao2026aligning,
  title = {{Aligning Flow Models with Pairwise Trajectory Optimization}},
  author = {Zhenghe Zhao and Zhenyu Zhou and Jiawei Chen and Can Wang and Defang Chen},
  year = {2026},
  eprint = {2612.30285},
  archivePrefix = {arXiv},
  howpublished = {arXiv},
  url = {https://arxiv.org/abs/2612.30285}
}

@misc{anon2026accelerating,
  title = {{Accelerating Meta’s Migration to Post-Quantum Cryptography}},
  author = {Anonymous},
  year = {2026},
  howpublished = {Meta FAIR blog},
  url = {https://engineering.fb.com/2026/12/21/security/accelerating-metas-migration-to-post-quantum-cryptography/}
}

@article{pathak2026trustgatebench,
  title = {{TrustGateBench: An Empirical Study of Quality and Privacy Release Gates for Tabular Machine Learning}},
  author = {Himanshu Pathak},
  year = {2026},
  journal = {Zenodo (CERN European Organization for Nuclear Research)},
  doi = {10.5281/zenodo.25440179},
  url = {https://doi.org/10.5281/zenodo.25440179}
}

@misc{yang2026darl,
  title = {{DARL: Efficient Document-to-Markup Generation via Look-Ahead Diffusion Trajectory Sampling}},
  author = {Wentao Yang and Yongxin Shi and Rui Tang and Peirong Zhang and Shihang Wu and Huiguo He and Zheng Huang and Dezhi Peng and Minghui Liao and Lianwen Jin},
  year = {2026},
  eprint = {2612.30164},
  archivePrefix = {arXiv},
  howpublished = {arXiv cs.CL},
  url = {https://arxiv.org/abs/2612.30164}
}

@misc{boroojeny2026early,
  title = {{Early Memories Don't Fade Easily: On the Difficulty of Unlearning Pretraining Knowledge}},
  author = {Ali Ebrahimpour Boroojeny and Yian Wang and Varun Chandrasekaran},
  year = {2026},
  eprint = {2612.29954},
  archivePrefix = {arXiv},
  howpublished = {arXiv},
  url = {https://arxiv.org/abs/2612.29954}
}

@misc{lu2026shallow,
  title = {{Shallow-Wide Fine-Tuning for Continual Learning with Pre-Trained Models}},
  author = {Aojun Lu and Tao Feng and Yanan Sun},
  year = {2026},
  eprint = {2612.30871},
  archivePrefix = {arXiv},
  howpublished = {arXiv cs.LG},
  url = {https://arxiv.org/abs/2612.30871}
}

@misc{simonetta2026musical,
  title = {{Musical Concepts in the Latent Space of Symbolic Music LLMs}},
  author = {Federico Simonetta and J. J. Morgado-Vega and Esteban  maketitle},
  year = {2026},
  eprint = {2612.30933},
  archivePrefix = {arXiv},
  howpublished = {arXiv cs.SD},
  url = {https://arxiv.org/abs/2612.30933}
}

@article{liu2026time,
  title = {{Time-Series Foundation Models for ISP Traffic Forecasting}},
  author = {Fan Liu and Behrooz Farkiani and Patrick Crowley},
  year = {2026},
  journal = {IEEE/IFIP Network Operations and Management Symposium (NOMS)},
  doi = {10.1109/noms69089.2026.11668147},
  url = {https://doi.org/10.1109/noms69089.2026.11668147}
}

@article{prezjove2026network,
  title = {{Network traffic foundation models: A systematic review}},
  author = {Rubén Pérez-Jove and Cristian Robert Munteanu and Julián Dorado and Alejandro Pazos and José M. Vázquez-Naya},
  year = {2026},
  journal = {Computer Networks},
  doi = {10.1016/j.comnet.2026.111998},
  url = {https://doi.org/10.1016/j.comnet.2026.111998}
}

@article{tao2018parallel,
  title = {{A parallel algorithm for network traffic anomaly detection based on Isolation Forest}},
  author = {Xiaoling Tao and Yang Peng and Feng Zhao and Peichao Zhao and Yong Wang},
  year = {2018},
  journal = {International Journal of Distributed Sensor Networks},
  doi = {10.1177/1550147718814471},
  url = {https://doi.org/10.1177/1550147718814471}
}
```

---
Machine-readable handoff: [`state/latest_plan.json`](https://raw.githubusercontent.com/faysalchowdhoury/scholar-radar/main/state/latest_plan.json). Figures/tables → `scholar-viz`; prose refinement → `scholar-humanize`.
