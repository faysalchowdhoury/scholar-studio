"""Affiliation & topic watchlist: seeded organizations, researcher profile, and issue-ops commands."""

from __future__ import annotations

import json
import logging
import re
import urllib.parse
from pathlib import Path

log = logging.getLogger(__name__)

# OpenAlex institution IDs and ROR IDs were resolved against api.openalex.org/institutions.
# `matchers` are lowercase substrings used to tag affiliations from sources without IDs (arXiv, Crossref, RSS).
DEFAULT_ORGS: list[dict] = [
    # ---- Corporate research labs ----
    {"name": "Google Research", "kind": "industry", "openalex_id": "I1291425158", "ror": "00njsd438",
     "matchers": ["google research", "google llc", "google inc", "google, "]},
    {"name": "Google DeepMind", "kind": "industry", "openalex_id": "I4210090411", "ror": "00971b260",
     "matchers": ["deepmind"]},
    {"name": "Meta FAIR", "kind": "industry", "openalex_id": "I4210114444", "ror": "01zbnvs85",
     "matchers": ["meta ai", "fundamental ai research", "facebook ai", "meta platforms", "meta (united states)"]},
    {"name": "Microsoft Research", "kind": "industry", "openalex_id": "I1290206253", "ror": "00d0nc645",
     "matchers": ["microsoft"]},
    {"name": "Amazon Science", "kind": "industry", "openalex_id": "I1311688040", "ror": "04mv4n011",
     "matchers": ["amazon"]},
    {"name": "Apple", "kind": "industry", "openalex_id": "I4210153776", "ror": "059hsda18",
     "matchers": ["apple inc", "apple (united states)", "apple machine learning"]},
    {"name": "NVIDIA", "kind": "industry", "openalex_id": "I4210127875", "ror": "03jdj4y14",
     "matchers": ["nvidia"]},
    {"name": "OpenAI", "kind": "industry", "openalex_id": "I4210161460", "ror": "05wx9n238",
     "matchers": ["openai"]},
    {"name": "Anthropic", "kind": "industry", "openalex_id": "I4387930290", "ror": "056y0v115",
     "matchers": ["anthropic pbc", "anthropic (united states)", "anthropic, san francisco"]},
    {"name": "IBM Research", "kind": "industry", "openalex_id": "I1341412227", "ror": "05hh8d621",
     "matchers": ["ibm research", "ibm t.j. watson", "ibm thomas j. watson", "ibm (united states)"]},
    # ---- Universities ----
    {"name": "MIT", "kind": "university", "openalex_id": "I63966007", "ror": "042nb2s44",
     "matchers": ["massachusetts institute of technology", "mit csail", " mit,", "(mit)"]},
    {"name": "Stanford University", "kind": "university", "openalex_id": "I97018004", "ror": "00f54p054",
     "matchers": ["stanford"]},
    {"name": "Carnegie Mellon University", "kind": "university", "openalex_id": "I74973139", "ror": "05x2bcf33",
     "matchers": ["carnegie mellon"]},
    {"name": "UC Berkeley", "kind": "university", "openalex_id": "I95457486", "ror": "01an7q238",
     "matchers": ["uc berkeley", "university of california, berkeley", "berkeley ai research"]},
    {"name": "ETH Zurich", "kind": "university", "openalex_id": "I35440088", "ror": "05a28rw58",
     "matchers": ["eth zurich", "eth zürich", "eidgenössische technische hochschule zürich"]},
    {"name": "University of Oxford", "kind": "university", "openalex_id": "I40120149", "ror": "052gg0110",
     "matchers": ["university of oxford", "oxford university"]},
    {"name": "University of Cambridge", "kind": "university", "openalex_id": "I241749", "ror": "013meh722",
     "matchers": ["university of cambridge"]},
    {"name": "Georgia Tech", "kind": "university", "openalex_id": "I130701444", "ror": "01zkghx44",
     "matchers": ["georgia institute of technology", "georgia tech"]},
    {"name": "UIUC", "kind": "university", "openalex_id": "I157725225", "ror": "047426m28",
     "matchers": ["university of illinois urbana-champaign", "university of illinois at urbana", "uiuc"]},
    {"name": "University of Washington", "kind": "university", "openalex_id": "I201448701", "ror": "00cvxb145",
     "matchers": ["university of washington"]},
]

# OpenAlex subfield IDs (verified): AI, networks, vision, information systems, software,
# automotive, control & systems, electrical/electronic engineering, energy engineering.
DEFAULT_SUBFIELDS = ["1702", "1705", "1707", "1710", "1712", "2203", "2207", "2208", "2102"]

DEFAULT_DOMAINS = [
    "Artificial Intelligence", "Machine Learning", "Deep Learning", "Neural Networks",
    "Foundation Models / Agents", "Cybersecurity", "Cyber-Physical / V2X / Smart-Grid Systems",
]

DEFAULT_ARXIV_CATEGORIES = ["cs.AI", "cs.LG", "cs.CR", "cs.CL", "cs.NE", "eess.SY"]

# Official public feeds. Anthropic publishes no RSS/Atom feed (all candidate URLs return 404), so its
# work is captured through the OpenAlex lineage filter and affiliation matchers instead.
DEFAULT_FEEDS = [
    {"lab": "Google Research", "url": "https://research.google/blog/rss/"},
    {"lab": "Google DeepMind", "url": "https://deepmind.google/blog/rss.xml"},
    {"lab": "Meta FAIR", "url": "https://research.facebook.com/feed/"},
    {"lab": "Meta FAIR", "url": "https://engineering.fb.com/feed/"},
    {"lab": "Microsoft Research", "url": "https://www.microsoft.com/en-us/research/feed/"},
    {"lab": "NVIDIA", "url": "https://developer.nvidia.com/blog/feed"},
    {"lab": "OpenAI", "url": "https://openai.com/news/rss.xml"},
    {"lab": "Anthropic", "url": None, "note": "No official public feed; covered via OpenAlex lineage."},
]

DEFAULT_PROFILE: dict = {
    "name": "ML for Smart & Sustainable Transportation and Grid-Interactive Cyber-Physical Systems",
    "summary": (
        "Machine learning for smart and sustainable transportation: EV charging-load forecasting and "
        "grid resilience, V2X and cyber-physical security, and predictive energy and emissions modeling. "
        "Preference for trending modern architectures (temporal graph networks, state-space models, "
        "foundation models, multimodal transformers) over physics-informed neural networks."
    ),
    "application_domains": [
        {"name": "EV charging-load forecasting & grid resilience",
         "keywords": ["electric vehicle", "ev charging", "charging station", "charging load", "grid",
                      "power system", "distribution network", "demand response", "vehicle-to-grid", "v2g",
                      "load forecasting", "smart grid", "resilience"]},
        {"name": "V2X / cyber-physical security",
         "keywords": ["v2x", "vehicular", "connected vehicle", "autonomous vehicle", "misbehavior",
                      "intrusion detection", "can bus", "cyber-physical", "false data injection", "spoofing",
                      "sybil", "anomaly detection", "attack", "adversarial"]},
        {"name": "Predictive energy & emissions modeling",
         "keywords": ["energy consumption", "emission", "carbon", "fuel", "battery", "state of charge",
                      "eco-driving", "sustainab", "energy prediction"]},
        {"name": "Smart & sustainable transportation",
         "keywords": ["traffic", "transportation", "mobility", "spatio-temporal", "spatiotemporal",
                      "trajectory", "ride-hailing", "transit", "road network", "intelligent transportation"]},
    ],
    "focus_architectures": [
        "temporal graph network", "state space model", "foundation model", "multimodal transformer",
    ],
    "preferred_architectures": [
        "temporal graph network", "graph neural network", "state space model", "mamba",
        "foundation model", "multimodal transformer", "transformer", "large language model",
        "diffusion model", "mixture of experts", "llm agent", "retrieval-augmented",
    ],
    "deprioritized_methods": ["physics-informed neural network", "pinn"],
    "topics": [
        "EV charging demand forecasting", "grid resilience under EV adoption",
        "V2X misbehavior detection", "cyber-physical security of charging infrastructure",
        "energy and emissions prediction for connected vehicles",
        "spatio-temporal foundation models for mobility",
    ],
    "target_venues": ["IEEE T-ITS", "IEEE Transactions on Smart Grid", "IEEE S&P", "ACM CCS",
                      "NeurIPS", "ICLR", "KDD", "Nature Energy", "Applied Energy"],
    "weights": {"novelty": 0.25, "momentum": 0.2, "reproducibility": 0.15, "alignment": 0.4},
}


def default_watchlist() -> dict:
    return {
        "organizations": [dict(o) for o in DEFAULT_ORGS],
        "openalex_subfields": list(DEFAULT_SUBFIELDS),
        "domains": list(DEFAULT_DOMAINS),
        "arxiv_categories": list(DEFAULT_ARXIV_CATEGORIES),
        "feeds": [dict(f) for f in DEFAULT_FEEDS],
    }


def _read_json(path: Path, default):
    if path.exists():
        try:
            return json.loads(path.read_text(encoding="utf-8"))
        except json.JSONDecodeError:
            log.warning("Could not parse %s; using defaults", path)
    return default


def write_json(path: Path, data) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def load_watchlist(state_dir: Path) -> dict:
    data = _read_json(Path(state_dir) / "watched_orgs.json", None)
    if not data:
        return default_watchlist()
    base = default_watchlist()
    base.update(data)
    return base


def load_profile(state_dir: Path) -> dict:
    data = _read_json(Path(state_dir) / "researcher_profile.json", None)
    if not data:
        return json.loads(json.dumps(DEFAULT_PROFILE))
    merged = json.loads(json.dumps(DEFAULT_PROFILE))
    merged.update(data)
    return merged


def match_orgs(affiliations: list[str], orgs: list[dict]) -> list[str]:
    """Return names of watched organizations whose matchers occur in any affiliation string."""
    found: list[str] = []
    text = " | ".join(a.lower() for a in affiliations if a)
    if not text:
        return found
    padded = f" {text} "
    for org in orgs:
        for m in org.get("matchers", []):
            if m and m.lower() in padded and org["name"] not in found:
                found.append(org["name"])
                break
    return found


def org_kind(name: str, orgs: list[dict]) -> str | None:
    for o in orgs:
        if o["name"] == name:
            return o.get("kind")
    return None


# ---------------- Issue-ops commands ----------------
COMMAND_RE = re.compile(r"^\s*[-*]?\s*(add-org|add-topic|remove-org|remove-topic)\s*:\s*(.+?)\s*$", re.I | re.M)


def parse_issue_commands(body: str) -> list[tuple[str, str]]:
    """Parse lines like `add-org: Purdue University` / `add-topic: V2X misbehavior detection`."""
    out = []
    for cmd, value in COMMAND_RE.findall(body or ""):
        value = value.strip().strip("`\"'")
        if value:
            out.append((cmd.lower(), value[:200]))
    return out


def resolve_institution(name: str, http_get=None) -> dict:
    """Best-effort lookup of OpenAlex/ROR IDs for a new organization (network optional)."""
    entry = {"name": name, "kind": "custom", "openalex_id": None, "ror": None,
             "matchers": [name.lower()]}
    if http_get is None:
        return entry
    try:
        url = ("https://api.openalex.org/institutions?per_page=1&select=id,ror,display_name&search="
               + urllib.parse.quote(name))
        data = json.loads(http_get(url).decode("utf-8"))
        if data.get("results"):
            r = data["results"][0]
            entry["openalex_id"] = r["id"].rsplit("/", 1)[-1]
            entry["ror"] = (r.get("ror") or "").rsplit("/", 1)[-1] or None
            disp = r.get("display_name", "")
            base = re.sub(r"\s*\(.*\)$", "", disp).lower()
            if base and base not in entry["matchers"]:
                entry["matchers"].append(base)
    except Exception as exc:  # noqa: BLE001 - network is optional here
        log.warning("Institution lookup failed for %s: %s", name, exc)
    return entry


def apply_commands(state_dir: Path, commands: list[tuple[str, str]], http_get=None) -> list[str]:
    """Apply parsed commands to state files. Returns human-readable change log lines."""
    state_dir = Path(state_dir)
    wl = load_watchlist(state_dir)
    prof = load_profile(state_dir)
    changes: list[str] = []
    for cmd, value in commands:
        if cmd == "add-org":
            if any(o["name"].lower() == value.lower() for o in wl["organizations"]):
                changes.append(f"= org already watched: {value}")
                continue
            entry = resolve_institution(value, http_get)
            wl["organizations"].append(entry)
            changes.append(f"+ org: {value} (openalex={entry['openalex_id']}, ror={entry['ror']})")
        elif cmd == "remove-org":
            before = len(wl["organizations"])
            wl["organizations"] = [o for o in wl["organizations"] if o["name"].lower() != value.lower()]
            changes.append(("- org: " if len(wl["organizations"]) < before else "= org not found: ") + value)
        elif cmd == "add-topic":
            if value.lower() in (t.lower() for t in prof["topics"]):
                changes.append(f"= topic already present: {value}")
                continue
            prof["topics"].append(value)
            changes.append(f"+ topic: {value}")
        elif cmd == "remove-topic":
            before = len(prof["topics"])
            prof["topics"] = [t for t in prof["topics"] if t.lower() != value.lower()]
            changes.append(("- topic: " if len(prof["topics"]) < before else "= topic not found: ") + value)
    write_json(state_dir / "watched_orgs.json", wl)
    write_json(state_dir / "researcher_profile.json", prof)
    return changes
