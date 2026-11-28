# Scholar Radar Daily Brief: 2026-11-28

> 41 new works screened (openalex: 102, arxiv: 200, semantic_scholar: 100, crossref: 50, rss: 2). Profile: *ML for Smart & Sustainable Transportation and Grid-Interactive Cyber-Physical Systems*. Gap selected: **foundation model × Smart & sustainable transportation** (gap score 5.349).

## 1. Working Title & Target Venues

**AEGIS-ST: Attack-Aware Foundation-Model Forecasting with Agentic Triage for Network Traffic under Privacy Inference Attacks**

Target venues: IEEE T-ITS, KDD, NeurIPS, Transportation Research Part C, IEEE S&P, ACM CCS

## 2. Structured Abstract Draft

- **Background.** Road-network forecasting models are evaluated on a handful of small benchmarks and break when sensors churn, the graph changes, or the model must transfer to a new city.
- **Gap.** Recent foundation model work is aimed at language and generic benchmarks, not at the sensor-level traffic state under attack. Today's crawl surfaced "SEEK: Self-Evolution through Execution Knowledge for Agentic Robot Manipulation" (Microsoft Research), which shows the foundation model family moving fast. Of the 41 new papers we screened, none pairs foundation models with network traffic.
- **Method.** We propose AEGIS-ST. It couples a pretrained time-series foundation model with lightweight adapters, which reuses a model pretrained on billions of time points and adapts it with a few thousand parameters, with a tool-using LLM agent for operator triage that calls forecasting and detection tools, then explains its decision trace to an operator. A residual-consistency head flags nodes whose readings stop agreeing with their graph neighbours, so the forecaster can down-weight them online. Training mixes clean data with privacy inference and privacy inference perturbations drawn from an explicit threat model.
- **Evaluation.** The protocol uses METR-LA / PEMS-BAY and LargeST, compares against Chronos, TimesFM and Moirai (uni2ts), and reports MAE / RMSE / MAPE at 15/30/60 min together with detection latency (ms).
- **Contribution.** If the hypothesis holds, operators get one model that forecasts and screens its own inputs. Short version: fewer silent failures. Code, attack scripts and splits will be public.

**Full paragraph:**

Road-network forecasting models are evaluated on a handful of small benchmarks and break when sensors churn, the graph changes, or the model must transfer to a new city. Recent foundation model work is aimed at language and generic benchmarks, not at the sensor-level traffic state under attack. Today's crawl surfaced "SEEK: Self-Evolution through Execution Knowledge for Agentic Robot Manipulation" (Microsoft Research), which shows the foundation model family moving fast. Of the 41 new papers we screened, none pairs foundation models with network traffic. We propose AEGIS-ST. It couples a pretrained time-series foundation model with lightweight adapters, which reuses a model pretrained on billions of time points and adapts it with a few thousand parameters, with a tool-using LLM agent for operator triage that calls forecasting and detection tools, then explains its decision trace to an operator. A residual-consistency head flags nodes whose readings stop agreeing with their graph neighbours, so the forecaster can down-weight them online. Training mixes clean data with privacy inference and privacy inference perturbations drawn from an explicit threat model. The protocol uses METR-LA / PEMS-BAY and LargeST, compares against Chronos, TimesFM and Moirai (uni2ts), and reports MAE / RMSE / MAPE at 15/30/60 min together with detection latency (ms). If the hypothesis holds, operators get one model that forecasts and screens its own inputs. Short version: fewer silent failures. Code, attack scripts and splits will be public.

*Keywords:* foundation model, llm agent, network traffic, privacy inference, robust forecasting, anomaly detection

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
3. Spatial mixer: tool-using LLM agent for operator triage (calls forecasting and detection tools, then explains its decision trace to an operator).
4. Trust head: residual-consistency scorer $s_\omega$ comparing each node with its graph neighbours and its own forecast residual.
5. Gated forecast: down-weight low-trust inputs; output multi-horizon quantiles.
6. Adversarial curriculum: inner maximisation over privacy inference with budget $\epsilon$ ramp.
7. Operator report: forecast, flagged nodes, and an attribution trace per alert.

```text
telemetry + G_t ──► temporal encoder ──► spatial mixer ──► trust head ──► gated quantile forecast
                          ▲                                   │
                          └──── adversarial curriculum ◄──────┘ (inner max over threat set Δ)
```

## 5. Novelty Differentiation Table

Reverse-literature check (offline, query: `foundation model llm agent network traffic privacy inference robust forecasting anomaly detection`, 39 candidates). Minimum novelty distance: **0.92** → clear.

| # | Closest Prior Work | What It Does | Stated Gap | Our Proposed Method | Novelty Distance |
|---|---|---|---|---|---|
| 1 | [SEEK: Self-Evolution through Execution Knowledge for Agentic Robot Manipulation](https://arxiv.org/abs/2611.33915) (2026) | General-purpose multimodal foundation models enable robots to adapt during deployment from observations and execution feedback, without task-specific demonstrations or training | No stated limitation; method uses foundation model, llm agent, multimodal transformer | adds privacy inference; targets Smart & sustainable transportation; joint TSFM+Agent forecasting with an online trust head trained against an explicit threat model | 0.92 |
| 2 | [FORK: Co-Evolving Safe Disclosure and Decision Skills Against Attackers Who Read Every Ref](https://arxiv.org/abs/2611.33879) (2026) | When a guardrail rejects an LLM agent's action, its message reaches any attacker observing the trajectory: a fixed refusal leaves benign users unable to recover, whereas an explanation can tell the attacker what to try … | No stated limitation; method uses large language model, llm agent | adds foundation model, privacy inference; targets Smart & sustainable transportation; joint TSFM+Agent forecasting with an online trust head trained against an explicit threat model | 0.971 |
| 3 | [Few-Shot Adaptation of Vision-Language Models via Agentic Model Editing](https://arxiv.org/abs/2611.34036) (2026) | Few-shot adaptation transfers pretrained Vision-Language Models (VLMs) to new domains using a small set of labeled images | No stated limitation; method uses large language model, llm agent, multimodal transformer | adds foundation model, privacy inference; targets Smart & sustainable transportation; joint TSFM+Agent forecasting with an online trust head trained against an explicit threat model | 0.973 |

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
- [ART](https://github.com/Trusted-AI/adversarial-robustness-toolbox)

**Metrics:** MAE / RMSE / MAPE at 15/30/60 min; transfer error to unseen city; inference latency per graph; detection latency (ms)

| Variant | Temporal encoder | Spatial mixer | Trust head | Adversarial curriculum |
|---|---|---|---|---|
| Full model | ✓ | ✓ | ✓ | ✓ |
| - trust head | ✓ | ✓ | ✗ | ✓ |
| - adversarial curriculum | ✓ | ✓ | ✓ | ✗ |
| - Agent spatial mixer | ✓ | ✗ | ✓ | ✓ |
| TSFM → Transformer encoder | ✗ | ✓ | ✓ | ✓ |

## 7. Today's Top Crawled Papers & Lab Releases

| # | Title | Authors & Lab/University | DOI / arXiv / Blog URL | Code | Why It Matters |
|---|---|---|---|---|---|
| 1 | Investigating traffic impacts of arterial cooperative driving automation on traffic flow via X-in-the-loop experiments | Hao Liu, Alex A. Kurzhanskiy, Wanshi Hong et al. (UC Berkeley) | [doi:10.1080/15472450.2026.2769177](https://doi.org/10.1080/15472450.2026.2769177) | – | From uc berkeley; touches smart & sustainable transportation (score 0.61). |
| 2 | SEVERE++: Evaluating Benchmark Sensitivity in Generalization of Video Representation Learning | Fida Mohammad Thoker, Letian Jiang, Chen Zhao et al. (University of Oxford) | [doi:10.1007/s11263-026-03073-x](https://doi.org/10.1007/s11263-026-03073-x) | [GitHub](https://github.com/fmthoker/SEVERE-BENCHMARK-plus-plus) | From university of oxford; uses transformer; code released (score 0.52). |
| 3 | Meta-Learned Modality-Weighted Knowledge Distillation for Robust Multi-Modal Learning with Missing Data | Wang Hu, Salma Hassan, Yuyuan Liu et al. (University of Oxford) | [doi:10.53941/tgina.2026.100010](https://doi.org/10.53941/tgina.2026.100010) | [GitHub](https://github.com/billhhh/MetaKD) | From university of oxford; uses multimodal transformer; code released (score 0.50). |
| 4 | FORK: Co-Evolving Safe Disclosure and Decision Skills Against Attackers Who Read Every Refusal | Hieu Man, Chao Shang, Rui Dong et al. (Amazon Science) | [doi:10.48550/arxiv.2611.33879](https://arxiv.org/abs/2611.33879) | – | From amazon science; uses large language model, llm agent; touches v2x / cyber-physical security (score 0.50). |
| 5 | Failure Broadens, Success Sharpens: Continual Adaptation of Tool-Use Agents Across Diverse Tasks with Dual-Polarity Memo | Tianmai M. Zhang, Hoda Shajari, Amr Hendy et al. (Microsoft Research, University of Washington) | [doi:10.48550/arxiv.2611.33612](https://arxiv.org/abs/2611.33612) | – | From microsoft research, university of washington; uses large language model; touches smart & sustainable transportation (score 0.48). |
| 6 | Long-Horizon Planning with Latent World Models via Graph Anchors | Syed Nazmus Sakib, Abdul Monaf Chowdhury, Peizhen Li et al. (University of Oxford) | [doi:10.48550/arxiv.2611.34509](https://arxiv.org/abs/2611.34509) | – | From university of oxford; touches smart & sustainable transportation (score 0.45). |
| 7 | Optimization of a Hybrid Solar-Biogas-Battery Energy Storage Microgrid: A Case Study | John Elomunait, Jesse Thornburg (Carnegie Mellon University) | [doi:10.48550/arxiv.2611.33593](https://arxiv.org/abs/2611.33593) | – | From carnegie mellon university; touches ev charging-load forecasting & grid resilience (score 0.45). |
| 8 | X-Matte: VAE-Free Pixel-Space Flow Matching for Single-Step Image Matting | Zanyi Wang, Jiaang Li, Dengyang Jiang et al. (University of Cambridge) | [doi:10.48550/arxiv.2611.33874](https://arxiv.org/abs/2611.33874) | – | From university of cambridge; touches smart & sustainable transportation (score 0.45). |
| 9 | Spatio-temporal pricing optimization for ultra-large EV charging stations considering user behavior | Xiuxian Wang, Shirui Zeng, Honggang Wang et al. | [doi:10.1016/j.cor.2026.107748](https://doi.org/10.1016/j.cor.2026.107748) | – | Touches ev charging-load forecasting & grid resilience (score 0.45). |
| 10 | PeerReveal: Learning to Generalize in AI Peer Review Detection | Zi Li, André V. Duarte, Lei Li (Carnegie Mellon University) | [doi:10.48550/arxiv.2611.33555](https://arxiv.org/abs/2611.33555) | – | From carnegie mellon university; touches v2x / cyber-physical security (score 0.43). |
| 11 | SEEK: Self-Evolution through Execution Knowledge for Agentic Robot Manipulation | Zeyang Guan, Qihao Zhao, Rui Gong et al. (Microsoft Research) | [doi:10.48550/arxiv.2611.33915](https://arxiv.org/abs/2611.33915) | – | From microsoft research; uses foundation model, llm agent (score 0.42). |
| 12 | SentryWard: Formal Verification of Warp-Specialized GPU Kernels | Mengdi Wu, Sreeram Vennam, Stephen Mell et al. (Stanford University, Carnegie Mellon University) | [doi:10.48550/arxiv.2611.33817](https://arxiv.org/abs/2611.33817) | [GitHub](https://github.com/gpu-verifier/sentryward) | From stanford university, carnegie mellon university; code released (score 0.42). |

## 8. Trend Radar

- **Emerging keyphrases:** learning, graph, knowledge, agent, data, image, training, optimization, video, adaptation, memory, evaluation
- **Architectures today:** llm agent (8), large language model (7), multimodal transformer (4), reinforcement learning (3), foundation model (2), diffusion model (2), transformer (1)
- **Threat models today:** privacy inference (1)
- **Datasets mentioned:** –
- **Cluster** (38 papers): learning, graph, knowledge, agent, data, image
- **Stated limitations / future-work hooks:**
  - *SEVERE++: Evaluating Benchmark Sensitivity in Generalization of Video Representa*: "These findings provide a detailed understanding of the capabilities and limitations of current video representation learning approaches and establish a unified benchmark for developing robust and transferable video repre"
  - *Meta-Learned Modality-Weighted Knowledge Distillation for Robust Multi-Modal Lea*: "However, existing approaches often fail to explicitly model modality importance and struggle to maintain performance when critical modalities are missing."
  - *Failure Broadens, Success Sharpens: Continual Adaptation of Tool-Use Agents Acro*: "Large language model agents can self-improve over time by utilizing procedural memory derived from prior task trajectories, yet the distinct utilities of memories derived from local successes and failures remain underexp"
  - *X-Matte: VAE-Free Pixel-Space Flow Matching for Single-Step Image Matting*: "To address these limitations, we propose X-Matte, a VAE-free pixel-space flow matching framework for single-step image matting."
- **Ranked cross-domain gaps:**
  - foundation model × Smart & sustainable transportation: score 5.349 (2 arch papers, 8 domain papers, 0 at the intersection)
  - multimodal transformer × Smart & sustainable transportation: score 5.349 (4 arch papers, 8 domain papers, 0 at the intersection)
  - foundation model × EV charging-load forecasting & grid resilience: score 5.1 (2 arch papers, 4 domain papers, 0 at the intersection)
  - multimodal transformer × EV charging-load forecasting & grid resilience: score 5.1 (4 arch papers, 4 domain papers, 0 at the intersection)
  - foundation model × V2X / cyber-physical security: score 5.02 (2 arch papers, 3 domain papers, 0 at the intersection)

## 9. Copy-Paste LaTeX Publication Outline

```latex
\documentclass[journal]{IEEEtran}
\usepackage{amsmath,amssymb,booktabs,graphicx,algorithm,algpseudocode,hyperref}
\title{AEGIS-ST: Attack-Aware Foundation-Model Forecasting with Agentic Triage for Network Traffic under Privacy Inference Attacks}
\author{Author Names\thanks{Affiliations.}}
\begin{document}
\maketitle
\begin{abstract}
Road-network forecasting models are evaluated on a handful of small benchmarks and break when sensors churn, the graph changes, or the model must transfer to a new city. Recent foundation model work is aimed at language and generic benchmarks, not at the sensor-level traffic state under attack. Today's crawl surfaced "SEEK: Self-Evolution through Execution Knowledge for Agentic Robot Manipulation" (Microsoft Research), which shows the foundation model family moving fast. Of the 41 new papers we screened, none pairs foundation models with network traffic. We propose AEGIS-ST. It couples a pretrained time-series foundation model with lightweight adapters, which reuses a model pretrained on billions of time points and adapts it with a few thousand parameters, with a tool-using LLM agent for operator triage that calls forecasting and detection tools, then explains its decision trace to an operator. A residual-consistency head flags nodes whose readings stop agreeing with their graph neighbours, so the forecaster can down-weight them online. Training mixes clean data with privacy inference and privacy inference perturbations drawn from an explicit threat model. The protocol uses METR-LA / PEMS-BAY and LargeST, compares against Chronos, TimesFM and Moirai (uni2ts), and reports MAE / RMSE / MAPE at 15/30/60 min together with detection latency (ms). If the hypothesis holds, operators get one model that forecasts and screens its own inputs. Short version: fewer silent failures. Code, attack scripts and splits will be public.
\end{abstract}
\begin{IEEEkeywords}
foundation model, llm agent, network traffic, privacy inference, robust forecasting, anomaly detection
\end{IEEEkeywords}

\section{Introduction}
% Motivation: Smart \& sustainable transportation; gap: foundation model x Smart \& sustainable transportation under attack.
% Contributions (3 bullets): model, trust head + threat model, open benchmark protocol.
Recent work \cite{liu2026investigating,thoker2026severe,hu2026meta,man2026fork,zhang2026failure} ...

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
  \State Spatial mixer: tool-using LLM agent for operator triage (calls forecasting and detection tools, then explains its decision trace to an operator).
  \State Trust head: residual-consistency scorer s\_\omega comparing each node with its graph neighbours and its own forecast residual.
  \State Gated forecast: down-weight low-trust inputs; output multi-horizon quantiles.
  \State Adversarial curriculum: inner maximisation over privacy inference with budget \epsilon ramp.
  \State Operator report: forecast, flagged nodes, and an attribution trace per alert.
\end{algorithmic}
\end{algorithm}

\section{Experimental Setup}
% Datasets: METR-LA / PEMS-BAY; LargeST; Eclipse SUMO; VeReMi / VeReMi Extension
% Baselines: Chronos; TimesFM; Moirai (uni2ts); Time-Series-Library; ART
% Metrics: MAE / RMSE / MAPE at 15/30/60 min; transfer error to unseen city; inference latency per graph; detection latency (ms)

\begin{table}[t]
\centering
\caption{Closest prior work vs.\ AEGIS-ST}
\begin{tabular}{p{2.6cm}p{2.6cm}p{2.6cm}}
\toprule
Prior work & What it does & Our difference \\
\midrule
    SEEK: Self-Evolution through Execution Knowledge for Agentic (2026) & General-purpose multimodal foundation models enable robots to adapt during deployment from & adds privacy inference; targets Smart \& sustainable transportation; joint TSFM+Agent forec \\
    FORK: Co-Evolving Safe Disclosure and Decision Skills Agains (2026) & When a guardrail rejects an LLM agent's action, its message reaches any attacker observing & adds foundation model, privacy inference; targets Smart \& sustainable transportation; join \\
    Few-Shot Adaptation of Vision-Language Models via Agentic Mo (2026) & Few-shot adaptation transfers pretrained Vision-Language Models (VLMs) to new domains usin & adds foundation model, privacy inference; targets Smart \& sustainable transportation; join \\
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
@article{liu2026investigating,
  title = {{Investigating traffic impacts of arterial cooperative driving automation on traffic flow via X-in-the-loop experiments}},
  author = {Hao Liu and Alex A. Kurzhanskiy and Wanshi Hong and Xiao-Yun Lu},
  year = {2026},
  journal = {Journal of Intelligent Transportation Systems},
  doi = {10.1080/15472450.2026.2769177},
  url = {https://doi.org/10.1080/15472450.2026.2769177}
}

@article{thoker2026severe,
  title = {{SEVERE++: Evaluating Benchmark Sensitivity in Generalization of Video Representation Learning}},
  author = {Fida Mohammad Thoker and Letian Jiang and Chen Zhao and Piyush Bagad and Hazel Doughty and Bernard Ghanem and Cees G. M. Snoek},
  year = {2026},
  journal = {International Journal of Computer Vision},
  doi = {10.1007/s11263-026-03073-x},
  url = {https://doi.org/10.1007/s11263-026-03073-x}
}

@article{hu2026meta,
  title = {{Meta-Learned Modality-Weighted Knowledge Distillation for Robust Multi-Modal Learning with Missing Data}},
  author = {Wang Hu and Salma Hassan and Yuyuan Liu and Congbo Ma and Yuanhong Chen and Qing Li and Jiahui Geng and Bingjie Wang and Yu‐Shi Tian and Yutong Xie and Jodie Avery and Mary Louise Hull and others},
  year = {2026},
  journal = {Transactions on Graph Intelligence and Network Applications},
  doi = {10.53941/tgina.2026.100010},
  url = {https://doi.org/10.53941/tgina.2026.100010}
}

@misc{man2026fork,
  title = {{FORK: Co-Evolving Safe Disclosure and Decision Skills Against Attackers Who Read Every Refusal}},
  author = {Hieu Man and Chao Shang and Rui Dong and Devang Kulshreshtha and Yanjun Qi and Sandesh Swamy},
  year = {2026},
  eprint = {2611.33879},
  archivePrefix = {arXiv},
  howpublished = {arXiv},
  doi = {10.48550/arxiv.2611.33879},
  url = {https://arxiv.org/abs/2611.33879}
}

@misc{zhang2026failure,
  title = {{Failure Broadens, Success Sharpens: Continual Adaptation of Tool-Use Agents Across Diverse Tasks with Dual-Polarity Memory}},
  author = {Tianmai M. Zhang and Hoda Shajari and Amr Hendy and Xiaohu Liu and Piyush Behre and Omar Zia Khan and Ankur Gupta},
  year = {2026},
  eprint = {2611.33612},
  archivePrefix = {arXiv},
  howpublished = {arXiv},
  doi = {10.48550/arxiv.2611.33612},
  url = {https://arxiv.org/abs/2611.33612}
}

@misc{sakib2026long,
  title = {{Long-Horizon Planning with Latent World Models via Graph Anchors}},
  author = {Syed Nazmus Sakib and Abdul Monaf Chowdhury and Peizhen Li and Nafiul Haque and Chandak Chakma and Md Mehedi Hasan and Zehong Cao and Shifat E. Arman},
  year = {2026},
  eprint = {2611.34509},
  archivePrefix = {arXiv},
  howpublished = {arXiv},
  doi = {10.48550/arxiv.2611.34509},
  url = {https://arxiv.org/abs/2611.34509}
}

@misc{elomunait2026optimization,
  title = {{Optimization of a Hybrid Solar-Biogas-Battery Energy Storage Microgrid: A Case Study}},
  author = {John Elomunait and Jesse Thornburg},
  year = {2026},
  eprint = {2611.33593},
  archivePrefix = {arXiv},
  howpublished = {arXiv},
  doi = {10.48550/arxiv.2611.33593},
  url = {https://arxiv.org/abs/2611.33593}
}

@misc{wang2026matte,
  title = {{X-Matte: VAE-Free Pixel-Space Flow Matching for Single-Step Image Matting}},
  author = {Zanyi Wang and Jiaang Li and Dengyang Jiang and Ziru Wang and Chengzu Li and Davit Abrahamyan and Harry Yang and Serge Belongie and Mengmeng Wang},
  year = {2026},
  eprint = {2611.33874},
  archivePrefix = {arXiv},
  howpublished = {arXiv},
  doi = {10.48550/arxiv.2611.33874},
  url = {https://arxiv.org/abs/2611.33874}
}

@article{wang2027spatio,
  title = {{Spatio-temporal pricing optimization for ultra-large EV charging stations considering user behavior}},
  author = {Xiuxian Wang and Shirui Zeng and Honggang Wang and Na Geng},
  year = {2027},
  journal = {Computers \&amp; Operations Research},
  doi = {10.1016/j.cor.2026.107748},
  url = {https://doi.org/10.1016/j.cor.2026.107748}
}

@misc{li2026peerreveal,
  title = {{PeerReveal: Learning to Generalize in AI Peer Review Detection}},
  author = {Zi Li and André V. Duarte and Lei Li},
  year = {2026},
  eprint = {2611.33555},
  archivePrefix = {arXiv},
  howpublished = {arXiv},
  doi = {10.48550/arxiv.2611.33555},
  url = {https://arxiv.org/abs/2611.33555}
}

@misc{guan2026seek,
  title = {{SEEK: Self-Evolution through Execution Knowledge for Agentic Robot Manipulation}},
  author = {Zeyang Guan and Qihao Zhao and Rui Gong and Zhang Haitian and Yalun Dai and Yangyu Huang and Lingao Xiao and Haozhe Du and Xuehui Yu and Ye Lu and Jianjun Gao and Ruoyu Wang and others},
  year = {2026},
  eprint = {2611.33915},
  archivePrefix = {arXiv},
  howpublished = {arXiv},
  doi = {10.48550/arxiv.2611.33915},
  url = {https://arxiv.org/abs/2611.33915}
}

@misc{wu2026sentryward,
  title = {{SentryWard: Formal Verification of Warp-Specialized GPU Kernels}},
  author = {Mengdi Wu and Sreeram Vennam and Stephen Mell and Ziwei Zhou and Advay Kadam and Xinhao Cheng and François Costa and Alex Aiken and Oded Padon and Zhihao Jia},
  year = {2026},
  eprint = {2611.33817},
  archivePrefix = {arXiv},
  howpublished = {arXiv},
  doi = {10.48550/arxiv.2611.33817},
  url = {https://arxiv.org/abs/2611.33817}
}

@misc{guan2026seeka,
  title = {{SEEK: Self-Evolution through Execution Knowledge for Agentic Robot Manipulation}},
  author = {Zeyang Guan and Qihao Zhao and Rui Gong and Zhang Haitian and Yalun Dai and Yangyu Huang},
  year = {2026},
  howpublished = {arXiv},
  doi = {10.48550/arxiv.2611.33915},
  url = {https://arxiv.org/abs/2611.33915}
}

@misc{man2026forka,
  title = {{FORK: Co-Evolving Safe Disclosure and Decision Skills Against Attackers Who Read Every Refusal}},
  author = {Hieu Man and Chao Shang and Rui Dong and Devang Kulshreshtha and Yanjun Qi and Sandesh Swamy},
  year = {2026},
  howpublished = {arXiv},
  doi = {10.48550/arxiv.2611.33879},
  url = {https://arxiv.org/abs/2611.33879}
}

@misc{zhao2026shot,
  title = {{Few-Shot Adaptation of Vision-Language Models via Agentic Model Editing}},
  author = {Yusheng Zhao and Xiao Luo and Zhiping Xiao and Ming Zhang},
  year = {2026},
  howpublished = {arXiv},
  doi = {10.48550/arxiv.2611.34036},
  url = {https://arxiv.org/abs/2611.34036}
}
```

---
Machine-readable handoff: [`state/latest_plan.json`](https://raw.githubusercontent.com/faysalchowdhoury/scholar-radar/main/state/latest_plan.json). Figures/tables → `scholar-viz`; prose refinement → `scholar-humanize`.
