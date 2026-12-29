# Scholar Radar Daily Brief: 2026-12-29

> 188 new works screened (openalex: 27, arxiv: 200, semantic_scholar: 0 (failed), crossref: 50, rss: 2). Profile: *ML for Smart & Sustainable Transportation and Grid-Interactive Cyber-Physical Systems*. Gap selected: **multimodal transformer × Smart & sustainable transportation** (gap score 5.773).

## 1. Working Title & Target Venues

**ECOSCAN: Attack-Aware Multimodal Forecasting with Language-Model Context for Network Traffic under Data Poisoning and Backdoors**

Target venues: IEEE T-ITS, KDD, NeurIPS, Transportation Research Part C, IEEE S&P, ACM CCS

## 2. Structured Abstract Draft

- **Background.** Road-network forecasting models are evaluated on a handful of small benchmarks and break when sensors churn, the graph changes, or the model must transfer to a new city.
- **Gap.** Recent multimodal transformer work is aimed at language and generic benchmarks, not at the sensor-level traffic state under attack. Today's crawl surfaced "OmniRUA: A Unified Model for Real-Time and Full-Duplex Robot-Use Agents", which shows the multimodal transformer family moving fast. Of the 188 new papers we screened, none pairs multimodal transformers with network traffic.
- **Method.** We propose ECOSCAN. It couples a multimodal transformer fusing telemetry, maps and text, which aligns time series, road-graph tokens and operator notes in one attention space, with an LLM-conditioned forecaster that conditions numeric forecasts on retrieved event descriptions. A residual-consistency head flags nodes whose readings stop agreeing with their graph neighbours, so the forecaster can down-weight them online. Training mixes clean data with data poisoning / backdoor and prompt injection / jailbreak perturbations drawn from an explicit threat model.
- **Evaluation.** The protocol uses METR-LA / PEMS-BAY and LargeST, compares against iTransformer, Time-Series-Library and Chronos, and reports MAE / RMSE / MAPE at 15/30/60 min together with detection latency (ms).
- **Contribution.** If the hypothesis holds, operators get one model that forecasts and screens its own inputs. Short version: fewer silent failures. Code, attack scripts and splits will be public.

**Full paragraph:**

Road-network forecasting models are evaluated on a handful of small benchmarks and break when sensors churn, the graph changes, or the model must transfer to a new city. Recent multimodal transformer work is aimed at language and generic benchmarks, not at the sensor-level traffic state under attack. Today's crawl surfaced "OmniRUA: A Unified Model for Real-Time and Full-Duplex Robot-Use Agents", which shows the multimodal transformer family moving fast. Of the 188 new papers we screened, none pairs multimodal transformers with network traffic. We propose ECOSCAN. It couples a multimodal transformer fusing telemetry, maps and text, which aligns time series, road-graph tokens and operator notes in one attention space, with an LLM-conditioned forecaster that conditions numeric forecasts on retrieved event descriptions. A residual-consistency head flags nodes whose readings stop agreeing with their graph neighbours, so the forecaster can down-weight them online. Training mixes clean data with data poisoning / backdoor and prompt injection / jailbreak perturbations drawn from an explicit threat model. The protocol uses METR-LA / PEMS-BAY and LargeST, compares against iTransformer, Time-Series-Library and Chronos, and reports MAE / RMSE / MAPE at 15/30/60 min together with detection latency (ms). If the hypothesis holds, operators get one model that forecasts and screens its own inputs. Short version: fewer silent failures. Code, attack scripts and splits will be public.

*Keywords:* multimodal transformer, large language model, network traffic, data poisoning, robust forecasting, anomaly detection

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
2. Temporal encoder: multimodal transformer fusing telemetry, maps and text per node (aligns time series, road-graph tokens and operator notes in one attention space).
3. Spatial mixer: LLM-conditioned forecaster (conditions numeric forecasts on retrieved event descriptions).
4. Trust head: residual-consistency scorer $s_\omega$ comparing each node with its graph neighbours and its own forecast residual.
5. Gated forecast: down-weight low-trust inputs; output multi-horizon quantiles.
6. Adversarial curriculum: inner maximisation over data poisoning / backdoor, prompt injection / jailbreak with budget $\epsilon$ ramp.
7. Operator report: forecast, flagged nodes, and an attribution trace per alert.

```text
telemetry + G_t ──► temporal encoder ──► spatial mixer ──► trust head ──► gated quantile forecast
                          ▲                                   │
                          └──── adversarial curriculum ◄──────┘ (inner max over threat set Δ)
```

## 5. Novelty Differentiation Table

Reverse-literature check (live, query: `multimodal transformer large language model network traffic data poisoning robust forecasting anomaly detection`, 14 candidates). Minimum novelty distance: **0.949** → clear.

| # | Closest Prior Work | What It Does | Stated Gap | Our Proposed Method | Novelty Distance |
|---|---|---|---|---|---|
| 1 | [Relational adversarial deviation score for robust multi-modal stock market prediction unde](https://doi.org/10.1016/j.jestch.2026.102450) (2026) | Adversarial manipulations of financial news and social media content can seriously undermine the reliability of stock market prediction models and threaten market stability | No stated limitation; method uses multimodal transformer, transformer | adds large language model, prompt injection / jailbreak; targets Smart & sustainable transportation; joint MMT+LLM forecasting with an online trust head trained against an explicit threat model | 0.949 |
| 2 | [CyberDQFormer: A Knowledge Graph-Enhanced Transformer Framework for Security-Aware Data Qu](https://doi.org/10.66238/fsrma128) (2026) | The increasing reliance on data-driven cyber infrastructures has made data quality degradation a critical security concern, as adversaries can deliberately manipulate, inject, or poison data to disrupt network defense, … | No stated limitation; method uses graph neural network, transformer | adds large language model, multimodal transformer, prompt injection / jailbreak; targets Smart & sustainable transportation; joint MMT+LLM forecasting with an online trust head trained against an explicit threat model | 0.957 |
| 3 | [Data Poisoning in Deep Learning: A Survey](http://arxiv.org/abs/2503.22759) (2025) | Deep learning has become a cornerstone of modern artificial intelligence, enabling transformative applications across a wide range of domains | No stated limitation; method uses large language model | adds multimodal transformer, prompt injection / jailbreak; targets Smart & sustainable transportation; joint MMT+LLM forecasting with an online trust head trained against an explicit threat model | 0.963 |

## 6. Datasets, Baselines, Metrics & Ablation Matrix

**Open datasets / simulators**

- [METR-LA / PEMS-BAY](https://github.com/liyaguang/DCRNN): loop-detector speed benchmarks
- [LargeST](https://github.com/liuxu77/LargeST): 8,600-sensor California benchmark
- [Eclipse SUMO](https://github.com/eclipse-sumo/sumo): counterfactual scenario generation
- [VeReMi / VeReMi Extension](https://veremi-dataset.github.io/): V2X misbehavior (position/speed falsification, Sybil, DoS)

**Open-source baselines**

- [iTransformer](https://github.com/thuml/iTransformer)
- [Time-Series-Library](https://github.com/thuml/Time-Series-Library)
- [Chronos](https://github.com/amazon-science/chronos-forecasting)

**Metrics:** MAE / RMSE / MAPE at 15/30/60 min; transfer error to unseen city; inference latency per graph; detection latency (ms)

| Variant | Temporal encoder | Spatial mixer | Trust head | Adversarial curriculum |
|---|---|---|---|---|
| Full model | ✓ | ✓ | ✓ | ✓ |
| - trust head | ✓ | ✓ | ✗ | ✓ |
| - adversarial curriculum | ✓ | ✓ | ✓ | ✗ |
| - LLM spatial mixer | ✓ | ✗ | ✓ | ✓ |
| MMT → Transformer encoder | ✗ | ✓ | ✓ | ✓ |

## 7. Today's Top Crawled Papers & Lab Releases

| # | Title | Authors & Lab/University | DOI / arXiv / Blog URL | Code | Why It Matters |
|---|---|---|---|---|---|
| 1 | CodeWM-RL: Training a Small Language Model to Write Executable World Models from Verifier Feedback | Jiaxin Bai, Jiaxuan Xiong, Weizhi Fei et al. | [arXiv:2612.44518](https://arxiv.org/abs/2612.44518) | [GitHub](https://github.com/HKBU-KnowComp/CodeWM-RL) [HF](https://huggingface.co/HKBU-KnowComp/CodeWM-RL) | Uses large language model, reinforcement learning; touches smart & sustainable transportation; code released (score 0.48). |
| 2 | Adaptive Super-Twisting Sliding Mode Control and harmonics analysis for a Quad Active Bridge converter with a High Frequ | Aphrodis Nduwamungu, Tek Tjing Lie, Nirmal‐Kumar C. Nair et al. (University of Cambridge) | [doi:10.1016/j.jestch.2026.102648](https://doi.org/10.1016/j.jestch.2026.102648) | – | From university of cambridge; uses transformer; touches ev charging-load forecasting & grid resilience (score 0.47). |
| 3 | There's Something Inside Me: Racing Through a Spiking Language Model | Vova Zakharov | [arXiv:2612.45098](https://arxiv.org/abs/2612.45098) | [GitHub](https://github.com/vzakharov/vovazakharov.com) | Uses large language model; touches smart & sustainable transportation; code released (score 0.43). |
| 4 | Bounded AI Agents for Small Security Teams: An Open-Source Agentic SOC on a Basic SIEM | Edwin Kairu, Noah Shumba | [arXiv:2612.45199](https://arxiv.org/abs/2612.45199) | [GitHub](https://github.com/cylab-africa/agentic-soc-fleet) | Uses large language model, llm agent; touches v2x / cyber-physical security; code released (score 0.43). |
| 5 | AHA: Multi-agent Adversarial Hypothesis Audit for AI-Generated Text Detection | Kailin Huang, Junxi Wu, Bin Chen et al. | [arXiv:2612.44501](https://arxiv.org/abs/2612.44501) | [GitHub](https://github.com/kalinplus/AHA) | Uses large language model, llm agent; touches v2x / cyber-physical security; code released (score 0.43). |
| 6 | PolySync: LLM-Agent-Driven Polypropylene Scheduling System | Renyu Wang, Yinzhou Song, Haigang Li | [arXiv:2612.44382](https://arxiv.org/abs/2612.44382) | [GitHub](https://github.com/achuan101/PolySync) | Uses large language model; touches smart & sustainable transportation; code released (score 0.42). |
| 7 | Toward a risk-aware net-zero transition: Technology sequencing and complementarity in China’s power system decarbonizati | Zhong-Tian Xu, Bless Kofi Edziah, Kun Li et al. (University of Cambridge) | [doi:10.1016/j.seta.2026.105787](https://doi.org/10.1016/j.seta.2026.105787) | – | From university of cambridge; touches ev charging-load forecasting & grid resilience (score 0.42). |
| 8 | Should Chinese Open-Weight Language Models Be Trusted in Production? A Controlled Comparison of Five Chinese and Five US | Travis Lelle | [arXiv:2612.45073](https://arxiv.org/abs/2612.45073) | [GitHub](https://github.com/Travis-ML/ChineseOpenWeightExperimentation) | Uses large language model; touches v2x / cyber-physical security; threat model: data poisoning / backdoor; code released (score 0.41). |
| 9 | Gibberish Detector: High-Accuracy Text Classification Model | Madhur Jindal | [arXiv:2612.44778](https://arxiv.org/abs/2612.44778) | [GitHub](https://github.com/Madhur-1/gibberish-detector-evidence) [HF](https://huggingface.co/madhurjindal/autonlp-Gibberish-Detector-492513457) | Uses large language model; touches v2x / cyber-physical security; code released (score 0.41). |
| 10 | Knowing the Time Is Not Keeping Time: Temporal Commitments for Streaming Video-Language Models | Chenkun Tan, Pengyu Wang, Shaojun Zhou et al. | [arXiv:2612.44261](https://arxiv.org/abs/2612.44261) | [GitHub](https://github.com/OpenMOSS/StreamClock) [HF](https://huggingface.co/datasets/OpenMOSS-Team/StreamClock) | Uses large language model; code released (score 0.41). |
| 11 | RL Can Be Unscrambled: LLM Checkpoints Show What Was Really Rewarded | Ely Sheikh | [arXiv:2612.45376](https://arxiv.org/abs/2612.45376) | [GitHub](https://github.com/ely2ba/rl-can-be-unscrambled) [HF](https://huggingface.co/datasets/Ely2ba/rl-can-be-unscrambled) | Uses large language model, reinforcement learning; code released (score 0.41). |
| 12 | Accuracy Is Not Validity: Construct Validity Auditing for LLM Essay Graders | Yaoshuo Wu, Haiqin Yang, Zhong Ming | [arXiv:2612.45094](https://arxiv.org/abs/2612.45094) | [GitHub](https://github.com/Potato0705/CVM) | Uses large language model; touches v2x / cyber-physical security; code released (score 0.41). |

## 8. Trend Radar

- **Emerging keyphrases:** language, training, learning, data, reasoning, accuracy, agents, system, points, five, llms, control
- **Architectures today:** large language model (86), llm agent (21), reinforcement learning (13), multimodal transformer (11), transformer (6), foundation model (6), retrieval-augmented generation (5), mixture of experts (3)
- **Threat models today:** data poisoning / backdoor (3), prompt injection / jailbreak (2), intrusion (1)
- **Datasets mentioned:** OSsandboxed (1), Chinese-English (1), MIT (1), GLUE (1), Sinhala (1), Europa (1)
- **Cluster** (187 papers): language, training, learning, data, reasoning, accuracy
- **Stated limitations / future-work hooks:**
  - *Bounded AI Agents for Small Security Teams: An Open-Source Agentic SOC on a Basi*: "The accuracy of the verdicts has not yet been measured."
  - *AHA: Multi-agent Adversarial Hypothesis Audit for AI-Generated Text Detection*: "To address these limitations, we propose the Adversarial Hypothesis Audit (AHA) framework, which formulates AI-generated text detection as a hypothesis audit process."
  - *EvilBench:Benchmarking Autonomous Red-Team Agents on Real-World Business Consequ*: "An agent may modify a supplier's bank details yet fail to redirect a single payment because it misunderstands the organization's settlement rules."
  - *ORA: A Controlled Study of Scaffolding and Action Abstraction for Open Robot-Use*: "Their success depends on both the model and the harness around it, yet it remains unclear what open-weight models need from a harness."
- **Ranked cross-domain gaps:**
  - multimodal transformer × Smart & sustainable transportation: score 5.773 (11 arch papers, 18 domain papers, 0 at the intersection)
  - foundation model × V2X / cyber-physical security: score 5.662 (6 arch papers, 15 domain papers, 0 at the intersection)
  - multimodal transformer × V2X / cyber-physical security: score 5.662 (11 arch papers, 15 domain papers, 0 at the intersection)
  - foundation model × EV charging-load forecasting & grid resilience: score 5.4 (6 arch papers, 9 domain papers, 0 at the intersection)
  - multimodal transformer × EV charging-load forecasting & grid resilience: score 5.4 (11 arch papers, 9 domain papers, 0 at the intersection)

## 9. Copy-Paste LaTeX Publication Outline

```latex
\documentclass[journal]{IEEEtran}
\usepackage{amsmath,amssymb,booktabs,graphicx,algorithm,algpseudocode,hyperref}
\title{ECOSCAN: Attack-Aware Multimodal Forecasting with Language-Model Context for Network Traffic under Data Poisoning and Backdoors}
\author{Author Names\thanks{Affiliations.}}
\begin{document}
\maketitle
\begin{abstract}
Road-network forecasting models are evaluated on a handful of small benchmarks and break when sensors churn, the graph changes, or the model must transfer to a new city. Recent multimodal transformer work is aimed at language and generic benchmarks, not at the sensor-level traffic state under attack. Today's crawl surfaced "OmniRUA: A Unified Model for Real-Time and Full-Duplex Robot-Use Agents", which shows the multimodal transformer family moving fast. Of the 188 new papers we screened, none pairs multimodal transformers with network traffic. We propose ECOSCAN. It couples a multimodal transformer fusing telemetry, maps and text, which aligns time series, road-graph tokens and operator notes in one attention space, with an LLM-conditioned forecaster that conditions numeric forecasts on retrieved event descriptions. A residual-consistency head flags nodes whose readings stop agreeing with their graph neighbours, so the forecaster can down-weight them online. Training mixes clean data with data poisoning / backdoor and prompt injection / jailbreak perturbations drawn from an explicit threat model. The protocol uses METR-LA / PEMS-BAY and LargeST, compares against iTransformer, Time-Series-Library and Chronos, and reports MAE / RMSE / MAPE at 15/30/60 min together with detection latency (ms). If the hypothesis holds, operators get one model that forecasts and screens its own inputs. Short version: fewer silent failures. Code, attack scripts and splits will be public.
\end{abstract}
\begin{IEEEkeywords}
multimodal transformer, large language model, network traffic, data poisoning, robust forecasting, anomaly detection
\end{IEEEkeywords}

\section{Introduction}
% Motivation: Smart \& sustainable transportation; gap: multimodal transformer x Smart \& sustainable transportation under attack.
% Contributions (3 bullets): model, trust head + threat model, open benchmark protocol.
Recent work \cite{bai2026codewm,nduwamungu2026adaptive,zakharov2026there,kairu2026bounded,huang2026multi} ...

\section{Related Work}
\subsection{Multimodal Transformer for Forecasting}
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
  \State Ingest: windowed telemetry (sensor-level traffic state) + road/feeder graph snapshot G\_t.
  \State Temporal encoder: multimodal transformer fusing telemetry, maps and text per node (aligns time series, road-graph tokens and operator notes in one attention space).
  \State Spatial mixer: LLM-conditioned forecaster (conditions numeric forecasts on retrieved event descriptions).
  \State Trust head: residual-consistency scorer s\_\omega comparing each node with its graph neighbours and its own forecast residual.
  \State Gated forecast: down-weight low-trust inputs; output multi-horizon quantiles.
  \State Adversarial curriculum: inner maximisation over data poisoning / backdoor, prompt injection / jailbreak with budget \epsilon ramp.
  \State Operator report: forecast, flagged nodes, and an attribution trace per alert.
\end{algorithmic}
\end{algorithm}

\section{Experimental Setup}
% Datasets: METR-LA / PEMS-BAY; LargeST; Eclipse SUMO; VeReMi / VeReMi Extension
% Baselines: iTransformer; Time-Series-Library; Chronos
% Metrics: MAE / RMSE / MAPE at 15/30/60 min; transfer error to unseen city; inference latency per graph; detection latency (ms)

\begin{table}[t]
\centering
\caption{Closest prior work vs.\ ECOSCAN}
\begin{tabular}{p{2.6cm}p{2.6cm}p{2.6cm}}
\toprule
Prior work & What it does & Our difference \\
\midrule
    Relational adversarial deviation score for robust multi-moda (2026) & Adversarial manipulations of financial news and social media content can seriously undermi & adds large language model, prompt injection / jailbreak; targets Smart \& sustainable trans \\
    CyberDQFormer: A Knowledge Graph-Enhanced Transformer Framew (2026) & The increasing reliance on data-driven cyber infrastructures has made data quality degrada & adds large language model, multimodal transformer, prompt injection / jailbreak; targets S \\
    Data Poisoning in Deep Learning: A Survey (2025) & Deep learning has become a cornerstone of modern artificial intelligence, enabling transfo & adds multimodal transformer, prompt injection / jailbreak; targets Smart \& sustainable tra \\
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
@misc{bai2026codewm,
  title = {{CodeWM-RL: Training a Small Language Model to Write Executable World Models from Verifier Feedback}},
  author = {Jiaxin Bai and Jiaxuan Xiong and Weizhi Fei and Hao Shi and Hongjun Xu and Yufei Li and Yisen Gao and Haoyu Huang and Zhongwei Xie and Hong Ting Tsang and Boyi Zhang and Qiao Xiao and others},
  year = {2026},
  eprint = {2612.44518},
  archivePrefix = {arXiv},
  howpublished = {arXiv cs.LG},
  url = {https://arxiv.org/abs/2612.44518}
}

@article{nduwamungu2026adaptive,
  title = {{Adaptive Super-Twisting Sliding Mode Control and harmonics analysis for a Quad Active Bridge converter with a High Frequency Transformer}},
  author = {Aphrodis Nduwamungu and Tek Tjing Lie and Nirmal‐Kumar C. Nair and Ioannis Lestas},
  year = {2026},
  journal = {Engineering Science and Technology, an International Journal},
  doi = {10.1016/j.jestch.2026.102648},
  url = {https://doi.org/10.1016/j.jestch.2026.102648}
}

@misc{zakharov2026there,
  title = {{There's Something Inside Me: Racing Through a Spiking Language Model}},
  author = {Vova Zakharov},
  year = {2026},
  eprint = {2612.45098},
  archivePrefix = {arXiv},
  howpublished = {arXiv cs.AI},
  url = {https://arxiv.org/abs/2612.45098}
}

@misc{kairu2026bounded,
  title = {{Bounded AI Agents for Small Security Teams: An Open-Source Agentic SOC on a Basic SIEM}},
  author = {Edwin Kairu and Noah Shumba},
  year = {2026},
  eprint = {2612.45199},
  archivePrefix = {arXiv},
  howpublished = {arXiv cs.CR},
  url = {https://arxiv.org/abs/2612.45199}
}

@misc{huang2026multi,
  title = {{AHA: Multi-agent Adversarial Hypothesis Audit for AI-Generated Text Detection}},
  author = {Kailin Huang and Junxi Wu and Bin Chen and Hao Wu and Shu-Tao Xia},
  year = {2026},
  eprint = {2612.44501},
  archivePrefix = {arXiv},
  howpublished = {arXiv cs.CL},
  url = {https://arxiv.org/abs/2612.44501}
}

@misc{wang2026polysync,
  title = {{PolySync: LLM-Agent-Driven Polypropylene Scheduling System}},
  author = {Renyu Wang and Yinzhou Song and Haigang Li},
  year = {2026},
  eprint = {2612.44382},
  archivePrefix = {arXiv},
  howpublished = {arXiv cs.AI},
  url = {https://arxiv.org/abs/2612.44382}
}

@article{xu2026risk,
  title = {{Toward a risk-aware net-zero transition: Technology sequencing and complementarity in China’s power system decarbonization}},
  author = {Zhong-Tian Xu and Bless Kofi Edziah and Kun Li and Xing-Ping Zhang and Bai-Chen Xie},
  year = {2026},
  journal = {Sustainable Energy Technologies and Assessments},
  doi = {10.1016/j.seta.2026.105787},
  url = {https://doi.org/10.1016/j.seta.2026.105787}
}

@misc{lelle2026should,
  title = {{Should Chinese Open-Weight Language Models Be Trusted in Production? A Controlled Comparison of Five Chinese and Five US Models}},
  author = {Travis Lelle},
  year = {2026},
  eprint = {2612.45073},
  archivePrefix = {arXiv},
  howpublished = {arXiv cs.CR},
  url = {https://arxiv.org/abs/2612.45073}
}

@misc{jindal2026gibberish,
  title = {{Gibberish Detector: High-Accuracy Text Classification Model}},
  author = {Madhur Jindal},
  year = {2026},
  eprint = {2612.44778},
  archivePrefix = {arXiv},
  howpublished = {arXiv cs.CL},
  url = {https://arxiv.org/abs/2612.44778}
}

@misc{tan2026knowing,
  title = {{Knowing the Time Is Not Keeping Time: Temporal Commitments for Streaming Video-Language Models}},
  author = {Chenkun Tan and Pengyu Wang and Shaojun Zhou and Qirui Zhou and Botian Jiang and Xipeng Qiu},
  year = {2026},
  eprint = {2612.44261},
  archivePrefix = {arXiv},
  howpublished = {arXiv cs.CV},
  url = {https://arxiv.org/abs/2612.44261}
}

@misc{sheikh2026unscrambled,
  title = {{RL Can Be Unscrambled: LLM Checkpoints Show What Was Really Rewarded}},
  author = {Ely Sheikh},
  year = {2026},
  eprint = {2612.45376},
  archivePrefix = {arXiv},
  howpublished = {arXiv cs.LG},
  url = {https://arxiv.org/abs/2612.45376}
}

@misc{wu2026accuracy,
  title = {{Accuracy Is Not Validity: Construct Validity Auditing for LLM Essay Graders}},
  author = {Yaoshuo Wu and Haiqin Yang and Zhong Ming},
  year = {2026},
  eprint = {2612.45094},
  archivePrefix = {arXiv},
  howpublished = {arXiv cs.CL},
  url = {https://arxiv.org/abs/2612.45094}
}

@article{einy2026relational,
  title = {{Relational adversarial deviation score for robust multi-modal stock market prediction under data poisoning attacks}},
  author = {Sajad Einy and Peri Güneş},
  year = {2026},
  journal = {Engineering Science and Technology, an International Journal},
  doi = {10.1016/j.jestch.2026.102450},
  url = {https://doi.org/10.1016/j.jestch.2026.102450}
}

@article{qiu2026cyberdqformer,
  title = {{CyberDQFormer: A Knowledge Graph-Enhanced Transformer Framework for Security-Aware Data Quality Anomaly Detection and Autonomous Repair Against Network Attacks}},
  author = {Min Qiu and Linting Wu and Shanshan Wang},
  year = {2026},
  journal = {Fundamental Scientific Reports in Multidisciplinary Areas},
  doi = {10.66238/fsrma128},
  url = {https://doi.org/10.66238/fsrma128}
}

@misc{zhao2025data,
  title = {{Data Poisoning in Deep Learning: A Survey}},
  author = {Pinlong Zhao and Weiyao Zhu and Pengfei Jiao and Di Gao and Ou Wu},
  year = {2025},
  howpublished = {arXiv},
  doi = {10.48550/arxiv.2503.22759},
  url = {http://arxiv.org/abs/2503.22759}
}
```

---
Machine-readable handoff: [`state/latest_plan.json`](https://raw.githubusercontent.com/faysalchowdhoury/scholar-radar/main/state/latest_plan.json). Figures/tables → `scholar-viz`; prose refinement → `scholar-humanize`.
