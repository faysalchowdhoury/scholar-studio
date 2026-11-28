"""Section-by-section synthetic stress tests for the self-training daemon.

Each generator draws a random study (domain, method, data, metric, numbers) and writes two
versions of one section in LaTeX: a *chosen* version that passes the section gate and a
*rejected* version with one realistic structural fault:

==================  ==============================================================
section             fault in the rejected version
==================  ==============================================================
abstract            no quantitative result
introduction        contributions written as prose, no bulleted list
related_work        chronological author-by-author summary, no taxonomy or table
methodology         the same vector typeset with two different styles
experimental_setup  no baselines
results             no ablation study
discussion          no limitations or threats to validity
conclusion          copies the abstract, no future work
(architecture)      sections in the wrong order for the target venue
==================  ==============================================================

A pair is logged only when the real gate agrees: the chosen side has no HIGH finding for the
targeted rule and the rejected side has. That keeps label noise out of the DPO data.
"""

from __future__ import annotations

import random
from dataclasses import dataclass

from manuscript_linter import lint_section, lint_structure
from section_architecture import FAMILY_BLUEPRINTS, TITLES, split_tex
from structural_dpo_collector import log_pair

STUDIES = [
    {"task": "traffic incident detection", "where": "urban freeways", "method": "graph-temporal "
     "detector", "short": "GTD", "data": "loop detector records from 412 stations",
     "metric": "F1 score", "base": "a rule-based detector", "unit": "sensor", "cost": "delay"},
    {"task": "bearing fault diagnosis", "where": "wind turbine gearboxes", "method": "spectral "
     "attention network", "short": "SAN", "data": "vibration recordings from 36 turbines",
     "metric": "accuracy", "base": "an envelope-spectrum classifier", "unit": "turbine",
     "cost": "downtime"},
    {"task": "intrusion detection", "where": "vehicle-to-everything networks", "method": "causal "
     "trajectory model", "short": "CTM", "data": "message traces from 1,200 simulated vehicles",
     "metric": "detection rate", "base": "a plausibility-check filter", "unit": "vehicle",
     "cost": "missed attacks"},
    {"task": "crop yield forecasting", "where": "smallholder farms", "method": "multi-scale "
     "fusion regressor", "short": "MFR", "data": "satellite and weather records for 2,300 fields",
     "metric": "RMSE", "base": "a linear growth model", "unit": "field", "cost": "food losses"},
]
VENUES = ("ieee", "nature")


@dataclass
class Case:
    section: str
    rule: str
    good: str
    bad: str


def _study(rng: random.Random) -> dict:
    s = dict(rng.choice(STUDIES))
    s["gain"] = rng.choice([7.4, 9.1, 11.8, 13.5, 16.2])
    s["score"] = rng.choice([0.86, 0.89, 0.91, 0.93])
    s["base_score"] = round(s["score"] - s["gain"] / 100, 2)
    s["n"] = rng.choice([3, 4, 5])
    return s


# --------------------------------------------------------------------------- sections

def abstract(s: dict, quantitative: bool = True) -> str:
    result = (f"On {s['data']}, the {s['short']} reaches a {s['metric']} of {s['score']:.2f}, "
              f"which is {s['gain']:.1f}\\% better than {s['base']}, and it keeps false alarms "
              "below one per hour per site."
              if quantitative else
              f"On {s['data']}, the {s['short']} compares well with {s['base']} and keeps false "
              "alarms low across the sites we examined.")
    return (f"Operators of {s['where']} rely on {s['task']} to limit {s['cost']}, yet current "
            f"tools struggle when a single {s['unit']} drifts or fails, because they judge each "
            f"stream in isolation and cannot tell a faulty {s['unit']} from a real event. "
            f"Missed events and false alarms both carry a real price, and the problem grows as "
            f"networks add more {s['unit']}s every year. We propose the {s['method']} "
            f"({s['short']}), which compares each {s['unit']} with its neighbours over a sliding "
            "window and passes the agreement pattern to a small attention model that decides "
            "whether an event is real. The design needs no labels from the target site and "
            f"runs on commodity hardware. {result} An ablation shows that the neighbour "
            "comparison accounts for most of the gain. These results mean that operators can "
            f"deploy the detector on existing {s['unit']}s without new hardware, which supports "
            "faster and cheaper responses in practice and gives planners a reliable signal for "
            "maintenance decisions.")


def introduction(s: dict, bullets: bool = True) -> str:
    head = (f"Reliable {s['task']} is critical for {s['where']}: every hour of undetected "
            f"failure adds {s['cost']} for the people who depend on these systems, and the "
            f"number of {s['unit']}s in service keeps growing.\n\n"
            f"Most deployed systems judge each {s['unit']} on its own history~\\cite{{a1,a2}}. "
            f"However, they cannot separate a faulty {s['unit']} from a genuine event, and "
            "learning-based detectors need site-specific labels that operators rarely have"
            "~\\cite{a3}. This gap leaves operators choosing between missed events and alarm "
            "fatigue.\n\n")
    if bullets:
        return head + ("The contributions of this paper are:\n\\begin{itemize}\n"
                       f"\\item a {s['method']} that scores neighbour agreement instead of "
                       "single-stream anomalies;\n"
                       "\\item a label-free calibration step that transfers across sites;\n"
                       f"\\item an evaluation on {s['data']} with an ablation of every "
                       "component.\n\\end{itemize}\n")
    return head + (f"In this paper we develop a {s['method']} that scores neighbour agreement, "
                   "add a label-free calibration step that transfers across sites, and evaluate "
                   f"the approach on {s['data']} with an ablation of every component.\n")


RW_TABLE = ("\\begin{table}[htbp]\\centering\n\\caption{Capabilities of prior detectors and the "
            "proposed method.}\\label{tab:rw}\n\\begin{tabularx}{\\columnwidth}{@{}Xccc@{}}\n"
            "\\toprule\nMethod & Label-free & Fault-aware & Cross-site \\\\\n\\midrule\n"
            "Rule-based~\\cite{a1} & yes & no & yes \\\\\nSupervised~\\cite{a3} & no & no & no "
            "\\\\\nThis work & yes & yes & yes \\\\\n\\bottomrule\n\\end{tabularx}\n\\end{table}\n")


def related_work(s: dict, thematic: bool = True) -> str:
    if not thematic:
        return (f"In 2015, Smith et al.~\\cite{{a1}} proposed a threshold rule for {s['task']}. "
                "In 2017, Lee and Park~\\cite{a2} extended the rule with seasonal baselines. "
                "In 2019, Chen et al.~\\cite{a3} trained a supervised classifier on labelled "
                "events. In 2021, Garcia et al.~\\cite{a4} used a recurrent network on single "
                "streams. In 2023, Kim et al.~\\cite{a5} added attention to the recurrent "
                "model.\n")
    return ("We group prior work into three lines of research.\n\n"
            "\\paragraph{Rule-based detection} Thresholds on single streams remain the default "
            f"in {s['where']} because they are cheap and transparent~\\cite{{a1,a2}}, but they "
            "fire on sensor faults as readily as on real events.\n\n"
            "\\paragraph{Supervised learning} Classifiers trained on labelled events raise "
            "accuracy~\\cite{a3,a4}, although the labels rarely transfer to a new site.\n\n"
            "\\paragraph{Spatial agreement} Methods that compare neighbouring "
            f"{s['unit']}s~\\cite{{a5}} separate faults from events, yet they assume fixed "
            "neighbourhoods. Table~\\ref{tab:rw} compares the three lines with this work on "
            "the capabilities that matter for deployment, and it shows that no prior method is "
            "label-free, fault-aware and cross-site at the same time.\n\n" + RW_TABLE +
            "\nNone of these lines combines label-free operation with fault awareness; this "
            f"paper fills that gap with the {s['short']}.\n")


ARCH_FIG = ("\\begin{figure}[htbp]\\centering\\includegraphics[width=\\columnwidth]{arch}\n"
            "\\caption{Pipeline of the proposed detector from raw streams through neighbour "
            "agreement scoring to the calibrated alarm decision.}\\label{fig:arch}\n"
            "\\end{figure}\n")


def methodology(s: dict, consistent: bool = True) -> str:
    second = "\\mathbf{x}" if consistent else "\\boldsymbol{x}"
    return (f"Figure~\\ref{{fig:arch}} shows the pipeline of the {s['short']}: raw streams "
            "enter the agreement module, whose scores feed a small attention block and a "
            "calibration stage that issues the alarm.\n\n" + ARCH_FIG +
            f"\nLet $\\mathbf{{x}}_t$ denote the reading vector of one {s['unit']} at time $t$ "
            f"and let $\\mathcal{{N}}$ be its set of neighbours. The agreement score is\n"
            "\\begin{equation}\n"
            f"a_t = \\frac{{1}}{{|\\mathcal{{N}}|}}\\sum_{{j\\in\\mathcal{{N}}}} "
            f"\\lVert {second}_t - \\mathbf{{x}}^{{(j)}}_t \\rVert_2,\n\\end{{equation}}\n"
            "where the norm is taken over the window. The attention block weighs the scores of "
            "the last twelve windows, and the calibration stage sets the alarm threshold from "
            "the score distribution of the first week.\n\n"
            "The detector is implemented in PyTorch 2.3 and runs on a single NVIDIA RTX 4090 "
            "GPU; the source code is available on GitHub.\n")


def experimental_setup(s: dict, baselines: bool = True) -> str:
    base = (f"We compare against {s['base']}, a supervised classifier~\\cite{{a3}} and the "
            "spatial agreement method of~\\cite{a5}, using the settings their authors report.\n\n"
            if baselines else "")
    return (f"The dataset contains {s['data']}, split by time into 70\\% training, 15\\% "
            "validation and 15\\% test windows.\n\n" + base +
            "All models use the Adam optimizer with a learning rate of $10^{-3}$, a batch size "
            "of 64 and 50 epochs; the window size is 12 steps and was tuned on the validation "
            f"split. We report {s['metric']}, precision, recall and the false alarm rate per "
            f"{s['unit']} and day.\n")


RES_TABLE = ("\\begin{table}[htbp]\\centering\n\\caption{Test-set scores of the proposed "
             "detector and the baselines.}\\label{tab:main}\n\\begin{tabular}{@{}lc@{}}\n"
             "\\toprule\nMethod & Score \\\\\n\\midrule\nBaseline & 0.80 \\\\\nProposed & 0.90 "
             "\\\\\n\\bottomrule\n\\end{tabular}\n\\end{table}\n")


def results(s: dict, ablation: bool = True) -> str:
    abl = (f"The ablation removes each component in turn. Without the agreement module the "
           f"{s['metric']} drops by {s['gain'] * 0.7:.1f} points, and without calibration it "
           "drops by a further 2.1 points, so neighbour agreement carries most of the gain.\n"
           if ablation else
           f"The detector also behaves consistently across the {s['n']} regions in the test "
           "split.\n")
    return (f"Table~\\ref{{tab:main}} compares the {s['short']} with the baselines. The "
            f"{s['short']} reaches a {s['metric']} of {s['score']:.2f} against "
            f"{s['base_score']:.2f} for {s['base']}, and it outperforms every baseline because "
            f"it discounts {s['unit']}s whose readings disagree with their neighbours.\n\n" +
            RES_TABLE + "\n" + abl)


def discussion(s: dict, limitations: bool = True) -> str:
    text = (f"The gain arises because a faulty {s['unit']} disagrees with its neighbours while "
            f"a real event moves them together, so the agreement score separates the two "
            "cases that single-stream detectors confuse.\n\n")
    if limitations:
        text += (f"The study has limitations. The detector needs at least three neighbours per "
                 f"{s['unit']}, so sparse networks are out of scope. As a threat to validity, "
                 f"all test sites come from one operator, and the results may not generalise to "
                 "networks with different maintenance practice or sensor vendors.\n")
    else:
        text += ("The same pattern holds in every region, which supports the agreement "
                 "principle as a general design choice.\n")
    return text


def conclusion(s: dict, synthesised: bool = True) -> str:
    if not synthesised:
        return abstract(s)
    return (f"Comparing each {s['unit']} with its neighbours, rather than with its own past, "
            f"is what lets the {s['short']} separate faults from events without labels. The "
            f"{s['gain']:.1f}\\% gain over {s['base']} and the ablation point to the same "
            "mechanism, which suggests that agreement scoring should be the first stage of any "
            f"detector for {s['where']}. Future work will extend the neighbourhood definition to "
            f"sparse networks with fewer than three neighbours per {s['unit']} and evaluate the "
            "detector on data from a second operator.\n")


BUILDERS = {"abstract": abstract, "introduction": introduction, "related_work": related_work,
            "methodology": methodology, "experimental_setup": experimental_setup,
            "results": results, "discussion": discussion, "conclusion": conclusion}
TARGET_RULE = {"abstract": "abstract-move", "introduction": "intro-contributions",
               "related_work": "related-work-laundry-list", "methodology": "notation-inconsistent",
               "experimental_setup": "setup-baselines", "results": "results-ablation",
               "discussion": "discussion-limitations", "conclusion": "conclusion-copies-abstract"}


def make_case(section: str, rng: random.Random) -> tuple[Case, dict]:
    s = _study(rng)
    b = BUILDERS[section]
    return Case(section, TARGET_RULE[section], b(s, True), b(s, False)), s


def _rules(gate) -> set[str]:
    return {i.rule for i in gate.blocking}


def stress_section(section: str, rng: random.Random, path=None) -> int:
    """Generate, verify and log one (rejected, chosen) pair for ``section``."""
    case, s = make_case(section, rng)
    ctx = {"abstract": abstract(s)} if section == "conclusion" else {}
    good = lint_section(section, case.good, "tex", ctx)
    bad = lint_section(section, case.bad, "tex", ctx)
    if case.rule in _rules(good) or case.rule not in _rules(bad):
        return 0
    return int(bool(log_pair(case.bad, case.good, "section_structure", "daemon_synthetic",
                             {"synthetic": True, "rule": case.rule, "domain": s["task"]}, path,
                             section=section, section_count=len(FAMILY_BLUEPRINTS[
                                 "ieee_elsevier"]["order"]))))


def manuscript(s: dict, order: list[str]) -> str:
    body = []
    for sec in order:
        if sec == "abstract":
            continue
        text = BUILDERS[sec](s, True)
        if sec == "methodology" and "experimental_setup" not in order:  # Nature-style Methods
            text += "\n" + experimental_setup(s, True)
        body.append(f"\\section{{{TITLES[sec]}}}\n{text}")
    return ("\\documentclass{article}\\usepackage{graphicx,booktabs,tabularx,placeins}\n"
            f"\\begin{{document}}\n\\begin{{abstract}}\n{abstract(s)}\n\\end{{abstract}}\n" +
            "\n".join(body) + "\n\\end{document}\n")


def stress_order(rng: random.Random, path=None) -> int:
    """Wrong section order for the venue (rejected) vs. the venue's order (chosen)."""
    venue = rng.choice(VENUES)
    fam = "nature" if venue == "nature" else "ieee_elsevier"
    order = list(FAMILY_BLUEPRINTS[fam]["order"])
    wrong = order[:]
    if fam == "nature":  # IEEE habit: methods before results
        wrong.remove("methodology")
        wrong.insert(wrong.index("results"), "methodology")
    else:  # Nature habit: methods last
        wrong.remove("methodology")
        wrong.insert(wrong.index("discussion") + 1, "methodology")
    s = _study(rng)
    good, bad = manuscript(s, order), manuscript(s, wrong)
    g = lint_structure(split_tex(good), venue)
    b = lint_structure(split_tex(bad), venue)
    if "section-order" in _rules(g) or "section-order" not in _rules(b):
        return 0
    moved = next(x for x, y in zip(wrong, order) if x != y)
    return int(bool(log_pair(bad, good, "section_structure", "daemon_synthetic",
                             {"synthetic": True, "rule": "section-order", "venue": venue}, path,
                             section=moved, section_count=len(order))))


def run_section_stress(rng: random.Random, path=None) -> dict:
    out = {sec: stress_section(sec, rng, path) for sec in BUILDERS}
    out["order"] = stress_order(rng, path)
    return out
