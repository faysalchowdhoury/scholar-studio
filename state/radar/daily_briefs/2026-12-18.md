# Scholar Radar Daily Brief: 2026-12-18

> 211 new works screened (openalex: 140, arxiv: 200, semantic_scholar: 100, crossref: 50, rss: 31). Profile: *ML for Smart & Sustainable Transportation and Grid-Interactive Cyber-Physical Systems*. Gap selected: **multimodal transformer × Predictive energy & emissions modeling** (gap score 5.171).

## 1. Working Title & Target Venues

**ECOSCAN: Attack-Aware Multimodal Forecasting with Language-Model Context for Vehicle Energy and Emissions under Prompt Injection**

Target venues: Applied Energy, IEEE T-ITS, Transportation Research Part D, NeurIPS (Datasets & Benchmarks), IEEE S&P, ACM CCS

## 2. Structured Abstract Draft

- **Background.** Energy and emissions estimates drive eco-routing, fleet electrification and carbon accounting, yet most models are fitted per vehicle type and degrade on unseen routes, weather and drivers.
- **Gap.** Recent multimodal transformer work is aimed at language and generic benchmarks, not at the trip-level energy and CO2 trace under attack. Today's crawl surfaced "Jailbreaking LLMs: A Survey of Attacks, Defenses and Evaluation" (Microsoft Research), which shows the multimodal transformer family moving fast. Of the 211 new papers we screened, none pairs multimodal transformers with vehicle energy & emissions.
- **Method.** We propose ECOSCAN. It couples a multimodal transformer fusing telemetry, maps and text, which aligns time series, road-graph tokens and operator notes in one attention space, with an LLM-conditioned forecaster that conditions numeric forecasts on retrieved event descriptions. A residual-consistency head flags nodes whose readings stop agreeing with their graph neighbours, so the forecaster can down-weight them online. Training mixes clean data with prompt injection / jailbreak and data poisoning / backdoor perturbations drawn from an explicit threat model.
- **Evaluation.** The protocol uses Vehicle Energy Dataset (VED) and eVED (extended VED), compares against iTransformer, Time-Series-Library and Chronos, and reports MAE / MAPE of trip energy (kWh, L) together with detection latency (ms).
- **Contribution.** If the hypothesis holds, operators get one model that forecasts and screens its own inputs. Short version: fewer silent failures. Code, attack scripts and splits will be public.

**Full paragraph:**

Energy and emissions estimates drive eco-routing, fleet electrification and carbon accounting, yet most models are fitted per vehicle type and degrade on unseen routes, weather and drivers. Recent multimodal transformer work is aimed at language and generic benchmarks, not at the trip-level energy and CO2 trace under attack. Today's crawl surfaced "Jailbreaking LLMs: A Survey of Attacks, Defenses and Evaluation" (Microsoft Research), which shows the multimodal transformer family moving fast. Of the 211 new papers we screened, none pairs multimodal transformers with vehicle energy & emissions. We propose ECOSCAN. It couples a multimodal transformer fusing telemetry, maps and text, which aligns time series, road-graph tokens and operator notes in one attention space, with an LLM-conditioned forecaster that conditions numeric forecasts on retrieved event descriptions. A residual-consistency head flags nodes whose readings stop agreeing with their graph neighbours, so the forecaster can down-weight them online. Training mixes clean data with prompt injection / jailbreak and data poisoning / backdoor perturbations drawn from an explicit threat model. The protocol uses Vehicle Energy Dataset (VED) and eVED (extended VED), compares against iTransformer, Time-Series-Library and Chronos, and reports MAE / MAPE of trip energy (kWh, L) together with detection latency (ms). If the hypothesis holds, operators get one model that forecasts and screens its own inputs. Short version: fewer silent failures. Code, attack scripts and splits will be public.

*Keywords:* multimodal transformer, large language model, vehicle energy & emissions, prompt injection, robust forecasting, anomaly detection

## 3. Problem Statement & Notation

Given a dynamic graph $G_t$ and a possibly manipulated history $\tilde{X}$, learn $f_\theta$ that forecasts trip-level energy and CO2 trace over horizon $H$ while producing per-node trust scores $s_\omega$, such that worst-case error under the threat set $\Delta$ stays within a factor $(1+\kappa)$ of clean error and detection latency stays below a safety budget $\tau$.

```latex
G_t = (\mathcal{V}, \mathcal{E}_t, \mathbf{A}_t)\ \text{dynamic graph of } N=|\mathcal{V}| \text{ nodes (stations / vehicles / sensors)}
\mathbf{X}_{t-L+1:t} \in \mathbb{R}^{N \times L \times F}\ \text{observed history},\ \mathbf{Y}_{t+1:t+H} \in \mathbb{R}^{N \times H}\ \text{targets}
\tilde{\mathbf{X}} = \mathbf{X} + \boldsymbol{\delta},\ \|\boldsymbol{\delta}\|_{p} \le \epsilon,\ \boldsymbol{\delta} \in \Delta_{\text{threat}}\ \text{(adversarial manipulation)}
f_\theta = h_\phi \circ g_\psi\ \text{with temporal encoder } g_\psi \text{ and graph mixer } h_\phi;\ s_\omega(\tilde{\mathbf{X}}) \in [0,1]^N\ \text{trust scores}
\min_\theta \ \mathbb{E}_{(\mathbf{X},\mathbf{Y})}\Big[\max_{\boldsymbol{\delta}\in\Delta}\ \ell\big(f_\theta(\tilde{\mathbf{X}} \odot s_\omega),\mathbf{Y}\big)\Big] + \lambda\, \mathcal{L}_{\text{detect}}(s_\omega)
```

## 4. Proposed System Architecture / Algorithm Pipeline

1. Ingest: windowed telemetry (trip-level energy and CO2 trace) + road/feeder graph snapshot $G_t$.
2. Temporal encoder: multimodal transformer fusing telemetry, maps and text per node (aligns time series, road-graph tokens and operator notes in one attention space).
3. Spatial mixer: LLM-conditioned forecaster (conditions numeric forecasts on retrieved event descriptions).
4. Trust head: residual-consistency scorer $s_\omega$ comparing each node with its graph neighbours and its own forecast residual.
5. Gated forecast: down-weight low-trust inputs; output multi-horizon quantiles.
6. Adversarial curriculum: inner maximisation over prompt injection / jailbreak, data poisoning / backdoor with budget $\epsilon$ ramp.
7. Operator report: forecast, flagged nodes, and an attribution trace per alert.

```text
telemetry + G_t ──► temporal encoder ──► spatial mixer ──► trust head ──► gated quantile forecast
                          ▲                                   │
                          └──── adversarial curriculum ◄──────┘ (inner max over threat set Δ)
```

## 5. Novelty Differentiation Table

Reverse-literature check (live, query: `multimodal transformer large language model vehicle energy & emissions prompt injection robust forecasting anomaly detection`, 14 candidates). Minimum novelty distance: **0.955** → clear.

| # | Closest Prior Work | What It Does | Stated Gap | Our Proposed Method | Novelty Distance |
|---|---|---|---|---|---|
| 1 | [Deep learning for multivariate time series anomaly detection: an evaluation of reconstruct](https://doi.org/10.1007/s10462-025-11401-9) (2025) | In the field of anomaly detection in time series, remarkable advances based on deep learning methodologies and, more specifically, reconstruction-based methods have been proposed | No stated limitation; method uses a conventional pipeline | adds large language model, multimodal transformer, data poisoning / backdoor; targets Predictive energy & emissions modeling; joint MMT+LLM forecasting with an online trust head trained against an explicit threat model | 0.955 |
| 2 | [Recent Advances in Transformer and Large Language Models for UAV Applications](https://doi.org/10.1145/3828658) (2026) | The rapid advancement of Transformer-based models has reshaped the landscape of uncrewed aerial vehicle (UAV) systems by enhancing perception, decision-making, and autonomy | No stated limitation; method uses large language model, reinforcement learning, transformer | adds multimodal transformer, data poisoning / backdoor, prompt injection / jailbreak; targets Predictive energy & emissions modeling; joint MMT+LLM forecasting with an online trust head trained against an explicit threat model | 0.966 |
| 3 | [Ethical and governance challenges of large language models in power and energy systems: a ](https://doi.org/10.1016/j.nexus.2026.100869) (2026) | Large Language Models (LLMs) are increasingly used for forecasting, monitoring, diagnostics, predictive maintenance, and decision support in power and energy systems, yet their deployment in safety-critical infrastructu… | No stated limitation; method uses large language model, llm agent, multimodal transformer, retrieval-augmented generation | adds data poisoning / backdoor, prompt injection / jailbreak; joint MMT+LLM forecasting with an online trust head trained against an explicit threat model | 0.966 |

## 6. Datasets, Baselines, Metrics & Ablation Matrix

**Open datasets / simulators**

- [Vehicle Energy Dataset (VED)](https://github.com/gsoh/VED): 383 vehicles, fuel/energy + GPS
- [eVED (extended VED)](https://github.com/zhangsl2013/eVED): map-matched VED with road attributes
- [Open Power System Data - time series](https://data.open-power-system-data.org/time_series/): grid carbon intensity proxy
- [VeReMi / VeReMi Extension](https://veremi-dataset.github.io/): V2X misbehavior (position/speed falsification, Sybil, DoS)

**Open-source baselines**

- [iTransformer](https://github.com/thuml/iTransformer)
- [Time-Series-Library](https://github.com/thuml/Time-Series-Library)
- [Chronos](https://github.com/amazon-science/chronos-forecasting)

**Metrics:** MAE / MAPE of trip energy (kWh, L); CO2 error (g/km); zero-shot error on unseen vehicles; calibration (PICP) of prediction intervals; detection latency (ms)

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
| 1 | Jailbreaking LLMs: A Survey of Attacks, Defenses and Evaluation | Safayat Bin Hakim, Kanchon Gharami, Nahid Farhady Ghalaty et al. (Microsoft Research) | [doi:10.1145/3875017](https://doi.org/10.1145/3875017) | – | From microsoft research; uses large language model, multimodal transformer; touches v2x / cyber-physical security; threat model: prompt injection / jailbreak (score 0.54). |
| 2 | NLGCL+: Naturally Existing Neighbour Layers Graph Contrastive Learning with Adaptive Sample Weighting for Multimodal Rec | Jinfeng Xu, Zheyu Chen, Shuo Yang et al. (Carnegie Mellon University) | [doi:10.1145/3806231](https://doi.org/10.1145/3806231) | [GitHub](https://github.com/Jinfeng-Xu/NLGCL-Plus) | From carnegie mellon university; uses graph neural network, multimodal transformer; code released (score 0.53). |
| 3 | Automatic Annotation and Analysis of Oral History Using LLMs: An Empirical Study of the Densho Digital Collection | Komala Subramanyam Cherukuri, Pranav Abishai Moses, Aisa Sakata et al. (UIUC) | [doi:10.1145/3849086](https://doi.org/10.1145/3849086) | [GitHub](https://github.com/kc6699c/LLM4OralHistoryAnalysis) | From uiuc; uses large language model, retrieval-augmented generation; code released (score 0.46). |
| 4 | The Evolution of Foundation Models for Power Systems: From Cross-Domain Foundation Models to Grid-Native Intelligence | Saleh Sadeghi Gougheri, Wei Sun | [arXiv:2612.28845](https://arxiv.org/abs/2612.28845) | – | Uses foundation model, multimodal transformer; touches ev charging-load forecasting & grid resilience (score 0.45). |
| 5 | Run Any Inference Engine in Its Own Container with a More Modular Dynamo | Alec Flowers (NVIDIA) | [blog](https://developer.nvidia.com/blog/run-any-inference-engine-in-its-own-container-with-a-more-modular-dynamo/) | – | From nvidia; uses large language model; same-day lab release (score 0.43). |
| 6 | Człowiek i Transformer - dwa odmienne sposoby przetwarzania informacji: W kierunku modelu ludzkiego systemu poznawczego | Waldemar Wietrzykowski (OpenAI) | [doi:10.5281/zenodo.25303082](https://doi.org/10.5281/zenodo.25303082) | – | From openai; uses transformer (score 0.43). |
| 7 | Sustainable and Resilient Hyperscale AI Data Centers: A Systematic Review and Integrated Multi-Domain Framework | Md Fazley Rafy, Muhammad Imran Hossain, Md. Salehin Seyam et al. | [arXiv:2612.28933](https://arxiv.org/abs/2612.28933) | – | Touches predictive energy & emissions modeling (score 0.41). |
| 8 | MARINER: Measuring and Modeling Repetition Harm for Multi-Epoch Data Mixing | Pinlin Xu, Suhas Kotha, Kaiyue Wen et al. | [arXiv:2612.28402](https://arxiv.org/abs/2612.28402) | [GitHub](https://github.com/Calvin-Xu/mariner) [HF](https://huggingface.co/datasets/Calvin-Xu/mariner-data) | Uses large language model; code released (score 0.41). |
| 9 | Protecting patient privacy in clinical foundation models | Sana Tonekaboni, Lena Stempfle, Sasha Ronaghi et al. (MIT, Stanford University) | [doi:10.1126/science.aeh8575](https://doi.org/10.1126/science.aeh8575) | – | From mit, stanford university; uses foundation model (score 0.41). |
| 10 | MIRA-MINT: A German Benchmark for Generating and Checking STEM Teaching Material with Language Models | Stefan Pietrusky | [arXiv:2612.29149](https://arxiv.org/abs/2612.29149) | [GitHub](https://github.com/stefanpietrusky/mira-mint) [HF](https://huggingface.co/datasets/pietrusky/mira-mint) | Uses large language model; code released (score 0.41). |
| 11 | Negotiation-Based Attacks on Language Model Agents | Abhimanyu Hans, Octavian Suciu, Kassem Fawaz et al. | [arXiv:2612.29325](https://arxiv.org/abs/2612.29325) | – | Uses large language model, llm agent; touches v2x / cyber-physical security; threat model: prompt injection / jailbreak (score 0.40). |
| 12 | Energy neutrality is not climate neutrality: how nutrient removal shapes emissions from sludge digestion and aeration co | Chenchen Zhou, José Matias | [arXiv:2612.28360](https://arxiv.org/abs/2612.28360) | – | Touches predictive energy & emissions modeling (score 0.40). |

## 8. Trend Radar

- **Emerging keyphrases:** data, language, training, learning, accuracy, agents, control, information, evaluation, text, tokens, systems
- **Architectures today:** large language model (77), llm agent (24), multimodal transformer (19), transformer (12), foundation model (11), reinforcement learning (10), mixture of experts (3), graph neural network (2)
- **Threat models today:** prompt injection / jailbreak (2), data poisoning / backdoor (1)
- **Datasets mentioned:** English (1)
- **Cluster** (205 papers): data, language, training, learning, accuracy, agents
- **Stated limitations / future-work hooks:**
  - *NLGCL+: Naturally Existing Neighbour Layers Graph Contrastive Learning with Adap*: "To address these limitations, we propose NLGCL, a novel and efficient contrastive learning framework that leverages the intrinsic structural properties of GNNs by constructing positive contrastive views from naturally re"
  - *The Evolution of Foundation Models for Power Systems: From Cross-Domain Foundati*: "The reviewed models are analyzed in terms of their architectures, data representations, training strategies, capabilities, and limitations."
  - *The Evolution of Foundation Models for Power Systems: From Cross-Domain Foundati*: "The findings indicate that forecasting and steady-state network analysis are the most developed applications, while real-time control, inverter-dominated dynamics, protection, restoration, planning, and integrated cyber-"
  - *A Study of Biases in LLM-Generated Musical Taste Profiles for Recommendation*: "However, it remains unclear whether users perceive these profiles as accurate representations of their preferences, which is key for trust and usability."
- **Ranked cross-domain gaps:**
  - multimodal transformer × Predictive energy & emissions modeling: score 5.171 (19 arch papers, 5 domain papers, 0 at the intersection)
  - foundation model × Predictive energy & emissions modeling: score 5.171 (11 arch papers, 5 domain papers, 0 at the intersection)
  - state space model × Smart & sustainable transportation: score 4.789 (2 arch papers, 21 domain papers, 0 at the intersection)
  - mixture of experts × Smart & sustainable transportation: score 4.58 (3 arch papers, 21 domain papers, 0 at the intersection)
  - state space model × V2X / cyber-physical security: score 4.363 (2 arch papers, 10 domain papers, 0 at the intersection)

## 9. Copy-Paste LaTeX Publication Outline

```latex
\documentclass[journal]{IEEEtran}
\usepackage{amsmath,amssymb,booktabs,graphicx,algorithm,algpseudocode,hyperref}
\title{ECOSCAN: Attack-Aware Multimodal Forecasting with Language-Model Context for Vehicle Energy and Emissions under Prompt Injection}
\author{Author Names\thanks{Affiliations.}}
\begin{document}
\maketitle
\begin{abstract}
Energy and emissions estimates drive eco-routing, fleet electrification and carbon accounting, yet most models are fitted per vehicle type and degrade on unseen routes, weather and drivers. Recent multimodal transformer work is aimed at language and generic benchmarks, not at the trip-level energy and CO2 trace under attack. Today's crawl surfaced "Jailbreaking LLMs: A Survey of Attacks, Defenses and Evaluation" (Microsoft Research), which shows the multimodal transformer family moving fast. Of the 211 new papers we screened, none pairs multimodal transformers with vehicle energy \& emissions. We propose ECOSCAN. It couples a multimodal transformer fusing telemetry, maps and text, which aligns time series, road-graph tokens and operator notes in one attention space, with an LLM-conditioned forecaster that conditions numeric forecasts on retrieved event descriptions. A residual-consistency head flags nodes whose readings stop agreeing with their graph neighbours, so the forecaster can down-weight them online. Training mixes clean data with prompt injection / jailbreak and data poisoning / backdoor perturbations drawn from an explicit threat model. The protocol uses Vehicle Energy Dataset (VED) and eVED (extended VED), compares against iTransformer, Time-Series-Library and Chronos, and reports MAE / MAPE of trip energy (kWh, L) together with detection latency (ms). If the hypothesis holds, operators get one model that forecasts and screens its own inputs. Short version: fewer silent failures. Code, attack scripts and splits will be public.
\end{abstract}
\begin{IEEEkeywords}
multimodal transformer, large language model, vehicle energy \& emissions, prompt injection, robust forecasting, anomaly detection
\end{IEEEkeywords}

\section{Introduction}
% Motivation: Predictive energy \& emissions modeling; gap: multimodal transformer x Predictive energy \& emissions modeling under attack.
% Contributions (3 bullets): model, trust head + threat model, open benchmark protocol.
Recent work \cite{hakim2026jailbreaking,xu2026nlgcl,cherukuri2026automatic,gougheri2026evolution,flowers2026inference} ...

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
  \State Ingest: windowed telemetry (trip-level energy and CO2 trace) + road/feeder graph snapshot G\_t.
  \State Temporal encoder: multimodal transformer fusing telemetry, maps and text per node (aligns time series, road-graph tokens and operator notes in one attention space).
  \State Spatial mixer: LLM-conditioned forecaster (conditions numeric forecasts on retrieved event descriptions).
  \State Trust head: residual-consistency scorer s\_\omega comparing each node with its graph neighbours and its own forecast residual.
  \State Gated forecast: down-weight low-trust inputs; output multi-horizon quantiles.
  \State Adversarial curriculum: inner maximisation over prompt injection / jailbreak, data poisoning / backdoor with budget \epsilon ramp.
  \State Operator report: forecast, flagged nodes, and an attribution trace per alert.
\end{algorithmic}
\end{algorithm}

\section{Experimental Setup}
% Datasets: Vehicle Energy Dataset (VED); eVED (extended VED); Open Power System Data - time series; VeReMi / VeReMi Extension
% Baselines: iTransformer; Time-Series-Library; Chronos
% Metrics: MAE / MAPE of trip energy (kWh, L); CO2 error (g/km); zero-shot error on unseen vehicles; calibration (PICP) of prediction intervals; detection latency (ms)

\begin{table}[t]
\centering
\caption{Closest prior work vs.\ ECOSCAN}
\begin{tabular}{p{2.6cm}p{2.6cm}p{2.6cm}}
\toprule
Prior work & What it does & Our difference \\
\midrule
    Deep learning for multivariate time series anomaly detection (2025) & In the field of anomaly detection in time series, remarkable advances based on deep learni & adds large language model, multimodal transformer, data poisoning / backdoor; targets Pred \\
    Recent Advances in Transformer and Large Language Models for (2026) & The rapid advancement of Transformer-based models has reshaped the landscape of uncrewed a & adds multimodal transformer, data poisoning / backdoor, prompt injection / jailbreak; targ \\
    Ethical and governance challenges of large language models i (2026) & Large Language Models (LLMs) are increasingly used for forecasting, monitoring, diagnostic & adds data poisoning / backdoor, prompt injection / jailbreak; joint MMT+LLM forecasting wi \\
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
@article{hakim2026jailbreaking,
  title = {{Jailbreaking LLMs: A Survey of Attacks, Defenses and Evaluation}},
  author = {Safayat Bin Hakim and Kanchon Gharami and Nahid Farhady Ghalaty and Shafika Showkat Moni and Shouhuai Xu and Houbing Herbert Song},
  year = {2026},
  journal = {ACM Computing Surveys},
  doi = {10.1145/3875017},
  url = {https://doi.org/10.1145/3875017}
}

@article{xu2026nlgcl,
  title = {{NLGCL+: Naturally Existing Neighbour Layers Graph Contrastive Learning with Adaptive Sample Weighting for Multimodal Recommendation}},
  author = {Jinfeng Xu and Zheyu Chen and Shuo Yang and Jinze Li and Hewei Wang and Wei William Wang and Xiping Hu and Edith C.‐H. Ngai},
  year = {2026},
  journal = {ACM Transactions on Recommender Systems},
  doi = {10.1145/3806231},
  url = {https://doi.org/10.1145/3806231}
}

@article{cherukuri2026automatic,
  title = {{Automatic Annotation and Analysis of Oral History Using LLMs: An Empirical Study of the Densho Digital Collection}},
  author = {Komala Subramanyam Cherukuri and Pranav Abishai Moses and Aisa Sakata and Jiangping Chen and Haihua Chen},
  year = {2026},
  journal = {Journal on Computing and Cultural Heritage},
  doi = {10.1145/3849086},
  url = {https://doi.org/10.1145/3849086}
}

@misc{gougheri2026evolution,
  title = {{The Evolution of Foundation Models for Power Systems: From Cross-Domain Foundation Models to Grid-Native Intelligence}},
  author = {Saleh Sadeghi Gougheri and Wei Sun},
  year = {2026},
  eprint = {2612.28845},
  archivePrefix = {arXiv},
  howpublished = {arXiv cs.LG},
  url = {https://arxiv.org/abs/2612.28845}
}

@misc{flowers2026inference,
  title = {{Run Any Inference Engine in Its Own Container with a More Modular Dynamo}},
  author = {Alec Flowers},
  year = {2026},
  howpublished = {NVIDIA blog},
  url = {https://developer.nvidia.com/blog/run-any-inference-engine-in-its-own-container-with-a-more-modular-dynamo/}
}

@article{wietrzykowski2026owiek,
  title = {{Człowiek i Transformer - dwa odmienne sposoby przetwarzania informacji: W kierunku modelu ludzkiego systemu poznawczego}},
  author = {Waldemar Wietrzykowski},
  year = {2026},
  journal = {Zenodo (CERN European Organization for Nuclear Research)},
  doi = {10.5281/zenodo.25303082},
  url = {https://doi.org/10.5281/zenodo.25303082}
}

@misc{rafy2026sustainable,
  title = {{Sustainable and Resilient Hyperscale AI Data Centers: A Systematic Review and Integrated Multi-Domain Framework}},
  author = {Md Fazley Rafy and Muhammad Imran Hossain and Md. Salehin Seyam and Whashak Faeid and Syed Mithun Ali},
  year = {2026},
  eprint = {2612.28933},
  archivePrefix = {arXiv},
  howpublished = {arXiv eess.SY},
  url = {https://arxiv.org/abs/2612.28933}
}

@misc{xu2026mariner,
  title = {{MARINER: Measuring and Modeling Repetition Harm for Multi-Epoch Data Mixing}},
  author = {Pinlin Xu and Suhas Kotha and Kaiyue Wen and William Held and Percy Liang},
  year = {2026},
  eprint = {2612.28402},
  archivePrefix = {arXiv},
  howpublished = {arXiv cs.LG},
  url = {https://arxiv.org/abs/2612.28402}
}

@article{tonekaboni2026protecting,
  title = {{Protecting patient privacy in clinical foundation models}},
  author = {Sana Tonekaboni and Lena Stempfle and Sasha Ronaghi and Corinna Coupette and Ivan Glenn Cohen and Emily Alsentzer and Marzyeh Ghassemi},
  year = {2026},
  journal = {Science},
  doi = {10.1126/science.aeh8575},
  url = {https://doi.org/10.1126/science.aeh8575}
}

@misc{pietrusky2026mira,
  title = {{MIRA-MINT: A German Benchmark for Generating and Checking STEM Teaching Material with Language Models}},
  author = {Stefan Pietrusky},
  year = {2026},
  eprint = {2612.29149},
  archivePrefix = {arXiv},
  howpublished = {arXiv cs.CL},
  url = {https://arxiv.org/abs/2612.29149}
}

@misc{hans2026negotiation,
  title = {{Negotiation-Based Attacks on Language Model Agents}},
  author = {Abhimanyu Hans and Octavian Suciu and Kassem Fawaz and Tom Goldstein and Eugene Bagdasarian and Adrià Gascón},
  year = {2026},
  eprint = {2612.29325},
  archivePrefix = {arXiv},
  howpublished = {arXiv cs.CR},
  url = {https://arxiv.org/abs/2612.29325}
}

@misc{zhou2026energy,
  title = {{Energy neutrality is not climate neutrality: how nutrient removal shapes emissions from sludge digestion and aeration control}},
  author = {Chenchen Zhou and José Matias},
  year = {2026},
  eprint = {2612.28360},
  archivePrefix = {arXiv},
  howpublished = {arXiv eess.SY},
  url = {https://arxiv.org/abs/2612.28360}
}

@article{yahya2025deep,
  title = {{Deep learning for multivariate time series anomaly detection: an evaluation of reconstruction-based methods}},
  author = {Mohammed A. Yahya and Antonio R. Moya and Sebastián Ventura},
  year = {2025},
  journal = {Artificial Intelligence Review},
  doi = {10.1007/s10462-025-11401-9},
  url = {https://doi.org/10.1007/s10462-025-11401-9}
}

@article{kheddar2026recent,
  title = {{Recent Advances in Transformer and Large Language Models for UAV Applications}},
  author = {Hamza Kheddar and Yassine Habchi and Mohamed Chahine Ghanem and Mustapha Hemis and Dusit Tao Niyato},
  year = {2026},
  journal = {ACM Computing Surveys},
  doi = {10.1145/3828658},
  url = {https://doi.org/10.1145/3828658}
}

@article{sulaima2026ethical,
  title = {{Ethical and governance challenges of large language models in power and energy systems: a review and framework for responsible AI deployment}},
  author = {Mohamad Fani Sulaima and Sunny Arora and Ondřej Krejcar and Lukáš Herout and Hamidreza Namazi},
  year = {2026},
  journal = {Energy Nexus},
  doi = {10.1016/j.nexus.2026.100869},
  url = {https://doi.org/10.1016/j.nexus.2026.100869}
}
```

---
Machine-readable handoff: [`state/latest_plan.json`](https://raw.githubusercontent.com/faysalchowdhoury/scholar-radar/main/state/latest_plan.json). Figures/tables → `scholar-viz`; prose refinement → `scholar-humanize`.
