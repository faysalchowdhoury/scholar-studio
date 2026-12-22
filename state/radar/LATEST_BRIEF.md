# Scholar Radar Daily Brief: 2026-12-22

> 229 new works screened (openalex: 64, arxiv: 200, semantic_scholar: 100, crossref: 50, rss: 11). Profile: *ML for Smart & Sustainable Transportation and Grid-Interactive Cyber-Physical Systems*. Gap selected: **foundation model × Smart & sustainable transportation** (gap score 5.737).

## 1. Working Title & Target Venues

**AEGIS-ST: Attack-Aware Foundation-Model Forecasting with Language-Model Context for Network Traffic under Prompt Injection**

Target venues: IEEE T-ITS, KDD, NeurIPS, Transportation Research Part C, IEEE S&P, ACM CCS

## 2. Structured Abstract Draft

- **Background.** Road-network forecasting models are evaluated on a handful of small benchmarks and break when sensors churn, the graph changes, or the model must transfer to a new city.
- **Gap.** Recent foundation model work is aimed at language and generic benchmarks, not at the sensor-level traffic state under attack. Today's crawl surfaced "STR-Bamba: A Hybrid Encoder-Decoder Foundation Model Unifying Molecular String Representations" (IBM Research), which shows the foundation model family moving fast. Of the 229 new papers we screened, none pairs foundation models with network traffic.
- **Method.** We propose AEGIS-ST. It couples a pretrained time-series foundation model with lightweight adapters, which reuses a model pretrained on billions of time points and adapts it with a few thousand parameters, with an LLM-conditioned forecaster that conditions numeric forecasts on retrieved event descriptions. A residual-consistency head flags nodes whose readings stop agreeing with their graph neighbours, so the forecaster can down-weight them online. Training mixes clean data with prompt injection / jailbreak and adversarial examples perturbations drawn from an explicit threat model.
- **Evaluation.** The protocol uses METR-LA / PEMS-BAY and LargeST, compares against Chronos, TimesFM and Moirai (uni2ts), and reports MAE / RMSE / MAPE at 15/30/60 min together with detection latency (ms).
- **Contribution.** If the hypothesis holds, operators get one model that forecasts and screens its own inputs. Short version: fewer silent failures. Code, attack scripts and splits will be public.

**Full paragraph:**

Road-network forecasting models are evaluated on a handful of small benchmarks and break when sensors churn, the graph changes, or the model must transfer to a new city. Recent foundation model work is aimed at language and generic benchmarks, not at the sensor-level traffic state under attack. Today's crawl surfaced "STR-Bamba: A Hybrid Encoder-Decoder Foundation Model Unifying Molecular String Representations" (IBM Research), which shows the foundation model family moving fast. Of the 229 new papers we screened, none pairs foundation models with network traffic. We propose AEGIS-ST. It couples a pretrained time-series foundation model with lightweight adapters, which reuses a model pretrained on billions of time points and adapts it with a few thousand parameters, with an LLM-conditioned forecaster that conditions numeric forecasts on retrieved event descriptions. A residual-consistency head flags nodes whose readings stop agreeing with their graph neighbours, so the forecaster can down-weight them online. Training mixes clean data with prompt injection / jailbreak and adversarial examples perturbations drawn from an explicit threat model. The protocol uses METR-LA / PEMS-BAY and LargeST, compares against Chronos, TimesFM and Moirai (uni2ts), and reports MAE / RMSE / MAPE at 15/30/60 min together with detection latency (ms). If the hypothesis holds, operators get one model that forecasts and screens its own inputs. Short version: fewer silent failures. Code, attack scripts and splits will be public.

*Keywords:* foundation model, large language model, network traffic, prompt injection, robust forecasting, anomaly detection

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
6. Adversarial curriculum: inner maximisation over prompt injection / jailbreak, adversarial examples with budget $\epsilon$ ramp.
7. Operator report: forecast, flagged nodes, and an attribution trace per alert.

```text
telemetry + G_t ──► temporal encoder ──► spatial mixer ──► trust head ──► gated quantile forecast
                          ▲                                   │
                          └──── adversarial curriculum ◄──────┘ (inner max over threat set Δ)
```

## 5. Novelty Differentiation Table

Reverse-literature check (live, query: `foundation model large language model network traffic prompt injection robust forecasting anomaly detection`, 14 candidates). Minimum novelty distance: **0.955** → clear.

| # | Closest Prior Work | What It Does | Stated Gap | Our Proposed Method | Novelty Distance |
|---|---|---|---|---|---|
| 1 | [Large Language Models (LLMs) for Network Traffic Prediction: A Trend-Aware Hybrid Framewor](https://doi.org/10.1109/jiot.2025.3636129) (2025) | The explosive growth and increasing complexity of modern 5G/6G networks, driven by Internet-of-Things (IoT), industrial automation, and real‑time multimedia streaming, demand forecasting methods that address non‑station… | No stated limitation; method uses large language model | adds foundation model, adversarial examples, prompt injection / jailbreak; targets Smart & sustainable transportation; joint TSFM+LLM forecasting with an online trust head trained against an explicit threat model | 0.955 |
| 2 | [A Survey of Deep Learning and Foundation Models for Time Series Forecasting](http://arxiv.org/abs/2401.13912) (2024) | Deep Learning has been successfully applied to many application domains, yet its advantages have been slow to emerge for time series forecasting | No stated limitation; method uses foundation model, graph neural network, large language model, transformer | adds adversarial examples, prompt injection / jailbreak; targets Smart & sustainable transportation; joint TSFM+LLM forecasting with an online trust head trained against an explicit threat model | 0.965 |
| 3 | [Adversarial Vulnerabilities in Large Language Models for Time Series Forecasting](https://proceedings.mlr.press/v258/liu25l.html) (2025) | Large Language Models (LLMs) have recently demonstrated significant potential in time series forecasting, offering impressive capabilities in handling complex temporal data | However, their robustness and reliability in real-world applications remain under-explored, particularly concerning their susceptibility to adversarial attacks. | adds foundation model, prompt injection / jailbreak; targets Smart & sustainable transportation; joint TSFM+LLM forecasting with an online trust head trained against an explicit threat model | 0.967 |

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
| 1 | STR-Bamba: A Hybrid Encoder-Decoder Foundation Model Unifying Molecular String Representations | Emilio Vital Brazil, Victor Y. Shirasuna, Eduardo Soares et al. (IBM Research) | [arXiv:2612.35090](https://arxiv.org/abs/2612.35090) | [GitHub](https://github.com/PUC-Behring-AI/materials) [HF](https://huggingface.co/pbai/materials.str-bamba) | From ibm research; uses state space model, foundation model; code released (score 0.53). |
| 2 | Multi-advisor Learning-based Control for Event-driven Home Energy Management Toward Cost Efficiency and Energy Resilienc | Haoxuan Dong, Liangcai Xu, Hussain Kazmi et al. | [arXiv:2612.34310](https://arxiv.org/abs/2612.34310) | – | Touches ev charging-load forecasting & grid resilience (score 0.48). |
| 3 | Bringing real-time security oversight to AI agents |  (Google DeepMind) | [blog](https://deepmind.google/blog/bringing-real-time-security-oversight-to-ai-agents/) | – | From google deepmind; uses llm agent; same-day lab release (score 0.48). |
| 4 | What Can Be Built with Grid Foundation Models? Early Ideas from the GridFM Challenge | Alban Puech, Carmine Delle Femine, Leire Garin Atxaga et al. | [arXiv:2612.34488](https://arxiv.org/abs/2612.34488) | [HF](https://huggingface.co/spaces/gridfm/genco-challenge) | Uses foundation model; touches ev charging-load forecasting & grid resilience; code released (score 0.47). |
| 5 | Discovering temporal structure: an overview of hierarchical reinforcement learning | Martin Klissarov, Akhil Bagaria, Ziyan Luo et al. (Amazon Science) | [doi:10.1108/ftmal-11-2025-0130](https://doi.org/10.1108/ftmal-11-2025-0130) | – | From amazon science; uses foundation model, reinforcement learning (score 0.46). |
| 6 | From Causal Fragility to Causal Resilience: Enhancing Jailbreak Transferability | Haoguang Zhou, Jinghan Fu, Runqi Lin et al. (Microsoft Research, University of Oxford) | [arXiv:2612.32216](https://arxiv.org/abs/2612.32216) | – | From microsoft research, university of oxford; touches ev charging-load forecasting & grid resilience; threat model: prompt injection / jailbreak (score 0.44). |
| 7 | From Definitions to Validation: A Practical Approach to LLM-Based Social Determinants of Health Extraction | Andrea T. Fisher, B. Liu, A. Lakshmi et al. (Stanford University) | [doi:10.64898/2026.12.17.26370776](https://doi.org/10.64898/2026.12.17.26370776) | – | From stanford university; uses large language model; touches smart & sustainable transportation (score 0.44). |
| 8 | Toward GHz operation of nanoscale VO 2 current oscillators | Zsigmond Pollner, László Pósa, Tímea Nóra Török et al. (ETH Zurich) | [doi:10.1039/d6nr02632j](https://doi.org/10.1039/d6nr02632j) | – | From eth zurich; touches predictive energy & emissions modeling (score 0.43). |
| 9 | PocketGraph: Just-in-Time Knowledge Graphs for Efficient RAG | Senem Işık, Nina Mishra, Supriya Nagesh et al. (Amazon Science, Stanford University) | [arXiv:2612.31845](https://arxiv.org/abs/2612.31845) | – | From amazon science, stanford university; uses large language model, retrieval-augmented generation (score 0.42). |
| 10 | When the Model Holds the Scalpel: Breaking and Locking LLM Alignment in Weight Space | Baiyang Dai, Yuanda Xu | [arXiv:2612.35476](https://arxiv.org/abs/2612.35476) | [GitHub](https://github.com/xuyd16shenqi/wsp-safety) | Uses large language model, transformer; touches v2x / cyber-physical security; code released (score 0.42). |
| 11 | What Interventions Can Recover: Causal Laws in Separate, Fused and Near-Fused Neural Representations | Davide Bragetti (Anthropic) | [doi:10.5281/zenodo.25508366](https://doi.org/10.5281/zenodo.25508366) | – | From anthropic; uses transformer (score 0.42). |
| 12 | Questions as Codes: Correcting Multimodal Reasoning at Test Time | Jianfeng Chen, Meimei Zhang, Shangqing Shi et al. (Amazon Science) | [arXiv:2612.32278](https://arxiv.org/abs/2612.32278) | – | From amazon science; uses large language model, multimodal transformer (score 0.42). |

## 8. Trend Radar

- **Emerging keyphrases:** data, training, language, learning, agents, accuracy, reasoning, points, test, cost, llms, systems
- **Architectures today:** large language model (86), llm agent (31), multimodal transformer (20), transformer (19), reinforcement learning (14), foundation model (11), retrieval-augmented generation (7), mixture of experts (5)
- **Threat models today:** prompt injection / jailbreak (3), adversarial examples (1), privacy inference (1)
- **Datasets mentioned:** EWS (1), Detailed (1), SemEval-2015 (1)
- **Cluster** (218 papers): data, training, language, learning, agents, accuracy
- **Stated limitations / future-work hooks:**
  - *From Causal Fragility to Causal Resilience: Enhancing Jailbreak Transferability*: "Optimisation-based jailbreaking attacks can reliably elicit harmful behaviour from the source model, yet fail to consistently manipulate target models after transfer."
  - *Toward GHz operation of nanoscale VO 2 current oscillators*: "Due to their excellent scalability, reliability and sub-nanosecond, low-energy operation, VO2 Mott memristors lend themselves as the ideal hardware platform for the realization of such coupled current oscillators."
  - *Learning to Scale at Test Time: RL from LLM Feedback Loops*: "Reinforcement learning (RL) offers a way to develop these capabilities, but training on extensive interaction trajectories can be costly, and the value of different training data remains poorly understood."
  - *Direct Waveform Image-Based CNN and Vision Transformer Approaches for Short-Circ*: "Field-recorded validation and hardware implementation remain future work."
- **Ranked cross-domain gaps:**
  - foundation model × Smart & sustainable transportation: score 5.737 (11 arch papers, 17 domain papers, 0 at the intersection)
  - state space model × Smart & sustainable transportation: score 5.488 (2 arch papers, 17 domain papers, 0 at the intersection)
  - foundation model × Predictive energy & emissions modeling: score 5.349 (11 arch papers, 8 domain papers, 0 at the intersection)
  - multimodal transformer × Predictive energy & emissions modeling: score 5.349 (20 arch papers, 8 domain papers, 0 at the intersection)
  - multimodal transformer × EV charging-load forecasting & grid resilience: score 5.294 (20 arch papers, 7 domain papers, 0 at the intersection)

## 9. Copy-Paste LaTeX Publication Outline

```latex
\documentclass[journal]{IEEEtran}
\usepackage{amsmath,amssymb,booktabs,graphicx,algorithm,algpseudocode,hyperref}
\title{AEGIS-ST: Attack-Aware Foundation-Model Forecasting with Language-Model Context for Network Traffic under Prompt Injection}
\author{Author Names\thanks{Affiliations.}}
\begin{document}
\maketitle
\begin{abstract}
Road-network forecasting models are evaluated on a handful of small benchmarks and break when sensors churn, the graph changes, or the model must transfer to a new city. Recent foundation model work is aimed at language and generic benchmarks, not at the sensor-level traffic state under attack. Today's crawl surfaced "STR-Bamba: A Hybrid Encoder-Decoder Foundation Model Unifying Molecular String Representations" (IBM Research), which shows the foundation model family moving fast. Of the 229 new papers we screened, none pairs foundation models with network traffic. We propose AEGIS-ST. It couples a pretrained time-series foundation model with lightweight adapters, which reuses a model pretrained on billions of time points and adapts it with a few thousand parameters, with an LLM-conditioned forecaster that conditions numeric forecasts on retrieved event descriptions. A residual-consistency head flags nodes whose readings stop agreeing with their graph neighbours, so the forecaster can down-weight them online. Training mixes clean data with prompt injection / jailbreak and adversarial examples perturbations drawn from an explicit threat model. The protocol uses METR-LA / PEMS-BAY and LargeST, compares against Chronos, TimesFM and Moirai (uni2ts), and reports MAE / RMSE / MAPE at 15/30/60 min together with detection latency (ms). If the hypothesis holds, operators get one model that forecasts and screens its own inputs. Short version: fewer silent failures. Code, attack scripts and splits will be public.
\end{abstract}
\begin{IEEEkeywords}
foundation model, large language model, network traffic, prompt injection, robust forecasting, anomaly detection
\end{IEEEkeywords}

\section{Introduction}
% Motivation: Smart \& sustainable transportation; gap: foundation model x Smart \& sustainable transportation under attack.
% Contributions (3 bullets): model, trust head + threat model, open benchmark protocol.
Recent work \cite{brazil2026bamba,dong2026multi,anon2026bringing,puech2026what,klissarov2026discovering} ...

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
  \State Adversarial curriculum: inner maximisation over prompt injection / jailbreak, adversarial examples with budget \epsilon ramp.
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
    Large Language Models (LLMs) for Network Traffic Prediction: (2025) & The explosive growth and increasing complexity of modern 5G/6G networks, driven by Interne & adds foundation model, adversarial examples, prompt injection / jailbreak; targets Smart \& \\
    A Survey of Deep Learning and Foundation Models for Time Ser (2024) & Deep Learning has been successfully applied to many application domains, yet its advantage & adds adversarial examples, prompt injection / jailbreak; targets Smart \& sustainable trans \\
    Adversarial Vulnerabilities in Large Language Models for Tim (2025) & Large Language Models (LLMs) have recently demonstrated significant potential in time seri & adds foundation model, prompt injection / jailbreak; targets Smart \& sustainable transport \\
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
@misc{brazil2026bamba,
  title = {{STR-Bamba: A Hybrid Encoder-Decoder Foundation Model Unifying Molecular String Representations}},
  author = {Emilio Vital Brazil and Victor Y. Shirasuna and Eduardo Soares and Nathaniel Park and Dmitry Zubarev and Vidushi Sharma and Indra Priyadarsini and Renato Cerqueira},
  year = {2026},
  eprint = {2612.35090},
  archivePrefix = {arXiv},
  howpublished = {arXiv cs.AI},
  url = {https://arxiv.org/abs/2612.35090}
}

@misc{dong2026multi,
  title = {{Multi-advisor Learning-based Control for Event-driven Home Energy Management Toward Cost Efficiency and Energy Resilience}},
  author = {Haoxuan Dong and Liangcai Xu and Hussain Kazmi and Maomao Hu},
  year = {2026},
  eprint = {2612.34310},
  archivePrefix = {arXiv},
  howpublished = {arXiv eess.SY},
  url = {https://arxiv.org/abs/2612.34310}
}

@misc{anon2026bringing,
  title = {{Bringing real-time security oversight to AI agents}},
  author = {Anonymous},
  year = {2026},
  howpublished = {Google DeepMind blog},
  url = {https://deepmind.google/blog/bringing-real-time-security-oversight-to-ai-agents/}
}

@misc{puech2026what,
  title = {{What Can Be Built with Grid Foundation Models? Early Ideas from the GridFM Challenge}},
  author = {Alban Puech and Carmine Delle Femine and Leire Garin Atxaga and Asier Diaz-Iglesias and Juan Pablo Maroto Herrera and Ane Miren Florez-Tapia and Marco Quartulli and Izaro Goienetxea Urkizu and Weijie Xia and Bassant Elsisi and Ander Martinez Alonso and Evgenii Genov and others},
  year = {2026},
  eprint = {2612.34488},
  archivePrefix = {arXiv},
  howpublished = {arXiv cs.LG},
  url = {https://arxiv.org/abs/2612.34488}
}

@article{klissarov2026discovering,
  title = {{Discovering temporal structure: an overview of hierarchical reinforcement learning}},
  author = {Martin Klissarov and Akhil Bagaria and Ziyan Luo and George D. Konidaris and Doina Precup and Marlos C. Machado},
  year = {2026},
  journal = {Foundations and Trends® in Machine Learning},
  doi = {10.1108/ftmal-11-2025-0130},
  url = {https://doi.org/10.1108/ftmal-11-2025-0130}
}

@misc{zhou2026causal,
  title = {{From Causal Fragility to Causal Resilience: Enhancing Jailbreak Transferability}},
  author = {Haoguang Zhou and Jinghan Fu and Runqi Lin and Yuhao Wu and Suqin Yuan and Zhen Fang and Chris Russell and Tongliang Liu},
  year = {2026},
  eprint = {2612.32216},
  archivePrefix = {arXiv},
  howpublished = {arXiv},
  url = {https://arxiv.org/abs/2612.32216}
}

@article{fisher2026definitions,
  title = {{From Definitions to Validation: A Practical Approach to LLM-Based Social Determinants of Health Extraction}},
  author = {Andrea T. Fisher and B. Liu and A. Lakshmi and Raigan Traylor and Richard Gaus and Akshay Sanjay Chaudhari and Shipra Arya and Katherine Elizabeth Hekman and Elizabeth George},
  year = {2026},
  journal = {medRxiv},
  doi = {10.64898/2026.12.17.26370776},
  url = {https://doi.org/10.64898/2026.12.17.26370776}
}

@article{pollner2027operation,
  title = {{Toward GHz operation of nanoscale VO 2 current oscillators}},
  author = {Zsigmond Pollner and László Pósa and Tímea Nóra Török and Zoltán Balogh and Ádám Szlávik and Mihály Sebők and Heungsoo Kim and Alberto Piqué and János Volk and Juerg Leuthold and András Halbritter and Miklós Csontos},
  year = {2027},
  journal = {Nanoscale},
  doi = {10.1039/d6nr02632j},
  url = {https://doi.org/10.1039/d6nr02632j}
}

@misc{ik2026pocketgraph,
  title = {{PocketGraph: Just-in-Time Knowledge Graphs for Efficient RAG}},
  author = {Senem Işık and Nina Mishra and Supriya Nagesh and Amin Saberi and Tal Wagner},
  year = {2026},
  eprint = {2612.31845},
  archivePrefix = {arXiv},
  howpublished = {arXiv},
  url = {https://arxiv.org/abs/2612.31845}
}

@misc{dai2026when,
  title = {{When the Model Holds the Scalpel: Breaking and Locking LLM Alignment in Weight Space}},
  author = {Baiyang Dai and Yuanda Xu},
  year = {2026},
  eprint = {2612.35476},
  archivePrefix = {arXiv},
  howpublished = {arXiv cs.LG},
  url = {https://arxiv.org/abs/2612.35476}
}

@article{bragetti2026what,
  title = {{What Interventions Can Recover: Causal Laws in Separate, Fused and Near-Fused Neural Representations}},
  author = {Davide Bragetti},
  year = {2026},
  journal = {Zenodo (CERN European Organization for Nuclear Research)},
  doi = {10.5281/zenodo.25508366},
  url = {https://doi.org/10.5281/zenodo.25508366}
}

@misc{chen2026questions,
  title = {{Questions as Codes: Correcting Multimodal Reasoning at Test Time}},
  author = {Jianfeng Chen and Meimei Zhang and Shangqing Shi and Haoliang Zhang and Xiaoxuan Sun and Xander Zhang},
  year = {2026},
  eprint = {2612.32278},
  archivePrefix = {arXiv},
  howpublished = {arXiv},
  url = {https://arxiv.org/abs/2612.32278}
}

@article{chen2025large,
  title = {{Large Language Models (LLMs) for Network Traffic Prediction: A Trend-Aware Hybrid Framework}},
  author = {Yuzhou Chen and Kwok-Yan Lam and Feng Li},
  year = {2025},
  journal = {IEEE Internet of Things Journal},
  doi = {10.1109/jiot.2025.3636129},
  url = {https://doi.org/10.1109/jiot.2025.3636129}
}

@misc{miller2024survey,
  title = {{A Survey of Deep Learning and Foundation Models for Time Series Forecasting}},
  author = {John Arthur Miller and Mohammed Aldosari and Farah Saeed and Nasid Habib Barna and Subas Rana and Ismailcem Budak Arpinar},
  year = {2024},
  howpublished = {arXiv},
  doi = {10.48550/arxiv.2401.13912},
  url = {http://arxiv.org/abs/2401.13912}
}

@article{liu2025adversarial,
  title = {{Adversarial Vulnerabilities in Large Language Models for Time Series Forecasting}},
  author = {Fuqiang Liu and Sicong Jiang and Luis F. Miranda-Moreno and Seongjin Choi and Lijun Sun},
  year = {2025},
  journal = {International Conference on Artificial Intelligence and Statistics},
  doi = {10.48550/arxiv.2412.08099},
  url = {https://proceedings.mlr.press/v258/liu25l.html}
}
```

---
Machine-readable handoff: [`state/latest_plan.json`](https://raw.githubusercontent.com/faysalchowdhoury/scholar-radar/main/state/latest_plan.json). Figures/tables → `scholar-viz`; prose refinement → `scholar-humanize`.
