# Scholar Radar Daily Brief: 2026-12-31

> 245 new works screened (openalex: 163, arxiv: 200, semantic_scholar: 100, crossref: 50, rss: 1). Profile: *ML for Smart & Sustainable Transportation and Grid-Interactive Cyber-Physical Systems*. Gap selected: **foundation model × Smart & sustainable transportation** (gap score 5.97).

## 1. Working Title & Target Venues

**FLOWSENTRY: Attack-Aware Foundation-Model Forecasting with Language-Model Context for Network Traffic under V2X Misbehavior**

Target venues: IEEE T-ITS, KDD, NeurIPS, Transportation Research Part C, IEEE S&P, ACM CCS

## 2. Structured Abstract Draft

- **Background.** Road-network forecasting models are evaluated on a handful of small benchmarks and break when sensors churn, the graph changes, or the model must transfer to a new city.
- **Gap.** Recent foundation model work is aimed at language and generic benchmarks, not at the sensor-level traffic state under attack. Today's crawl surfaced "Foundation-Model-Driven Carbon-Aware Control for Battery-Buffered Edge AI Systems", which shows the foundation model family moving fast. Of the 245 new papers we screened, none pairs foundation models with network traffic.
- **Method.** We propose FLOWSENTRY. It couples a pretrained time-series foundation model with lightweight adapters, which reuses a model pretrained on billions of time points and adapts it with a few thousand parameters, with an LLM-conditioned forecaster that conditions numeric forecasts on retrieved event descriptions. A residual-consistency head flags nodes whose readings stop agreeing with their graph neighbours, so the forecaster can down-weight them online. Training mixes clean data with V2X misbehavior and intrusion perturbations drawn from an explicit threat model.
- **Evaluation.** The protocol uses METR-LA / PEMS-BAY and LargeST, compares against Chronos, TimesFM and Moirai (uni2ts), and reports MAE / RMSE / MAPE at 15/30/60 min together with detection latency (ms).
- **Contribution.** If the hypothesis holds, operators get one model that forecasts and screens its own inputs. Short version: fewer silent failures. Code, attack scripts and splits will be public.

**Full paragraph:**

Road-network forecasting models are evaluated on a handful of small benchmarks and break when sensors churn, the graph changes, or the model must transfer to a new city. Recent foundation model work is aimed at language and generic benchmarks, not at the sensor-level traffic state under attack. Today's crawl surfaced "Foundation-Model-Driven Carbon-Aware Control for Battery-Buffered Edge AI Systems", which shows the foundation model family moving fast. Of the 245 new papers we screened, none pairs foundation models with network traffic. We propose FLOWSENTRY. It couples a pretrained time-series foundation model with lightweight adapters, which reuses a model pretrained on billions of time points and adapts it with a few thousand parameters, with an LLM-conditioned forecaster that conditions numeric forecasts on retrieved event descriptions. A residual-consistency head flags nodes whose readings stop agreeing with their graph neighbours, so the forecaster can down-weight them online. Training mixes clean data with V2X misbehavior and intrusion perturbations drawn from an explicit threat model. The protocol uses METR-LA / PEMS-BAY and LargeST, compares against Chronos, TimesFM and Moirai (uni2ts), and reports MAE / RMSE / MAPE at 15/30/60 min together with detection latency (ms). If the hypothesis holds, operators get one model that forecasts and screens its own inputs. Short version: fewer silent failures. Code, attack scripts and splits will be public.

*Keywords:* foundation model, large language model, network traffic, V2X misbehavior, robust forecasting, anomaly detection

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
6. Adversarial curriculum: inner maximisation over V2X misbehavior, intrusion with budget $\epsilon$ ramp.
7. Operator report: forecast, flagged nodes, and an attribution trace per alert.

```text
telemetry + G_t ──► temporal encoder ──► spatial mixer ──► trust head ──► gated quantile forecast
                          ▲                                   │
                          └──── adversarial curriculum ◄──────┘ (inner max over threat set Δ)
```

## 5. Novelty Differentiation Table

Reverse-literature check (live, query: `foundation model large language model network traffic V2X misbehavior robust forecasting anomaly detection`, 15 candidates). Minimum novelty distance: **0.953** → clear.

| # | Closest Prior Work | What It Does | Stated Gap | Our Proposed Method | Novelty Distance |
|---|---|---|---|---|---|
| 1 | [A neural-network based anomaly detection system and a safety protocol to protect vehicular](http://arxiv.org/abs/2411.07013) (2024) | This thesis addresses the use of Cooperative Intelligent Transport Systems (CITS) to improve road safety and efficiency by enabling vehicle-to-vehicle communication, highlighting the importance of secure and accurate da… | No stated limitation; method uses a conventional pipeline | adds foundation model, large language model; targets Smart & sustainable transportation; joint TSFM+LLM forecasting with an online trust head trained against an explicit threat model | 0.953 |
| 2 | [A Novel Federated LLM Framework for Distributed Traffic Modelling in Intelligent Transport](https://scholars.wlu.ca/etd/2902) (2026) | Intelligent transportation systems (ITS) depend on accurate traffic prediction to support congestion management, infrastructure planning, and real-time operational decisions | No stated limitation; method uses federated learning, large language model | adds foundation model, V2X misbehavior, intrusion; targets Smart & sustainable transportation; joint TSFM+LLM forecasting with an online trust head trained against an explicit threat model | 0.966 |
| 3 | [An Inline Control Architecture for Language Models in Intelligent Transportation Systems](https://arxiv.org/abs/2608.04065) (2026) | Vehicle-to-everything (V2X) systems increasingly incorporate large language models (LLMs) for semantic tasks such as message summarization, operator assistance, and decision support at roadside units and edge nodes | No stated limitation; method uses large language model | adds foundation model, V2X misbehavior; targets Smart & sustainable transportation; joint TSFM+LLM forecasting with an online trust head trained against an explicit threat model | 0.976 |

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
| 1 | Energy and Greenhouse Gas Balance Analysis of Jeju Island’s Carbon Neutrality Scenario Using the MEC (Mass–Energy–Carbon | Hanyi Yoo, Hwajoo Joo, Yoonjae Lee et al. (MIT) | [doi:10.37675/jat.2026.00990](https://doi.org/10.37675/jat.2026.00990) | – | From mit; touches predictive energy & emissions modeling (score 0.56). |
| 2 | ENCORE: Training-Free Few-Step Diffusion Sampling with Terminal Moment Correction | Jinwoo Jung, DongHoon Lim, Joon-Hyuk Chang et al. (UC Berkeley) | [arXiv:2612.47778](https://arxiv.org/abs/2612.47778) | [GitHub](https://github.com/jinwoo0302/ENCORE) | From uc berkeley; uses diffusion model; touches smart & sustainable transportation; code released (score 0.55). |
| 3 | Foundation-Model-Driven Carbon-Aware Control for Battery-Buffered Edge AI Systems | Kang Yang, Walid A. Hanafy, Prashant J. Shenoy et al. | [doi:10.1109/TMC.2026.3759145](https://www.semanticscholar.org/paper/5e89d67c9476e1578eccf4fd5c349db829808022) | – | Uses foundation model; touches predictive energy & emissions modeling (score 0.54). |
| 4 | Grid-code-compliant coordination of charging power and battery thermal management in ultra-fast EV charging stations on  | Soufiane Marmouh, Mohammed Sofiane Bendelhoum, Ridha Ilyas Bendjillali et al. | [doi:10.1016/j.epsr.2026.114824](https://doi.org/10.1016/j.epsr.2026.114824) | – | Touches ev charging-load forecasting & grid resilience (score 0.50). |
| 5 | Benchmark Choices Can Reverse Detector Rankings: A Measurement Study of Network Intrusion Detection | Zeeshan Zulkifl Shah, Muhammad Ikram, Mohamed Ali Kâafar et al. (University of Oxford) | [doi:10.48550/arxiv.2612.46376](https://arxiv.org/abs/2612.46376) | – | From university of oxford; touches v2x / cyber-physical security; threat model: intrusion (score 0.48). |
| 6 | SAGE: Schema-Aware Generation of Differentially Private Synthetic Tabular Data with Small Language Models | Antonio Pelusi, Stefano Braghin, Alberto Trombetta (IBM Research) | [arXiv:2612.48084](https://arxiv.org/abs/2612.48084) | – | From ibm research; uses large language model; touches v2x / cyber-physical security; threat model: privacy inference (score 0.48). |
| 7 | Adversarial Robustness of Neural Network Classifiers: An Experimental Study of Gradient-Based Attacks and Adversarial Tr | Zartashya Ashraf, Zen Tiger (University of Oxford) | [doi:10.65923/f2ps4495](https://doi.org/10.65923/f2ps4495) | – | From university of oxford; touches v2x / cyber-physical security; threat model: adversarial examples (score 0.47). |
| 8 | A two-stage forecasting-based framework for sensor-level detection and localization of false data injection attacks in s | Janiro Germano Pedro, Kenan Altun, Tuncay Altun | [doi:10.1016/j.jestch.2026.102643](https://www.semanticscholar.org/paper/c6cfa667bcd7b16a955978f48e477c1f9146c754) | – | Touches ev charging-load forecasting & grid resilience; threat model: false data injection (score 0.47). |
| 9 | Semantic-Agent: A Framework for Ontology Engineering with LLM-based Agents | Puyu Wang, Yishun Lu, Hang Dong et al. (University of Oxford) | [arXiv:2612.47277](https://arxiv.org/abs/2612.47277) | [GitHub](https://github.com/Semantic-Agent/Semantic-Agent) | From university of oxford; uses large language model, llm agent; code released (score 0.47). |
| 10 | UniCoMark: Unbiased and Robust Multi-bit LLM Watermarking via Co-design of Error-resilient Recovery and Sampling | Yunkai Zhao, Yanxue Jia, Binghui Wang | [arXiv:2612.48677](https://arxiv.org/abs/2612.48677) | [GitHub](https://github.com/yunrissa/UniCoMark) | Uses large language model; touches v2x / cyber-physical security; code released (score 0.46). |
| 11 | Loocas: a skillful small looped neural network for global weather forecasting | Zhanxiang Hua, Chengqian Ma | [arXiv:2612.49145](https://arxiv.org/abs/2612.49145) | [GitHub](https://github.com/ZhanxiangHua/loocas) | Uses transformer; touches ev charging-load forecasting & grid resilience; code released (score 0.46). |
| 12 | QAMNet: Co-designing deep learning with complex-valued computing machines | Marc Gong Bacvanski, Sri Krishna Vadlamani, Kfir Sulimany et al. (MIT) | [doi:10.1038/s44387-026-00175-2](https://doi.org/10.1038/s44387-026-00175-2) | – | From mit; touches predictive energy & emissions modeling (score 0.46). |

## 8. Trend Radar

- **Emerging keyphrases:** language, learning, data, agents, training, accuracy, reasoning, points, information, evaluation, time, error
- **Architectures today:** large language model (101), llm agent (27), multimodal transformer (15), transformer (14), reinforcement learning (11), foundation model (5), mixture of experts (5), retrieval-augmented generation (5)
- **Threat models today:** V2X misbehavior (3), intrusion (2), privacy inference (2), adversarial examples (2), false data injection (1), jamming / DoS (1)
- **Datasets mentioned:** VeReMi NextGen (1), DDoS (1), PanoXAgent (1), Kubric MOVi (1), Breast Cancer (1), French (1)
- **Cluster** (237 papers): language, learning, data, agents, training, accuracy
- **Stated limitations / future-work hooks:**
  - *QAMNet: Co-designing deep learning with complex-valued computing machines*: "However, this promise is limited by digital-to-analog (DAC) conversion: even at low bit precision b, encoding the 2 b levels of weights and inputs into the analog domain requires specialized, power-hungry electronics."
  - *QAMNet: Co-designing deep learning with complex-valued computing machines*: "Compared to standard ONNs, QAMNet ONNs: (1) attain higher accuracy above moderate total bit precision, (2) are more accurate above low energy budgets, and (3) are optimal when hardware bit precision is limited."
  - *SQLAct: SQL as the Action Space for Web Agents*: "As a result, existing agents either yield long trajectories or fail to express unseen tasks, leading to low success rates, high latency, and high cost."
  - *Estimating vehicular emissions by applying deep learning on video camera scenes*: "Applying this method in Amsterdam and Abu Dhabi, we demonstrate its effectiveness for real-time traffic flow analysis and its potential for scalability."
- **Ranked cross-domain gaps:**
  - foundation model × Smart & sustainable transportation: score 5.97 (5 arch papers, 24 domain papers, 0 at the intersection)
  - multimodal transformer × V2X / cyber-physical security: score 5.842 (15 arch papers, 20 domain papers, 0 at the intersection)
  - multimodal transformer × Predictive energy & emissions modeling: score 5.449 (15 arch papers, 10 domain papers, 0 at the intersection)
  - state space model × Smart & sustainable transportation: score 4.928 (2 arch papers, 24 domain papers, 0 at the intersection)
  - state space model × V2X / cyber-physical security: score 4.8 (2 arch papers, 20 domain papers, 0 at the intersection)

## 9. Copy-Paste LaTeX Publication Outline

```latex
\documentclass[journal]{IEEEtran}
\usepackage{amsmath,amssymb,booktabs,graphicx,algorithm,algpseudocode,hyperref}
\title{FLOWSENTRY: Attack-Aware Foundation-Model Forecasting with Language-Model Context for Network Traffic under V2X Misbehavior}
\author{Author Names\thanks{Affiliations.}}
\begin{document}
\maketitle
\begin{abstract}
Road-network forecasting models are evaluated on a handful of small benchmarks and break when sensors churn, the graph changes, or the model must transfer to a new city. Recent foundation model work is aimed at language and generic benchmarks, not at the sensor-level traffic state under attack. Today's crawl surfaced "Foundation-Model-Driven Carbon-Aware Control for Battery-Buffered Edge AI Systems", which shows the foundation model family moving fast. Of the 245 new papers we screened, none pairs foundation models with network traffic. We propose FLOWSENTRY. It couples a pretrained time-series foundation model with lightweight adapters, which reuses a model pretrained on billions of time points and adapts it with a few thousand parameters, with an LLM-conditioned forecaster that conditions numeric forecasts on retrieved event descriptions. A residual-consistency head flags nodes whose readings stop agreeing with their graph neighbours, so the forecaster can down-weight them online. Training mixes clean data with V2X misbehavior and intrusion perturbations drawn from an explicit threat model. The protocol uses METR-LA / PEMS-BAY and LargeST, compares against Chronos, TimesFM and Moirai (uni2ts), and reports MAE / RMSE / MAPE at 15/30/60 min together with detection latency (ms). If the hypothesis holds, operators get one model that forecasts and screens its own inputs. Short version: fewer silent failures. Code, attack scripts and splits will be public.
\end{abstract}
\begin{IEEEkeywords}
foundation model, large language model, network traffic, V2X misbehavior, robust forecasting, anomaly detection
\end{IEEEkeywords}

\section{Introduction}
% Motivation: Smart \& sustainable transportation; gap: foundation model x Smart \& sustainable transportation under attack.
% Contributions (3 bullets): model, trust head + threat model, open benchmark protocol.
Recent work \cite{yoo2026energy,jung2026encore,yang2027foundation,marmouh2027grid,shah2026benchmark} ...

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

\section{Method: FLOWSENTRY}
\begin{algorithm}[t]
\caption{FLOWSENTRY training loop}
\begin{algorithmic}[1]
  \State Ingest: windowed telemetry (sensor-level traffic state) + road/feeder graph snapshot G\_t.
  \State Temporal encoder: pretrained time-series foundation model with lightweight adapters per node (reuses a model pretrained on billions of time points and adapts it with a few thousand parameters).
  \State Spatial mixer: LLM-conditioned forecaster (conditions numeric forecasts on retrieved event descriptions).
  \State Trust head: residual-consistency scorer s\_\omega comparing each node with its graph neighbours and its own forecast residual.
  \State Gated forecast: down-weight low-trust inputs; output multi-horizon quantiles.
  \State Adversarial curriculum: inner maximisation over V2X misbehavior, intrusion with budget \epsilon ramp.
  \State Operator report: forecast, flagged nodes, and an attribution trace per alert.
\end{algorithmic}
\end{algorithm}

\section{Experimental Setup}
% Datasets: METR-LA / PEMS-BAY; LargeST; Eclipse SUMO; VeReMi / VeReMi Extension
% Baselines: Chronos; TimesFM; Moirai (uni2ts); Time-Series-Library
% Metrics: MAE / RMSE / MAPE at 15/30/60 min; transfer error to unseen city; inference latency per graph; detection latency (ms)

\begin{table}[t]
\centering
\caption{Closest prior work vs.\ FLOWSENTRY}
\begin{tabular}{p{2.6cm}p{2.6cm}p{2.6cm}}
\toprule
Prior work & What it does & Our difference \\
\midrule
    A neural-network based anomaly detection system and a safety (2024) & This thesis addresses the use of Cooperative Intelligent Transport Systems (CITS) to impro & adds foundation model, large language model; targets Smart \& sustainable transportation; j \\
    A Novel Federated LLM Framework for Distributed Traffic Mode (2026) & Intelligent transportation systems (ITS) depend on accurate traffic prediction to support  & adds foundation model, V2X misbehavior, intrusion; targets Smart \& sustainable transportat \\
    An Inline Control Architecture for Language Models in Intell (2026) & Vehicle-to-everything (V2X) systems increasingly incorporate large language models (LLMs)  & adds foundation model, V2X misbehavior; targets Smart \& sustainable transportation; joint  \\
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
@article{yoo2026energy,
  title = {{Energy and Greenhouse Gas Balance Analysis of Jeju Island’s Carbon Neutrality Scenario Using the MEC (Mass–Energy–Carbon) Methodology}},
  author = {Hanyi Yoo and Hwajoo Joo and Yoonjae Lee and Inhwan Kim and Jeyong Yoon},
  year = {2026},
  journal = {Academic Society for Appropriate Technology},
  doi = {10.37675/jat.2026.00990},
  url = {https://doi.org/10.37675/jat.2026.00990}
}

@misc{jung2026encore,
  title = {{ENCORE: Training-Free Few-Step Diffusion Sampling with Terminal Moment Correction}},
  author = {Jinwoo Jung and DongHoon Lim and Joon-Hyuk Chang and Defang Chen},
  year = {2026},
  eprint = {2612.47778},
  archivePrefix = {arXiv},
  howpublished = {arXiv},
  url = {https://arxiv.org/abs/2612.47778}
}

@article{yang2027foundation,
  title = {{Foundation-Model-Driven Carbon-Aware Control for Battery-Buffered Edge AI Systems}},
  author = {Kang Yang and Walid A. Hanafy and Prashant J. Shenoy and Mani B. Srivastava},
  year = {2027},
  journal = {IEEE Transactions on Mobile Computing},
  doi = {10.1109/TMC.2026.3759145},
  url = {https://www.semanticscholar.org/paper/5e89d67c9476e1578eccf4fd5c349db829808022}
}

@article{marmouh2027grid,
  title = {{Grid-code-compliant coordination of charging power and battery thermal management in ultra-fast EV charging stations on weak distribution feeders}},
  author = {Soufiane Marmouh and Mohammed Sofiane Bendelhoum and Ridha Ilyas Bendjillali and Mouhcen El-hadi Dahmoun},
  year = {2027},
  journal = {Electric Power Systems Research},
  doi = {10.1016/j.epsr.2026.114824},
  url = {https://doi.org/10.1016/j.epsr.2026.114824}
}

@misc{shah2026benchmark,
  title = {{Benchmark Choices Can Reverse Detector Rankings: A Measurement Study of Network Intrusion Detection}},
  author = {Zeeshan Zulkifl Shah and Muhammad Ikram and Mohamed Ali Kâafar and Hassan Jameel Asghar and Ahmed Salman},
  year = {2026},
  eprint = {2612.46376},
  archivePrefix = {arXiv},
  howpublished = {arXiv},
  doi = {10.48550/arxiv.2612.46376},
  url = {https://arxiv.org/abs/2612.46376}
}

@misc{pelusi2026sage,
  title = {{SAGE: Schema-Aware Generation of Differentially Private Synthetic Tabular Data with Small Language Models}},
  author = {Antonio Pelusi and Stefano Braghin and Alberto Trombetta},
  year = {2026},
  eprint = {2612.48084},
  archivePrefix = {arXiv},
  howpublished = {arXiv},
  url = {https://arxiv.org/abs/2612.48084}
}

@article{ashraf2026adversarial,
  title = {{Adversarial Robustness of Neural Network Classifiers: An Experimental Study of Gradient-Based Attacks and Adversarial Training}},
  author = {Zartashya Ashraf and Zen Tiger},
  year = {2026},
  journal = {Euro vantage journal of artificial intelligence},
  doi = {10.65923/f2ps4495},
  url = {https://doi.org/10.65923/f2ps4495}
}

@article{pedro2027stage,
  title = {{A two-stage forecasting-based framework for sensor-level detection and localization of false data injection attacks in smart grids}},
  author = {Janiro Germano Pedro and Kenan Altun and Tuncay Altun},
  year = {2027},
  journal = {Engineering Science and Technology, an International Journal},
  doi = {10.1016/j.jestch.2026.102643},
  url = {https://www.semanticscholar.org/paper/c6cfa667bcd7b16a955978f48e477c1f9146c754}
}

@misc{wang2026semantic,
  title = {{Semantic-Agent: A Framework for Ontology Engineering with LLM-based Agents}},
  author = {Puyu Wang and Yishun Lu and Hang Dong and Donna Kurtz and David De Roure},
  year = {2026},
  eprint = {2612.47277},
  archivePrefix = {arXiv},
  howpublished = {arXiv},
  url = {https://arxiv.org/abs/2612.47277}
}

@misc{zhao2026unicomark,
  title = {{UniCoMark: Unbiased and Robust Multi-bit LLM Watermarking via Co-design of Error-resilient Recovery and Sampling}},
  author = {Yunkai Zhao and Yanxue Jia and Binghui Wang},
  year = {2026},
  eprint = {2612.48677},
  archivePrefix = {arXiv},
  howpublished = {arXiv cs.CR},
  url = {https://arxiv.org/abs/2612.48677}
}

@misc{hua2026loocas,
  title = {{Loocas: a skillful small looped neural network for global weather forecasting}},
  author = {Zhanxiang Hua and Chengqian Ma},
  year = {2026},
  eprint = {2612.49145},
  archivePrefix = {arXiv},
  howpublished = {arXiv physics.ao-ph},
  url = {https://arxiv.org/abs/2612.49145}
}

@article{bacvanski2026qamnet,
  title = {{QAMNet: Co-designing deep learning with complex-valued computing machines}},
  author = {Marc Gong Bacvanski and Sri Krishna Vadlamani and Kfir Sulimany and Dirk Robert Englund},
  year = {2026},
  journal = {npj Artificial Intelligence},
  doi = {10.1038/s44387-026-00175-2},
  url = {https://doi.org/10.1038/s44387-026-00175-2}
}

@misc{franceschini2024neural,
  title = {{A neural-network based anomaly detection system and a safety protocol to protect vehicular network}},
  author = {Marco Franceschini},
  year = {2024},
  howpublished = {arXiv},
  doi = {10.48550/arxiv.2411.07013},
  url = {http://arxiv.org/abs/2411.07013}
}

@misc{kaur2026novel,
  title = {{A Novel Federated LLM Framework for Distributed Traffic Modelling in Intelligent Transportation Systems}},
  author = {Seerat Kaur},
  year = {2026},
  howpublished = {Scholars Commons (Wilfrid Laurier University)},
  url = {https://scholars.wlu.ca/etd/2902}
}

@misc{dewangan2026inline,
  title = {{An Inline Control Architecture for Language Models in Intelligent Transportation Systems}},
  author = {Narendra Kumar Dewangan and Mounira Msahli},
  year = {2026},
  howpublished = {arXiv},
  doi = {10.48550/arxiv.2608.04065},
  url = {https://arxiv.org/abs/2608.04065}
}
```

---
Machine-readable handoff: [`state/latest_plan.json`](https://raw.githubusercontent.com/faysalchowdhoury/scholar-radar/main/state/latest_plan.json). Figures/tables → `scholar-viz`; prose refinement → `scholar-humanize`.
