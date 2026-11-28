"""Trend & gap analysis over newly crawled abstracts.

TF-IDF keyphrases (1-3 grams), keyphrase co-occurrence clustering, lexicon-based detection of
architectures / datasets / threat models, limitation & future-work hook mining, and per-paper
scoring on Novelty, Industry Momentum, Code Reproducibility and Profile Alignment.
"""

from __future__ import annotations

import math
import re
from collections import Counter, defaultdict

try:  # numpy accelerates the TF-IDF math; a pure-Python path keeps the module usable without it.
    import numpy as np
except Exception:  # noqa: BLE001 - broken/missing numpy builds fall back to pure Python
    np = None

STOPWORDS = set("""
a about above across after again against all almost also am among an and any are as at be because been
before being below between both but by can could did do does doing done down during each either else
enough etc even ever every few for from further had has have having he her here hers him his how however
i if in into is it its itself just least less let like made make many may me might more most much must
my near need neither no nor not now of off often on once one only or other our ours out over own per
perhaps rather really same see seem several shall she should show shows shown since so some such than
that the their them then there these they this those though through thus to too toward towards under
until up upon us use used uses using very via was we well were what when where whether which while who
whom whose why will with within without would yet you your paper propose proposed approach method methods
results result based novel new work study existing however furthermore moreover recent recently state art
significantly significant demonstrate demonstrates achieve achieves outperforms extensive experiments
experiment framework model models task tasks performance problem two three first second also address
introduce present presents provide provides different various specific particular large small high low
""".split())

TOKEN_RE = re.compile(r"[a-z][a-z0-9\-]+")
SENT_RE = re.compile(r"(?<=[.!?])\s+")

ARCHITECTURES = {
    "temporal graph network": ["temporal graph network", "temporal graph", "dynamic graph", "tgn"],
    "graph neural network": ["graph neural network", "gnn", "graph convolution", "graph attention"],
    "state space model": ["state space model", "state-space model", "mamba", "s4 ", "selective scan", "ssm"],
    "foundation model": ["foundation model", "pretrained model", "pre-trained model", "time series foundation"],
    "large language model": ["large language model", "llm", "language model"],
    "llm agent": ["agentic", "llm agent", "ai agent", "multi-agent", "tool use", "autonomous agent"],
    "multimodal transformer": ["multimodal", "multi-modal", "vision-language", "vision language"],
    "transformer": ["transformer", "self-attention", "attention mechanism"],
    "diffusion model": ["diffusion model", "denoising diffusion", "score-based"],
    "mixture of experts": ["mixture of experts", "mixture-of-experts", "moe"],
    "retrieval-augmented generation": ["retrieval-augmented", "retrieval augmented", "rag "],
    "reinforcement learning": ["reinforcement learning", "policy optimization", "rlhf", "q-learning"],
    "federated learning": ["federated learning", "federated"],
    "physics-informed neural network": ["physics-informed", "pinn"],
}

THREAT_MODELS = {
    "adversarial examples": ["adversarial example", "adversarial attack", "adversarial perturbation", "evasion attack"],
    "data poisoning / backdoor": ["poisoning", "backdoor", "trojan"],
    "false data injection": ["false data injection", "fdi attack", "fdia"],
    "spoofing / sybil": ["spoofing", "sybil", "impersonation", "gps spoofing"],
    "jamming / DoS": ["jamming", "denial of service", "denial-of-service", "ddos"],
    "V2X misbehavior": ["misbehavior", "misbehaviour", "position falsification"],
    "prompt injection / jailbreak": ["prompt injection", "jailbreak"],
    "privacy inference": ["membership inference", "model inversion", "privacy leakage", "differential privacy"],
    "intrusion": ["intrusion detection", "intrusion", "anomaly detection", "malware"],
}

DATASET_RE = re.compile(
    r"\b([A-Z][A-Za-z0-9\-]{2,}(?:[- ][A-Z0-9][A-Za-z0-9\-]*)?)\s+(?:dataset|benchmark|corpus)\b"
    r"|\b(?:dataset|benchmark)s?\s+(?:called|named)\s+([A-Z][A-Za-z0-9\-]+)")

LIMITATION_CUES = ("future work", "limitation", "remains challenging", "remain challenging", "open problem",
                   "open question", "not yet", "fail to", "fails to", "lack of", "lacks", "under-explored",
                   "underexplored", "little attention", "remains unclear", "is limited", "are limited",
                   "do not generalize", "does not generalize", "scalability", "costly")


# --------------------------------------------------------------------------- text utilities
def tokens(text: str) -> list[str]:
    return [t.strip("-") for t in TOKEN_RE.findall((text or "").lower()) if t.strip("-")]


def ngrams(text: str, n_max: int = 3) -> list[str]:
    """Candidate keyphrases: 1-3 grams that neither start nor end with a stopword."""
    toks = tokens(text)
    out = []
    for n in range(1, n_max + 1):
        for i in range(len(toks) - n + 1):
            gram = toks[i:i + n]
            if gram[0] in STOPWORDS or gram[-1] in STOPWORDS or len(gram[-1]) < 3:
                continue
            if n == 1 and (gram[0] in STOPWORDS or len(gram[0]) < 4):
                continue
            out.append(" ".join(gram))
    return out


def doc_text(p: dict) -> str:
    return f"{p.get('title', '')}. {p.get('title', '')}. {p.get('abstract', '')}"


class TfIdf:
    """Small TF-IDF vectorizer (numpy when available, pure Python otherwise)."""

    def __init__(self, docs: list[str], n_max: int = 3, min_df: int = 1):
        self.docs_terms = [Counter(ngrams(d, n_max)) for d in docs]
        df: Counter = Counter()
        for c in self.docs_terms:
            df.update(c.keys())
        self.vocab = sorted(t for t, f in df.items() if f >= min_df)
        self.index = {t: i for i, t in enumerate(self.vocab)}
        n = max(len(docs), 1)
        self.idf = {t: math.log((1 + n) / (1 + df[t])) + 1.0 for t in self.vocab}
        self.df = df
        self.n_docs = len(docs)

    def vector(self, counts: Counter) -> dict[str, float]:
        vec = {t: (1 + math.log(c)) * self.idf[t] for t, c in counts.items() if t in self.idf}
        norm = math.sqrt(sum(v * v for v in vec.values())) or 1.0
        return {t: v / norm for t, v in vec.items()}

    def transform(self, text: str) -> dict[str, float]:
        return self.vector(Counter(ngrams(text)))

    def doc_vectors(self) -> list[dict[str, float]]:
        return [self.vector(c) for c in self.docs_terms]

    def matrix(self):
        """Dense L2-normalised matrix (numpy) or list of sparse dicts."""
        vecs = self.doc_vectors()
        if np is None or not self.vocab:
            return vecs
        m = np.zeros((len(vecs), len(self.vocab)))
        for i, v in enumerate(vecs):
            for t, w in v.items():
                m[i, self.index[t]] = w
        return m


def cosine(a: dict[str, float], b: dict[str, float]) -> float:
    if len(a) > len(b):
        a, b = b, a
    return sum(w * b.get(t, 0.0) for t, w in a.items())


def top_keyphrases(tfidf: TfIdf, k: int = 25) -> list[tuple[str, float]]:
    """Corpus-level keyphrases: summed TF-IDF weight, preferring multi-word phrases, deduping sub-phrases."""
    if np is not None and tfidf.vocab:
        m = tfidf.matrix()
        scores = dict(zip(tfidf.vocab, m.sum(axis=0).tolist(), strict=True))
    else:
        scores = defaultdict(float)
        for v in tfidf.doc_vectors():
            for t, w in v.items():
                scores[t] += w
    ranked = sorted(((t, s * (1 + 0.35 * (t.count(" ")))) for t, s in scores.items() if tfidf.df[t] >= 2 or tfidf.n_docs < 4),
                    key=lambda x: -x[1])
    chosen: list[tuple[str, float]] = []
    for t, s in ranked:
        if any(t in c or c in t for c, _ in chosen):
            continue
        chosen.append((t, round(s, 4)))
        if len(chosen) >= k:
            break
    return chosen


def cooccurrence_clusters(papers: list[dict], phrases: list[str], min_weight: int = 2) -> list[dict]:
    """Group keyphrases that co-occur in >= min_weight abstracts (connected components)."""
    texts = [doc_text(p).lower() for p in papers]
    present = {ph: {i for i, t in enumerate(texts) if ph in t} for ph in phrases}
    parent = {ph: ph for ph in phrases}

    def find(x):
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x

    for i, a in enumerate(phrases):
        for b in phrases[i + 1:]:
            if len(present[a] & present[b]) >= min_weight:
                parent[find(a)] = find(b)
    groups: dict[str, list[str]] = defaultdict(list)
    for ph in phrases:
        groups[find(ph)].append(ph)
    clusters = []
    for members in groups.values():
        docs = set().union(*(present[m] for m in members))
        if len(members) >= 2 or len(docs) >= 3:
            clusters.append({"label": " / ".join(members[:3]), "phrases": members, "papers": len(docs)})
    return sorted(clusters, key=lambda c: (-c["papers"], -len(c["phrases"])))[:8]


_CUE_CACHE: dict[int, list[tuple[str, re.Pattern]]] = {}


def _compiled(lexicon: dict[str, list[str]]) -> list[tuple[str, re.Pattern]]:
    """Word-boundary cue patterns: short cues (<=4 chars, e.g. 'rag', 'moe', 'ssm') must match whole words."""
    key = id(lexicon)
    if key not in _CUE_CACHE:
        pats = []
        for name, cues in lexicon.items():
            parts = []
            for c in cues:
                c = c.strip()
                tail = r"(?![a-z0-9])" if len(c) <= 4 else ""
                parts.append(r"(?<![a-z0-9])" + re.escape(c) + tail)
            pats.append((name, re.compile("|".join(parts))))
        _CUE_CACHE[key] = pats
    return _CUE_CACHE[key]


def detect(text: str, lexicon: dict[str, list[str]]) -> list[str]:
    low = (text or "").lower()
    return [name for name, pat in _compiled(lexicon) if pat.search(low)]


def find_datasets(text: str) -> list[str]:
    out = []
    for a, b in DATASET_RE.findall(text or ""):
        name = (a or b).strip()
        if name and name.lower() not in STOPWORDS and name not in out and not name.lower().startswith(("the ", "this ", "our ")):
            out.append(name)
    return out[:5]


def limitation_hooks(text: str) -> list[str]:
    hooks = []
    for s in SENT_RE.split(text or ""):
        low = s.lower()
        if any(c in low for c in LIMITATION_CUES) and 30 < len(s) < 400:
            hooks.append(s.strip())
    return hooks[:3]


def domain_scores(text: str, profile: dict) -> dict[str, float]:
    low = (text or "").lower()
    out = {}
    for d in profile.get("application_domains", []):
        hits = sum(1 for k in d["keywords"] if k in low)
        out[d["name"]] = min(hits / 3.0, 1.0)
    return out


# --------------------------------------------------------------------------- scoring
def score_papers(papers: list[dict], profile: dict, orgs: list[dict], tfidf: TfIdf | None = None) -> list[dict]:
    if not papers:
        return []
    tfidf = tfidf or TfIdf([doc_text(p) for p in papers])
    vecs = tfidf.doc_vectors()
    profile_text = " ".join([profile.get("summary", "")] + profile.get("topics", [])
                            + [k for d in profile.get("application_domains", []) for k in d["keywords"]]
                            + profile.get("preferred_architectures", []))
    pvec = tfidf.transform(profile_text)
    kinds = {o["name"]: o.get("kind") for o in orgs}
    preferred = set(profile.get("preferred_architectures", []))
    deprioritized = profile.get("deprioritized_methods", [])
    w = profile.get("weights", {"novelty": 0.25, "momentum": 0.2, "reproducibility": 0.15, "alignment": 0.4})
    max_idf = max(tfidf.idf.values()) if tfidf.idf else 1.0

    scored = []
    for p, v in zip(papers, vecs, strict=True):
        text = doc_text(p)
        archs = detect(text, ARCHITECTURES)
        threats = detect(text, THREAT_MODELS)
        doms = domain_scores(text, profile)
        # Novelty: rarity of the paper's strongest terms within today's corpus + emerging-architecture bonus.
        top_terms = sorted(v.items(), key=lambda x: -x[1])[:8]
        rarity = sum(tfidf.idf.get(t, 0) for t, _ in top_terms) / (len(top_terms) * max_idf or 1)
        arch_bonus = 0.25 if any(a in preferred for a in archs) else 0.0
        novelty = min(1.0, 0.75 * rarity + arch_bonus)
        # Momentum: industry lab > top university; blog/same-day releases and citations add signal.
        labs = p.get("labs", [])
        momentum = 0.0
        if any(kinds.get(lab) == "industry" for lab in labs):
            momentum = 0.8
        elif labs:
            momentum = 0.6
        if p.get("kind") == "blog":
            momentum += 0.15
        momentum += min(math.log1p(p.get("cited_by_count", 0)) / 10, 0.2)
        momentum = min(momentum, 1.0)
        repro = min(1.0, (0.6 if p.get("code_links") else 0) + (0.4 if p.get("dataset_links") else 0))
        alignment = cosine(v, pvec)
        alignment = min(1.0, 2.5 * alignment + 0.5 * max(doms.values() or [0]))
        if any(d in text.lower() for d in deprioritized):
            alignment *= 0.6
        composite = (w["novelty"] * novelty + w["momentum"] * momentum
                     + w["reproducibility"] * repro + w["alignment"] * alignment)
        q = dict(p)
        q.update({
            "architectures": archs, "threat_models": threats, "domains": {k: round(x, 2) for k, x in doms.items() if x},
            "datasets": find_datasets(p.get("abstract", "")), "limitations": limitation_hooks(p.get("abstract", "")),
            "key_terms": [t for t, _ in top_terms[:5]],
            "scores": {"novelty": round(novelty, 3), "momentum": round(momentum, 3),
                       "reproducibility": round(repro, 3), "alignment": round(alignment, 3),
                       "composite": round(composite, 3)},
        })
        scored.append(q)
    return sorted(scored, key=lambda x: -x["scores"]["composite"])


def find_gaps(scored: list[dict], profile: dict, top_k: int = 5) -> list[dict]:
    """Cross-domain intersections: architectures with momentum today x profile domains with sparse coverage."""
    arch_momentum: dict[str, float] = defaultdict(float)
    arch_count: Counter = Counter()
    for p in scored:
        for a in p["architectures"]:
            arch_momentum[a] += p["scores"]["momentum"] + p["scores"]["novelty"]
            arch_count[a] += 1
    preferred = profile.get("preferred_architectures", [])
    focus = profile.get("focus_architectures", [])
    deprioritized = set(profile.get("deprioritized_methods", []))
    candidates = set(arch_count) | {a for a in ARCHITECTURES if a in preferred or a in focus}
    gaps = []
    for arch in candidates:
        if arch in deprioritized or "physics-informed" in arch:
            continue
        for d in profile.get("application_domains", []):
            co = [p for p in scored if arch in p["architectures"] and p["domains"].get(d["name"], 0) > 0]
            dom_papers = [p for p in scored if p["domains"].get(d["name"], 0) > 0]
            bonus = 1.5 if arch in focus else 0.3 if arch in preferred else 0.0
            heat = min(arch_momentum.get(arch, 0.0), 3.0) + bonus
            score = (heat + 0.3 * len(dom_papers) ** 0.5) / (1.0 + len(co))
            evidence = sorted((p for p in scored if arch in p["architectures"]), key=lambda p: -p["scores"]["composite"])[:3]
            gaps.append({
                "architecture": arch, "domain": d["name"], "score": round(score, 3),
                "arch_papers_today": arch_count.get(arch, 0), "domain_papers_today": len(dom_papers),
                "intersection_papers_today": len(co),
                "intersection_with_threat_model": sum(1 for p in co if p["threat_models"]),
                "evidence_ids": [p["id"] for p in evidence],
            })
    gaps.sort(key=lambda g: -g["score"])
    seen_dom: Counter = Counter()
    out = []
    for g in gaps:  # diversify: at most two gaps per domain
        if seen_dom[g["domain"]] >= 2:
            continue
        seen_dom[g["domain"]] += 1
        out.append(g)
        if len(out) >= top_k:
            break
    return out


def analyze(papers: list[dict], profile: dict, orgs: list[dict]) -> dict:
    tfidf = TfIdf([doc_text(p) for p in papers]) if papers else None
    scored = score_papers(papers, profile, orgs, tfidf) if papers else []
    phrases = top_keyphrases(tfidf, 25) if tfidf else []
    clusters = cooccurrence_clusters(papers, [p for p, _ in phrases[:20]]) if papers else []
    arch_counts = Counter(a for p in scored for a in p["architectures"])
    threat_counts = Counter(t for p in scored for t in p["threat_models"])
    dataset_counts = Counter(d for p in scored for d in p["datasets"])
    limitations = [{"paper_id": p["id"], "title": p["title"], "hook": h} for p in scored[:40] for h in p["limitations"]][:10]
    return {
        "n_papers": len(scored),
        "scored": scored,
        "keyphrases": phrases,
        "clusters": clusters,
        "architectures": arch_counts.most_common(),
        "threat_models": threat_counts.most_common(),
        "datasets": dataset_counts.most_common(10),
        "limitations": limitations,
        "gaps": find_gaps(scored, profile),
        "backend": "numpy" if np is not None else "python",
    }
