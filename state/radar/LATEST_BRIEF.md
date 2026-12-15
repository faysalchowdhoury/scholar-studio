# Scholar Radar Daily Brief: 2026-12-15

> 259 new works screened (openalex: 93, arxiv: 200, semantic_scholar: 100, crossref: 50, rss: 12). Profile: *ML for Smart & Sustainable Transportation and Grid-Interactive Cyber-Physical Systems*. Gap selected: **foundation model × V2X / cyber-physical security** (gap score 5.7).

## 1. Working Title & Target Venues

**V2X-SCOPE: Attack-Aware Foundation-Model Forecasting with Language-Model Context for V2X Safety Messages under Network Intrusions**

Target venues: IEEE S&P, ACM CCS, NDSS, IEEE T-ITS, IEEE Transactions on Smart Grid

## 2. Structured Abstract Draft

- **Background.** Cooperative driving depends on beacons that any compromised on-board unit can falsify. Detectors trained on fixed attack catalogues miss coordinated or slowly drifting attacks, and they rarely run within the latency budget of a safety application.
- **Gap.** Recent foundation model work is aimed at language and generic benchmarks, not at the basic safety message stream under attack. Today's crawl surfaced "Self-Shot In-Context Learning for Robot-Use Agents" (Microsoft Research), which shows the foundation model family moving fast. Of the 259 new papers we screened, none pairs foundation models with V2X security.
- **Method.** We propose V2X-SCOPE. It couples a pretrained time-series foundation model with lightweight adapters, which reuses a model pretrained on billions of time points and adapts it with a few thousand parameters, with an LLM-conditioned forecaster that conditions numeric forecasts on retrieved event descriptions. A residual-consistency head flags nodes whose readings stop agreeing with their graph neighbours, so the forecaster can down-weight them online. Training mixes clean data with intrusion and prompt injection / jailbreak perturbations drawn from an explicit threat model.
- **Evaluation.** The protocol uses VeReMi / VeReMi Extension and Car-Hacking Dataset (HCRL), compares against Chronos, TimesFM and Moirai (uni2ts), and reports F1 / AUROC per attack class together with CRPS for probabilistic forecasts.
- **Contribution.** If the hypothesis holds, operators get one model that forecasts and screens its own inputs. Short version: fewer silent failures. Code, attack scripts and splits will be public.

**Full paragraph:**

Cooperative driving depends on beacons that any compromised on-board unit can falsify. Detectors trained on fixed attack catalogues miss coordinated or slowly drifting attacks, and they rarely run within the latency budget of a safety application. Recent foundation model work is aimed at language and generic benchmarks, not at the basic safety message stream under attack. Today's crawl surfaced "Self-Shot In-Context Learning for Robot-Use Agents" (Microsoft Research), which shows the foundation model family moving fast. Of the 259 new papers we screened, none pairs foundation models with V2X security. We propose V2X-SCOPE. It couples a pretrained time-series foundation model with lightweight adapters, which reuses a model pretrained on billions of time points and adapts it with a few thousand parameters, with an LLM-conditioned forecaster that conditions numeric forecasts on retrieved event descriptions. A residual-consistency head flags nodes whose readings stop agreeing with their graph neighbours, so the forecaster can down-weight them online. Training mixes clean data with intrusion and prompt injection / jailbreak perturbations drawn from an explicit threat model. The protocol uses VeReMi / VeReMi Extension and Car-Hacking Dataset (HCRL), compares against Chronos, TimesFM and Moirai (uni2ts), and reports F1 / AUROC per attack class together with CRPS for probabilistic forecasts. If the hypothesis holds, operators get one model that forecasts and screens its own inputs. Short version: fewer silent failures. Code, attack scripts and splits will be public.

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
6. Adversarial curriculum: inner maximisation over intrusion, prompt injection / jailbreak with budget $\epsilon$ ramp.
7. Operator report: forecast, flagged nodes, and an attribution trace per alert.

```text
telemetry + G_t ──► temporal encoder ──► spatial mixer ──► trust head ──► gated quantile forecast
                          ▲                                   │
                          └──── adversarial curriculum ◄──────┘ (inner max over threat set Δ)
```

## 5. Novelty Differentiation Table

Reverse-literature check (live, query: `foundation model large language model V2X security intrusion robust forecasting anomaly detection`, 15 candidates). Minimum novelty distance: **0.966** → clear.

| # | Closest Prior Work | What It Does | Stated Gap | Our Proposed Method | Novelty Distance |
|---|---|---|---|---|---|
| 1 | [An Inline Control Architecture for Language Models in Intelligent Transportation Systems](https://arxiv.org/abs/2608.04065) (2026) | Vehicle-to-everything (V2X) systems increasingly incorporate large language models (LLMs) for semantic tasks such as message summarization, operator assistance, and decision support at roadside units and edge nodes | No stated limitation; method uses large language model | adds foundation model, prompt injection / jailbreak; joint TSFM+LLM forecasting with an online trust head trained against an explicit threat model | 0.966 |
| 2 | [Mastering Intrusion Detection for Cybersecurity](https://doi.org/10.5772/intechopen.1005986) (2025) | In a digital age marked by increasingly sophisticated cyber threats, Mastering Intrusion Detection for Cybersecurity offers a vital, up-to-date guide for researchers, cybersecurity professionals, and advanced learners s… | No stated limitation; method uses a conventional pipeline | adds foundation model, large language model, prompt injection / jailbreak; targets V2X / cyber-physical security; joint TSFM+LLM forecasting with an online trust head trained against an explicit threat model | 0.976 |
| 3 | [Securing the Electrified Future: A Systematic Review of Cyber Attacks, Intrusion and Anoma](https://doi.org/10.3390/en18184847) (2025) | The growing popularity of electric vehicles (EVs) necessitates a robust and secure charging infrastructure | No stated limitation; method uses a conventional pipeline | adds foundation model, large language model, prompt injection / jailbreak; targets V2X / cyber-physical security; joint TSFM+LLM forecasting with an online trust head trained against an explicit threat model | 0.978 |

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
| 1 | Nationwide insights into electric vehicle charging experiences: LLM-based analysis of public reviews | Yuan Jiang, Songhua Hu, Jiawei Feng et al. (MIT) | [doi:10.1016/j.jtrangeo.2026.104924](https://doi.org/10.1016/j.jtrangeo.2026.104924) | – | From mit; uses large language model; touches ev charging-load forecasting & grid resilience (score 0.55). |
| 2 | Enhancing FeS₂ performance for all solid-state batteries through interface engineering, material design, and artificial  | Otaigbe C. Anetor, Ravita Lamba, Peter P. Ikubanni et al. (University of Cambridge) | [doi:10.1007/s44373-026-00193-4](https://doi.org/10.1007/s44373-026-00193-4) | – | From university of cambridge; uses graph neural network; touches predictive energy & emissions modeling (score 0.53). |
| 3 | Genetic Algorithm Search for Compact Deep Intrusion Detectors: A Multi-Dataset Evaluation Against Random Search and Tree | Olatunde Yusuf Owolabi, Kolawole Yusuf Obiwusi, Ibukunoluwa Emmanuel Onifade et al. (Amazon Science) | [doi:10.35377/saucis...1962554](https://doi.org/10.35377/saucis...1962554) | – | From amazon science; touches v2x / cyber-physical security; threat model: intrusion (score 0.52). |
| 4 | Accommodating User-Centric Lighting Within the Context of Transformative Energy Systems | Eleanor S. Lee, David Geisler‐Moroder, Christoph Gehbauer et al. (UC Berkeley) | [doi:10.3390/su182412778](https://doi.org/10.3390/su182412778) | – | From uc berkeley; touches ev charging-load forecasting & grid resilience (score 0.50). |
| 5 | Self-Shot In-Context Learning for Robot-Use Agents | Qihao Zhao, Zeyang Guan, Yangyu Huang et al. (Microsoft Research) | [arXiv:2612.20074](https://arxiv.org/abs/2612.20074) | – | From microsoft research; uses foundation model; touches smart & sustainable transportation (score 0.49). |
| 6 | Reshaping Action Flow: Behavior Correction for Flow-Matching Vision-Language-Action Policies | Yu‐Jung Lin, Yi-Lun Lin, Chi-Pin Huang et al. (NVIDIA) | [arXiv:2612.19798](https://arxiv.org/abs/2612.19798) | – | From nvidia; uses multimodal transformer; touches smart & sustainable transportation (score 0.48). |
| 7 | Temperature prediction for an ethylene oxychlorination reactor using a spatio-temporal transformer-based graph neural ne | Jingxiang Liu, Boran Ning, Junghui Chen | [doi:10.1016/j.ces.2026.125867](https://doi.org/10.1016/j.ces.2026.125867) | – | Uses graph neural network, transformer; touches smart & sustainable transportation (score 0.46). |
| 8 | Demo 111 adversarial GNN cascade protocolsafeguard removal, competitive pressure and the attribution of AI harm | Petar Radanliev (University of Oxford) | [doi:10.5281/zenodo.25206096](https://doi.org/10.5281/zenodo.25206096) | – | From university of oxford; uses graph neural network; touches v2x / cyber-physical security (score 0.45). |
| 9 | Beyond Loop Escape: Recurrent Horizon Truncation and the Limits of Feature Hijacking in LLM Weight-Space Editing | Seungki Hong, Taekwang Jang (ETH Zurich) | [arXiv:2612.19633](https://arxiv.org/abs/2612.19633) | [GitHub](https://github.com/skethz/beyond-loop-escape) | From eth zurich; uses large language model; code released (score 0.45). |
| 10 | FlowPPO: Proximal Policy Optimization for Deterministic Flow Models | Wei Chow, Xiongwei Zhu, Lingdong Kong et al. (UC Berkeley, University of Oxford) | [arXiv:2612.19828](https://arxiv.org/abs/2612.19828) | – | From uc berkeley, university of oxford; uses reinforcement learning; touches smart & sustainable transportation (score 0.44). |
| 11 | Texture-enhanced gross tumor volume segmentation of non-small cell lung cancer on CT: a retrospective multi-cohort study | Meng Zhou, Xin Du, Ziyin Ren et al. (University of Cambridge) | [doi:10.21203/rs.3.rs-11931511/v1](https://doi.org/10.21203/rs.3.rs-11931511/v1) | – | From university of cambridge; uses multimodal transformer; touches predictive energy & emissions modeling (score 0.44). |
| 12 | Puget: A Spatiotemporal-Relevance Patch Pruner for High-Throughput Video LLMs | Chanwut Kittivorawong, Litao Hu, Zhaoning Yu et al. (UC Berkeley) | [arXiv:2612.19674](https://arxiv.org/abs/2612.19674) | – | From uc berkeley; uses large language model; touches smart & sustainable transportation (score 0.44). |

## 8. Trend Radar

- **Emerging keyphrases:** agents, control, training, learning, language, systems, data, removal competitive pressure, analysis, ai harm, protocolsafeguard removal competitive, accuracy
- **Architectures today:** large language model (67), llm agent (33), multimodal transformer (17), transformer (15), reinforcement learning (15), graph neural network (7), foundation model (5), mixture of experts (3)
- **Threat models today:** intrusion (5), prompt injection / jailbreak (2), privacy inference (2), V2X misbehavior (1), data poisoning / backdoor (1), spoofing / sybil (1)
- **Datasets mentioned:** NSCLC-Radiomics (1), CAM-LDS (1), PTProsumer (1), PanoEnhance-10K (1), PR-grounded (1)
- **Cluster** (248 papers): agents, control, training, learning, language, systems
- **Stated limitations / future-work hooks:**
  - *Enhancing FeS₂ performance for all solid-state batteries through interface engin*: "However, its practical application is limited by sluggish conversion kinetics, poor electronic conductivity, substantial volume changes, incomplete electrochemical reversibility, and interfacial degradation."
  - *LesionParse: Learning 3D Lesion Segmentation from Masks and Routine Radiology Re*: "Delineating lesions in 3D CT underpins cancer staging and treatment monitoring, but models generally learn this task from annotated voxel masks, which are costly and teach models where lesions are without necessarily tea"
  - *NeuroCloud: Vision transformer (Vit) powered cloud framework for early detection*: "Yet, conventional diagnostic techniques based on radiological interpretation of MRI scans are usually plagued by accuracy, scalability, and real-time limitations."
  - *NeuroCloud: Vision transformer (Vit) powered cloud framework for early detection*: "The process begins with data ingestion, where MRI images are uploaded to the cloud platform, ensuring scalability and ease of access."
- **Ranked cross-domain gaps:**
  - foundation model × V2X / cyber-physical security: score 5.7 (5 arch papers, 16 domain papers, 0 at the intersection)
  - foundation model × EV charging-load forecasting & grid resilience: score 5.582 (5 arch papers, 13 domain papers, 0 at the intersection)
  - multimodal transformer × EV charging-load forecasting & grid resilience: score 5.582 (17 arch papers, 13 domain papers, 0 at the intersection)
  - state space model × Smart & sustainable transportation: score 5.522 (2 arch papers, 24 domain papers, 0 at the intersection)
  - foundation model × Predictive energy & emissions modeling: score 5.495 (5 arch papers, 11 domain papers, 0 at the intersection)

## 9. Copy-Paste LaTeX Publication Outline

```latex
\documentclass[journal]{IEEEtran}
\usepackage{amsmath,amssymb,booktabs,graphicx,algorithm,algpseudocode,hyperref}
\title{V2X-SCOPE: Attack-Aware Foundation-Model Forecasting with Language-Model Context for V2X Safety Messages under Network Intrusions}
\author{Author Names\thanks{Affiliations.}}
\begin{document}
\maketitle
\begin{abstract}
Cooperative driving depends on beacons that any compromised on-board unit can falsify. Detectors trained on fixed attack catalogues miss coordinated or slowly drifting attacks, and they rarely run within the latency budget of a safety application. Recent foundation model work is aimed at language and generic benchmarks, not at the basic safety message stream under attack. Today's crawl surfaced "Self-Shot In-Context Learning for Robot-Use Agents" (Microsoft Research), which shows the foundation model family moving fast. Of the 259 new papers we screened, none pairs foundation models with V2X security. We propose V2X-SCOPE. It couples a pretrained time-series foundation model with lightweight adapters, which reuses a model pretrained on billions of time points and adapts it with a few thousand parameters, with an LLM-conditioned forecaster that conditions numeric forecasts on retrieved event descriptions. A residual-consistency head flags nodes whose readings stop agreeing with their graph neighbours, so the forecaster can down-weight them online. Training mixes clean data with intrusion and prompt injection / jailbreak perturbations drawn from an explicit threat model. The protocol uses VeReMi / VeReMi Extension and Car-Hacking Dataset (HCRL), compares against Chronos, TimesFM and Moirai (uni2ts), and reports F1 / AUROC per attack class together with CRPS for probabilistic forecasts. If the hypothesis holds, operators get one model that forecasts and screens its own inputs. Short version: fewer silent failures. Code, attack scripts and splits will be public.
\end{abstract}
\begin{IEEEkeywords}
foundation model, large language model, V2X security, intrusion, robust forecasting, anomaly detection
\end{IEEEkeywords}

\section{Introduction}
% Motivation: V2X / cyber-physical security; gap: foundation model x V2X / cyber-physical security under attack.
% Contributions (3 bullets): model, trust head + threat model, open benchmark protocol.
Recent work \cite{jiang2026nationwide,anetor2026enhancing,owolabi2026genetic,lee2026accommodating,zhao2026self} ...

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

\section{Method: V2X-SCOPE}
\begin{algorithm}[t]
\caption{V2X-SCOPE training loop}
\begin{algorithmic}[1]
  \State Ingest: windowed telemetry (basic safety message stream) + road/feeder graph snapshot G\_t.
  \State Temporal encoder: pretrained time-series foundation model with lightweight adapters per node (reuses a model pretrained on billions of time points and adapts it with a few thousand parameters).
  \State Spatial mixer: LLM-conditioned forecaster (conditions numeric forecasts on retrieved event descriptions).
  \State Trust head: residual-consistency scorer s\_\omega comparing each node with its graph neighbours and its own forecast residual.
  \State Gated forecast: down-weight low-trust inputs; output multi-horizon quantiles.
  \State Adversarial curriculum: inner maximisation over intrusion, prompt injection / jailbreak with budget \epsilon ramp.
  \State Operator report: forecast, flagged nodes, and an attribution trace per alert.
\end{algorithmic}
\end{algorithm}

\section{Experimental Setup}
% Datasets: VeReMi / VeReMi Extension; Car-Hacking Dataset (HCRL); F2MD framework; Eclipse SUMO; ACN-Data (Caltech Adaptive Charging Network)
% Baselines: Chronos; TimesFM; Moirai (uni2ts); Time-Series-Library
% Metrics: F1 / AUROC per attack class; detection latency (ms); false-alarm rate per 1k messages; robust accuracy under adaptive attacker; CRPS for probabilistic forecasts

\begin{table}[t]
\centering
\caption{Closest prior work vs.\ V2X-SCOPE}
\begin{tabular}{p{2.6cm}p{2.6cm}p{2.6cm}}
\toprule
Prior work & What it does & Our difference \\
\midrule
    An Inline Control Architecture for Language Models in Intell (2026) & Vehicle-to-everything (V2X) systems increasingly incorporate large language models (LLMs)  & adds foundation model, prompt injection / jailbreak; joint TSFM+LLM forecasting with an on \\
    Mastering Intrusion Detection for Cybersecurity (2025) & In a digital age marked by increasingly sophisticated cyber threats, Mastering Intrusion D & adds foundation model, large language model, prompt injection / jailbreak; targets V2X / c \\
    Securing the Electrified Future: A Systematic Review of Cybe (2025) & The growing popularity of electric vehicles (EVs) necessitates a robust and secure chargin & adds foundation model, large language model, prompt injection / jailbreak; targets V2X / c \\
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
@article{jiang2026nationwide,
  title = {{Nationwide insights into electric vehicle charging experiences: LLM-based analysis of public reviews}},
  author = {Yuan Jiang and Songhua Hu and Jiawei Feng and Jack Tucker and Shijie Sun},
  year = {2026},
  journal = {Journal of Transport Geography},
  doi = {10.1016/j.jtrangeo.2026.104924},
  url = {https://doi.org/10.1016/j.jtrangeo.2026.104924}
}

@article{anetor2026enhancing,
  title = {{Enhancing FeS₂ performance for all solid-state batteries through interface engineering, material design, and artificial intelligence - a review}},
  author = {Otaigbe C. Anetor and Ravita Lamba and Peter P. Ikubanni and Adekunle Adekanni Adeleke and Miracle C. Jude and Adeolu Adeyinka and Umeh C. Felix and Favour C. Ani and Maria D. Pius and Victor R. Akinmuyisitan and Michael A. Odunosho and Mendos Fidelis and others},
  year = {2026},
  journal = {Discover Electrochemistry},
  doi = {10.1007/s44373-026-00193-4},
  url = {https://doi.org/10.1007/s44373-026-00193-4}
}

@article{owolabi2026genetic,
  title = {{Genetic Algorithm Search for Compact Deep Intrusion Detectors: A Multi-Dataset Evaluation Against Random Search and Tree Ensembles}},
  author = {Olatunde Yusuf Owolabi and Kolawole Yusuf Obiwusi and Ibukunoluwa Emmanuel Onifade and Ifetayo Remilekun Agboola and Ayobami A. Tewogbade and Akeem Adisa Alabi and Tosin Tunde Oyetayo and Abimbola Ganiyat Akintola and Ismail Kolawole Ajiboye and Abdulrasheed Abdulsalam and Abdul Quadri A. Busari},
  year = {2026},
  journal = {Sakarya University Journal of Computer and Information Sciences},
  doi = {10.35377/saucis...1962554},
  url = {https://doi.org/10.35377/saucis...1962554}
}

@article{lee2026accommodating,
  title = {{Accommodating User-Centric Lighting Within the Context of Transformative Energy Systems}},
  author = {Eleanor S. Lee and David Geisler‐Moroder and Christoph Gehbauer and Sascha Hammes and Laura Bellia and Gregory J. Ward and Rainer Pfluger},
  year = {2026},
  journal = {Sustainability},
  doi = {10.3390/su182412778},
  url = {https://doi.org/10.3390/su182412778}
}

@misc{zhao2026self,
  title = {{Self-Shot In-Context Learning for Robot-Use Agents}},
  author = {Qihao Zhao and Zeyang Guan and Yangyu Huang and Yalun Dai and Lingao Xiao and Rui Gong and Haozhe Du and Xuehui Yu and Hao Li and Yunqi Cao and Luming Zhan and Ye Lu and others},
  year = {2026},
  eprint = {2612.20074},
  archivePrefix = {arXiv},
  howpublished = {arXiv},
  url = {https://arxiv.org/abs/2612.20074}
}

@misc{lin2026reshaping,
  title = {{Reshaping Action Flow: Behavior Correction for Flow-Matching Vision-Language-Action Policies}},
  author = {Yu‐Jung Lin and Yi-Lun Lin and Chi-Pin Huang and Yu-Chiang Frank Wang},
  year = {2026},
  eprint = {2612.19798},
  archivePrefix = {arXiv},
  howpublished = {arXiv},
  url = {https://arxiv.org/abs/2612.19798}
}

@article{liu2027temperature,
  title = {{Temperature prediction for an ethylene oxychlorination reactor using a spatio-temporal transformer-based graph neural network}},
  author = {Jingxiang Liu and Boran Ning and Junghui Chen},
  year = {2027},
  journal = {Chemical Engineering Science},
  doi = {10.1016/j.ces.2026.125867},
  url = {https://doi.org/10.1016/j.ces.2026.125867}
}

@article{radanliev2026demo,
  title = {{Demo 111 adversarial GNN cascade protocolsafeguard removal, competitive pressure and the attribution of AI harm}},
  author = {Petar Radanliev},
  year = {2026},
  journal = {Zenodo (CERN European Organization for Nuclear Research)},
  doi = {10.5281/zenodo.25206096},
  url = {https://doi.org/10.5281/zenodo.25206096}
}

@misc{hong2026beyond,
  title = {{Beyond Loop Escape: Recurrent Horizon Truncation and the Limits of Feature Hijacking in LLM Weight-Space Editing}},
  author = {Seungki Hong and Taekwang Jang},
  year = {2026},
  eprint = {2612.19633},
  archivePrefix = {arXiv},
  howpublished = {arXiv},
  url = {https://arxiv.org/abs/2612.19633}
}

@misc{chow2026flowppo,
  title = {{FlowPPO: Proximal Policy Optimization for Deterministic Flow Models}},
  author = {Wei Chow and Xiongwei Zhu and Lingdong Kong and XiuYu Zhang and Jingxi Duan and Xian Sun and Yingshuo Wang and Qinyi Shen and Alan Liang and Dongyue Lu and Yifei Dong and Guian Fang and others},
  year = {2026},
  eprint = {2612.19828},
  archivePrefix = {arXiv},
  howpublished = {arXiv},
  url = {https://arxiv.org/abs/2612.19828}
}

@article{zhou2026texture,
  title = {{Texture-enhanced gross tumor volume segmentation of non-small cell lung cancer on CT: a retrospective multi-cohort study}},
  author = {Meng Zhou and Xin Du and Ziyin Ren and Jiayu Huo and Ping Lin Yeap and Yidong Han and Susan Jennifer Copley and R. Jena and Mitchell Chen},
  year = {2026},
  journal = {Research Square},
  doi = {10.21203/rs.3.rs-11931511/v1},
  url = {https://doi.org/10.21203/rs.3.rs-11931511/v1}
}

@misc{kittivorawong2026puget,
  title = {{Puget: A Spatiotemporal-Relevance Patch Pruner for High-Throughput Video LLMs}},
  author = {Chanwut Kittivorawong and Litao Hu and Zhaoning Yu and Ruixue Lian and Xuewen Zhang and Xiaohui Chen and Hao Wang and Zihao Wang and Aashu Singh and Fujun Liu and Alvin Cheung},
  year = {2026},
  eprint = {2612.19674},
  archivePrefix = {arXiv},
  howpublished = {arXiv},
  url = {https://arxiv.org/abs/2612.19674}
}

@misc{dewangan2026inline,
  title = {{An Inline Control Architecture for Language Models in Intelligent Transportation Systems}},
  author = {Narendra Kumar Dewangan and Mounira Msahli},
  year = {2026},
  howpublished = {arXiv},
  doi = {10.48550/arxiv.2608.04065},
  url = {https://arxiv.org/abs/2608.04065}
}

@article{bhardwaj2025mastering,
  title = {{Mastering Intrusion Detection for Cybersecurity}},
  author = {Akashdeep Bhardwaj},
  year = {2025},
  journal = {IntechOpen eBooks},
  doi = {10.5772/intechopen.1005986},
  url = {https://doi.org/10.5772/intechopen.1005986}
}

@article{pawlik2025securing,
  title = {{Securing the Electrified Future: A Systematic Review of Cyber Attacks, Intrusion and Anomaly Detection, and Authentication in Electric Vehicle Charging Infrastructure}},
  author = {Łukasz Pawlik and Jacek Łukasz Wilk-Jakubowski and Pawel Tomasz Grabski and Grzegorz Wilk-Jakubowski},
  year = {2025},
  journal = {Energies},
  doi = {10.3390/en18184847},
  url = {https://doi.org/10.3390/en18184847}
}
```

---
Machine-readable handoff: [`state/latest_plan.json`](https://raw.githubusercontent.com/faysalchowdhoury/scholar-radar/main/state/latest_plan.json). Figures/tables → `scholar-viz`; prose refinement → `scholar-humanize`.
