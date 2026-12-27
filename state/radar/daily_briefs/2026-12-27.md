# Scholar Radar Daily Brief: 2026-12-27

> 9 new works screened (openalex: 69, arxiv: 200, semantic_scholar: 100, crossref: 50, rss: 1). Profile: *ML for Smart & Sustainable Transportation and Grid-Interactive Cyber-Physical Systems*. Gap selected: **foundation model × V2X / cyber-physical security** (gap score 3.895).

## 1. Working Title & Target Venues

**SENTRY-ST: Attack-Aware Foundation-Model Forecasting with Multimodal Fusion for V2X Safety Messages under Network Intrusions**

Target venues: IEEE S&P, ACM CCS, NDSS, IEEE T-ITS, IEEE Transactions on Smart Grid

## 2. Structured Abstract Draft

- **Background.** Cooperative driving depends on beacons that any compromised on-board unit can falsify. Detectors trained on fixed attack catalogues miss coordinated or slowly drifting attacks, and they rarely run within the latency budget of a safety application.
- **Gap.** Recent foundation model work is aimed at language and generic benchmarks, not at the basic safety message stream under attack. Today's crawl surfaced "MoTIF+: A prompt-enhanced multimodal pre-trained foundation model for traffic event detection and understandin", which shows the foundation model family moving fast. Of the nine new papers we screened, none pairs foundation models with V2X security.
- **Method.** We propose SENTRY-ST. It couples a pretrained time-series foundation model with lightweight adapters, which reuses a model pretrained on billions of time points and adapts it with a few thousand parameters, with a multimodal transformer fusing telemetry, maps and text that aligns time series, road-graph tokens and operator notes in one attention space. A residual-consistency head flags nodes whose readings stop agreeing with their graph neighbours, so the forecaster can down-weight them online. Training mixes clean data with intrusion and intrusion perturbations drawn from an explicit threat model.
- **Evaluation.** The protocol uses VeReMi / VeReMi Extension and Car-Hacking Dataset (HCRL), compares against Chronos, TimesFM and Moirai (uni2ts), and reports F1 / AUROC per attack class together with CRPS for probabilistic forecasts.
- **Contribution.** If the hypothesis holds, operators get one model that forecasts and screens its own inputs. Short version: fewer silent failures. Code, attack scripts and splits will be public.

**Full paragraph:**

Cooperative driving depends on beacons that any compromised on-board unit can falsify. Detectors trained on fixed attack catalogues miss coordinated or slowly drifting attacks, and they rarely run within the latency budget of a safety application. Recent foundation model work is aimed at language and generic benchmarks, not at the basic safety message stream under attack. Today's crawl surfaced "MoTIF+: A prompt-enhanced multimodal pre-trained foundation model for traffic event detection and understandin", which shows the foundation model family moving fast. Of the nine new papers we screened, none pairs foundation models with V2X security. We propose SENTRY-ST. It couples a pretrained time-series foundation model with lightweight adapters, which reuses a model pretrained on billions of time points and adapts it with a few thousand parameters, with a multimodal transformer fusing telemetry, maps and text that aligns time series, road-graph tokens and operator notes in one attention space. A residual-consistency head flags nodes whose readings stop agreeing with their graph neighbours, so the forecaster can down-weight them online. Training mixes clean data with intrusion and intrusion perturbations drawn from an explicit threat model. The protocol uses VeReMi / VeReMi Extension and Car-Hacking Dataset (HCRL), compares against Chronos, TimesFM and Moirai (uni2ts), and reports F1 / AUROC per attack class together with CRPS for probabilistic forecasts. If the hypothesis holds, operators get one model that forecasts and screens its own inputs. Short version: fewer silent failures. Code, attack scripts and splits will be public.

*Keywords:* foundation model, multimodal transformer, V2X security, intrusion, robust forecasting, anomaly detection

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
3. Spatial mixer: multimodal transformer fusing telemetry, maps and text (aligns time series, road-graph tokens and operator notes in one attention space).
4. Trust head: residual-consistency scorer $s_\omega$ comparing each node with its graph neighbours and its own forecast residual.
5. Gated forecast: down-weight low-trust inputs; output multi-horizon quantiles.
6. Adversarial curriculum: inner maximisation over intrusion with budget $\epsilon$ ramp.
7. Operator report: forecast, flagged nodes, and an attribution trace per alert.

```text
telemetry + G_t ──► temporal encoder ──► spatial mixer ──► trust head ──► gated quantile forecast
                          ▲                                   │
                          └──── adversarial curriculum ◄──────┘ (inner max over threat set Δ)
```

## 5. Novelty Differentiation Table

Reverse-literature check (live, query: `foundation model multimodal transformer V2X security intrusion robust forecasting anomaly detection`, 15 candidates). Minimum novelty distance: **0.952** → clear.

| # | Closest Prior Work | What It Does | Stated Gap | Our Proposed Method | Novelty Distance |
|---|---|---|---|---|---|
| 1 | [Data collection and anomaly detection for internet of vehicles in intelligent transportati](https://doi.org/10.7717/peerj-cs.4172) (2026) | In intelligent transportation systems for the Internet of Vehicles (IoV), anomaly detection on Controller Area Network with Flexible Data-Rate (CAN-FD) traffic is critical for safe control and trustworthy collaboration | No stated limitation; method uses transformer | adds foundation model, multimodal transformer; targets V2X / cyber-physical security; joint TSFM+MMT forecasting with an online trust head trained against an explicit threat model | 0.952 |
| 2 | [A Precursor-Aware Framework for Evaluating Corner Cases in Autonomous Driving with Multimo](https://doi.org/10.32604/cmc.2026.088176) (2027) | Corner cases pose a significant challenge to the safe deployment of autonomous vehicles, as hazards frequently develop under partial observability, perception degradation, and limited reaction time | To address these limitations, a precursor-aware layered framework is proposed in which each corner case is represented through five complementary components: the scene plate, hazard interaction, precursor evidence, perc… | adds foundation model, intrusion; joint TSFM+MMT forecasting with an online trust head trained against an explicit threat model | 0.968 |
| 3 | [DEEP LEARNING FOR CRITICAL INFRASTRUCTURE SECURITY IN ENERGY AND TRANSPORTATION](https://doi.org/10.36074/grail-of-science.19.09.2025.039) (2025) | This article explores the role of deep learning methodologies in strengthening the security of critical infrastructures in the energy and transportation sectors | No stated limitation; method uses federated learning, multimodal transformer, transformer | adds foundation model; targets V2X / cyber-physical security; joint TSFM+MMT forecasting with an online trust head trained against an explicit threat model | 0.971 |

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
- [iTransformer](https://github.com/thuml/iTransformer)
- [Time-Series-Library](https://github.com/thuml/Time-Series-Library)

**Metrics:** F1 / AUROC per attack class; detection latency (ms); false-alarm rate per 1k messages; robust accuracy under adaptive attacker; CRPS for probabilistic forecasts

| Variant | Temporal encoder | Spatial mixer | Trust head | Adversarial curriculum |
|---|---|---|---|---|
| Full model | ✓ | ✓ | ✓ | ✓ |
| - trust head | ✓ | ✓ | ✗ | ✓ |
| - adversarial curriculum | ✓ | ✓ | ✓ | ✗ |
| - MMT spatial mixer | ✓ | ✗ | ✓ | ✓ |
| TSFM → Transformer encoder | ✗ | ✓ | ✓ | ✓ |

## 7. Today's Top Crawled Papers & Lab Releases

| # | Title | Authors & Lab/University | DOI / arXiv / Blog URL | Code | Why It Matters |
|---|---|---|---|---|---|
| 1 | Battery storage management for a solar-powered residential community and an electric vehicle charging station under vari | Masoud Haddad, Somayeh Asadi, Xiao-Shu Lu | [doi:10.1016/j.est.2026.126534](https://www.semanticscholar.org/paper/83f781082d96ec499f0beeeb78a4ac343c3385a6) | – | Touches ev charging-load forecasting & grid resilience (score 0.59). |
| 2 | MoTIF+: A prompt-enhanced multimodal pre-trained foundation model for traffic event detection and understanding | Zi-He Wang, Zhi-Yong Cui, Zi-Kang Yang et al. | [doi:10.1016/j.knosys.2026.117556](https://www.semanticscholar.org/paper/fcc5e3c2925654fbd443194007da529d638ddb12) | – | Uses foundation model, multimodal transformer; touches smart & sustainable transportation (score 0.47). |
| 3 | BIM-Integrated Multimodal LLM Agents for Climate Resilience Management in Hydropower Engineering | Shi-Hang Zhang, She-Rong Zhang, Chen Zhu et al. | [doi:10.1061/jmenea.meeng-7838](https://www.semanticscholar.org/paper/ab8511d75c0ea30100b61f277553bf810517cdc8) | – | Uses foundation model, large language model; touches ev charging-load forecasting & grid resilience (score 0.43). |
| 4 | Proxy-utility dissociation in cross-domain intrusion detection | Si-Yuan Yu, O. Dib | [doi:10.1016/j.knosys.2026.117562](https://www.semanticscholar.org/paper/54907f5485897ef5860f975fb95b22b123952f72) | – | Touches v2x / cyber-physical security; threat model: intrusion (score 0.40). |
| 5 | Dedicated cryptanalysis safeguards for Gemini |  (Google DeepMind) | [blog](https://deepmind.google/blog/dedicated-cryptanalysis-safeguards-for-gemini/) | – | From google deepmind; same-day lab release (score 0.38). |
| 6 | Expression-Level Cardinality Estimation Feedback in Microsoft SQL Server | Jyoti Leeka (Microsoft Research) | [doi:10.5281/zenodo.25660015](https://doi.org/10.5281/zenodo.25660015) | – | From microsoft research (score 0.35). |
| 7 | PVStruct-mamba: A structure-aware mamba network for fine-grained rooftop photovoltaic panel segmentation from high-resol | Jia-Bin Liu, Xian-Kun Yang, Zhen Li et al. | [doi:10.1016/j.apenergy.2026.129641](https://www.semanticscholar.org/paper/d796a3951f3b66a7f60a5c51eac2d16e5a8dddd8) | – | Uses state space model, transformer (score 0.35). |
| 8 | Which AI Applications Are Perceived as Ethical and Unethical for Nonprofits to Use? | Aimee Eleanor Smith, Cassandra M. Chapman (University of Oxford) | [doi:10.1177/08997640261514020](https://doi.org/10.1177/08997640261514020) | – | From university of oxford (score 0.32). |
| 9 | Certified fairness-first UAV-assisted emergency restoration for NR-V2X networks with deadline-aware relaying | Hanadi Alkhudhayr, Amnah Alshahrani, Faten Derouez et al. | [doi:10.1016/j.comnet.2026.113039](https://www.semanticscholar.org/paper/2169e39e5fa558f2b19e214aedf5fbdc44101845) | – | Touches v2x / cyber-physical security (score 0.30). |

## 8. Trend Radar

- **Emerging keyphrases:** detection, multimodal, management, foundation, storage, information, applications, evidence, modeling, data, five, benchmark
- **Architectures today:** foundation model (2), multimodal transformer (2), large language model (1), llm agent (1), state space model (1), transformer (1)
- **Threat models today:** intrusion (1)
- **Datasets mentioned:** –
- **Cluster** (4 papers): information, applications, evidence, modeling, data, five
- **Cluster** (2 papers): multimodal, foundation
- **Cluster** (2 papers): management, storage
- **Stated limitations / future-work hooks:**
  - *Expression-Level Cardinality Estimation Feedback in Microsoft SQL Server*: "These mechanisms form a general framework that future work can extend to group-by, JSON, vector, and all other operators in SQL Server, and to other feedback, such as cardinality and cost corrections."
  - *PVStruct-mamba: A structure-aware mamba network for fine-grained rooftop photovo*: "However, accurate rooftop PV segmentation remains challenging because PV panels are often small, spatially scattered, densely arranged, and embedded in complex rooftop backgrounds."
  - *PVStruct-mamba: A structure-aware mamba network for fine-grained rooftop photovo*: "To address these limitations, this paper proposes PVStruct-Mamba, a fine-grained rooftop PV panel segmentation network with explicit spatial-structure modeling."
  - *Which AI Applications Are Perceived as Ethical and Unethical for Nonprofits to U*: "It is not yet understood which uses are perceived to be ethical or unethical."
- **Ranked cross-domain gaps:**
  - foundation model × V2X / cyber-physical security: score 3.895 (2 arch papers, 2 domain papers, 0 at the intersection)
  - multimodal transformer × V2X / cyber-physical security: score 3.895 (2 arch papers, 2 domain papers, 0 at the intersection)
  - foundation model × Predictive energy & emissions modeling: score 3.771 (2 arch papers, 1 domain papers, 0 at the intersection)
  - multimodal transformer × Predictive energy & emissions modeling: score 3.771 (2 arch papers, 1 domain papers, 0 at the intersection)
  - state space model × EV charging-load forecasting & grid resilience: score 2.924 (1 arch papers, 2 domain papers, 0 at the intersection)

## 9. Copy-Paste LaTeX Publication Outline

```latex
\documentclass[journal]{IEEEtran}
\usepackage{amsmath,amssymb,booktabs,graphicx,algorithm,algpseudocode,hyperref}
\title{SENTRY-ST: Attack-Aware Foundation-Model Forecasting with Multimodal Fusion for V2X Safety Messages under Network Intrusions}
\author{Author Names\thanks{Affiliations.}}
\begin{document}
\maketitle
\begin{abstract}
Cooperative driving depends on beacons that any compromised on-board unit can falsify. Detectors trained on fixed attack catalogues miss coordinated or slowly drifting attacks, and they rarely run within the latency budget of a safety application. Recent foundation model work is aimed at language and generic benchmarks, not at the basic safety message stream under attack. Today's crawl surfaced "MoTIF+: A prompt-enhanced multimodal pre-trained foundation model for traffic event detection and understandin", which shows the foundation model family moving fast. Of the nine new papers we screened, none pairs foundation models with V2X security. We propose SENTRY-ST. It couples a pretrained time-series foundation model with lightweight adapters, which reuses a model pretrained on billions of time points and adapts it with a few thousand parameters, with a multimodal transformer fusing telemetry, maps and text that aligns time series, road-graph tokens and operator notes in one attention space. A residual-consistency head flags nodes whose readings stop agreeing with their graph neighbours, so the forecaster can down-weight them online. Training mixes clean data with intrusion and intrusion perturbations drawn from an explicit threat model. The protocol uses VeReMi / VeReMi Extension and Car-Hacking Dataset (HCRL), compares against Chronos, TimesFM and Moirai (uni2ts), and reports F1 / AUROC per attack class together with CRPS for probabilistic forecasts. If the hypothesis holds, operators get one model that forecasts and screens its own inputs. Short version: fewer silent failures. Code, attack scripts and splits will be public.
\end{abstract}
\begin{IEEEkeywords}
foundation model, multimodal transformer, V2X security, intrusion, robust forecasting, anomaly detection
\end{IEEEkeywords}

\section{Introduction}
% Motivation: V2X / cyber-physical security; gap: foundation model x V2X / cyber-physical security under attack.
% Contributions (3 bullets): model, trust head + threat model, open benchmark protocol.
Recent work \cite{haddad2027battery,wang2027motif,zhang2027integrated,yu2027proxy,anon2026dedicated} ...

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
  \State Spatial mixer: multimodal transformer fusing telemetry, maps and text (aligns time series, road-graph tokens and operator notes in one attention space).
  \State Trust head: residual-consistency scorer s\_\omega comparing each node with its graph neighbours and its own forecast residual.
  \State Gated forecast: down-weight low-trust inputs; output multi-horizon quantiles.
  \State Adversarial curriculum: inner maximisation over intrusion with budget \epsilon ramp.
  \State Operator report: forecast, flagged nodes, and an attribution trace per alert.
\end{algorithmic}
\end{algorithm}

\section{Experimental Setup}
% Datasets: VeReMi / VeReMi Extension; Car-Hacking Dataset (HCRL); F2MD framework; Eclipse SUMO; ACN-Data (Caltech Adaptive Charging Network)
% Baselines: Chronos; TimesFM; Moirai (uni2ts); iTransformer; Time-Series-Library
% Metrics: F1 / AUROC per attack class; detection latency (ms); false-alarm rate per 1k messages; robust accuracy under adaptive attacker; CRPS for probabilistic forecasts

\begin{table}[t]
\centering
\caption{Closest prior work vs.\ SENTRY-ST}
\begin{tabular}{p{2.6cm}p{2.6cm}p{2.6cm}}
\toprule
Prior work & What it does & Our difference \\
\midrule
    Data collection and anomaly detection for internet of vehicl (2026) & In intelligent transportation systems for the Internet of Vehicles (IoV), anomaly detectio & adds foundation model, multimodal transformer; targets V2X / cyber-physical security; join \\
    A Precursor-Aware Framework for Evaluating Corner Cases in A (2027) & Corner cases pose a significant challenge to the safe deployment of autonomous vehicles, a & adds foundation model, intrusion; joint TSFM+MMT forecasting with an online trust head tra \\
    DEEP LEARNING FOR CRITICAL INFRASTRUCTURE SECURITY IN ENERGY (2025) & This article explores the role of deep learning methodologies in strengthening the securit & adds foundation model; targets V2X / cyber-physical security; joint TSFM+MMT forecasting w \\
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
@article{haddad2027battery,
  title = {{Battery storage management for a solar-powered residential community and an electric vehicle charging station under variable electricity demand}},
  author = {Masoud Haddad and Somayeh Asadi and Xiao-Shu Lu},
  year = {2027},
  journal = {Journal of Energy Storage},
  doi = {10.1016/j.est.2026.126534},
  url = {https://www.semanticscholar.org/paper/83f781082d96ec499f0beeeb78a4ac343c3385a6}
}

@article{wang2027motif,
  title = {{MoTIF+: A prompt-enhanced multimodal pre-trained foundation model for traffic event detection and understanding}},
  author = {Zi-He Wang and Zhi-Yong Cui and Zi-Kang Yang and Zi-Ru Li and Hai-Yang Yu and Yi-Long Ren},
  year = {2027},
  journal = {Knowledge-Based Systems},
  doi = {10.1016/j.knosys.2026.117556},
  url = {https://www.semanticscholar.org/paper/fcc5e3c2925654fbd443194007da529d638ddb12}
}

@article{zhang2027integrated,
  title = {{BIM-Integrated Multimodal LLM Agents for Climate Resilience Management in Hydropower Engineering}},
  author = {Shi-Hang Zhang and She-Rong Zhang and Chen Zhu and Chao Wang and Guo-Jin Zhu and Xiao-Hua Wang and Jin-Min Li},
  year = {2027},
  journal = {Journal of Management in Engineering},
  doi = {10.1061/jmenea.meeng-7838},
  url = {https://www.semanticscholar.org/paper/ab8511d75c0ea30100b61f277553bf810517cdc8}
}

@article{yu2027proxy,
  title = {{Proxy-utility dissociation in cross-domain intrusion detection}},
  author = {Si-Yuan Yu and O. Dib},
  year = {2027},
  journal = {Knowledge-Based Systems},
  doi = {10.1016/j.knosys.2026.117562},
  url = {https://www.semanticscholar.org/paper/54907f5485897ef5860f975fb95b22b123952f72}
}

@misc{anon2026dedicated,
  title = {{Dedicated cryptanalysis safeguards for Gemini}},
  author = {Anonymous},
  year = {2026},
  howpublished = {Google DeepMind blog},
  url = {https://deepmind.google/blog/dedicated-cryptanalysis-safeguards-for-gemini/}
}

@article{leeka2026expression,
  title = {{Expression-Level Cardinality Estimation Feedback in Microsoft SQL Server}},
  author = {Jyoti Leeka},
  year = {2026},
  journal = {Zenodo (CERN European Organization for Nuclear Research)},
  doi = {10.5281/zenodo.25660015},
  url = {https://doi.org/10.5281/zenodo.25660015}
}

@article{liu2027pvstruct,
  title = {{PVStruct-mamba: A structure-aware mamba network for fine-grained rooftop photovoltaic panel segmentation from high-resolution remote sensing images}},
  author = {Jia-Bin Liu and Xian-Kun Yang and Zhen Li and Yi-Bo Wang and Yi-Yun Luo and Jin-Nian Wang and Pei-Jun Du},
  year = {2027},
  journal = {Applied Energy},
  doi = {10.1016/j.apenergy.2026.129641},
  url = {https://www.semanticscholar.org/paper/d796a3951f3b66a7f60a5c51eac2d16e5a8dddd8}
}

@article{smith2026which,
  title = {{Which AI Applications Are Perceived as Ethical and Unethical for Nonprofits to Use?}},
  author = {Aimee Eleanor Smith and Cassandra M. Chapman},
  year = {2026},
  journal = {Nonprofit and Voluntary Sector Quarterly},
  doi = {10.1177/08997640261514020},
  url = {https://doi.org/10.1177/08997640261514020}
}

@article{alkhudhayr2027certified,
  title = {{Certified fairness-first UAV-assisted emergency restoration for NR-V2X networks with deadline-aware relaying}},
  author = {Hanadi Alkhudhayr and Amnah Alshahrani and Faten Derouez and Nazeer Ahmed and M. Alshahrani and Hind T. AlHashimi and Afaf Almehmadi and S. Asklany},
  year = {2027},
  journal = {Computer Networks},
  doi = {10.1016/j.comnet.2026.113039},
  url = {https://www.semanticscholar.org/paper/2169e39e5fa558f2b19e214aedf5fbdc44101845}
}

@article{yu2026data,
  title = {{Data collection and anomaly detection for internet of vehicles in intelligent transportation systems}},
  author = {Haipeng Yu and Mengmeng Xu and Hengzhou Xu and Hua Li},
  year = {2026},
  journal = {PeerJ Computer Science},
  doi = {10.7717/peerj-cs.4172},
  url = {https://doi.org/10.7717/peerj-cs.4172}
}

@article{vojsk2027precursor,
  title = {{A Precursor-Aware Framework for Evaluating Corner Cases in Autonomous Driving with Multimodal Models and V2X Collaboration}},
  author = {Matúš Čávojský and Matúš Dopiriak and Juraj Gazda and Gabriel Bugár},
  year = {2027},
  journal = {Computers, Materials \& Continua},
  doi = {10.32604/cmc.2026.088176},
  url = {https://doi.org/10.32604/cmc.2026.088176}
}

@article{muradova2025deep,
  title = {{DEEP LEARNING FOR CRITICAL INFRASTRUCTURE SECURITY IN ENERGY AND TRANSPORTATION}},
  author = {Elnara Muradova and Aziz Talibov and Elshan Hashimov},
  year = {2025},
  journal = {ГРААЛЬ НАУКИ},
  doi = {10.36074/grail-of-science.19.09.2025.039},
  url = {https://doi.org/10.36074/grail-of-science.19.09.2025.039}
}
```

---
Machine-readable handoff: [`state/latest_plan.json`](https://raw.githubusercontent.com/faysalchowdhoury/scholar-radar/main/state/latest_plan.json). Figures/tables → `scholar-viz`; prose refinement → `scholar-humanize`.
