import os
import shutil
import sys
from pathlib import Path

import pytest

os.environ.setdefault("MPLBACKEND", "Agg")
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
DEMO = ROOT / "examples" / "demo"
HAS_LATEX = shutil.which("pdflatex") is not None


@pytest.fixture
def demo() -> Path:
    return DEMO


@pytest.fixture(autouse=True)
def sandbox(tmp_path, monkeypatch):
    """No network; every data/output path of the studio modules points into tmp_path."""
    import urllib.request

    def blocked(*_a, **_k):
        raise OSError("network disabled in tests")

    monkeypatch.setattr(urllib.request, "urlopen", blocked)
    data = tmp_path / "data"
    pairs = data / "feedback_logs" / "training_pairs.jsonl"
    import background_daemon
    import continuous_trainer
    import global_journal_harvester
    import rag_store
    import structural_dpo_collector
    import studio_common
    import visual_trend_harvester

    monkeypatch.setattr(structural_dpo_collector, "TRAINING_PAIRS", pairs)
    monkeypatch.setattr(continuous_trainer, "TRAINING_PAIRS", pairs)
    monkeypatch.setattr(continuous_trainer, "STATE_FILE", tmp_path / "models" / "state.json")
    monkeypatch.setattr(continuous_trainer, "DATASET", data / "feedback_logs" / "dpo.jsonl")
    monkeypatch.setattr(continuous_trainer, "HELDOUT", data / "feedback_logs" / "held.jsonl")
    monkeypatch.setattr(continuous_trainer, "MODELS", tmp_path / "models")
    monkeypatch.setattr(rag_store, "CHROMA_DIR", data / "chroma")
    monkeypatch.setattr(rag_store, "JSONL_DIR", data / "rag")
    monkeypatch.setattr(rag_store, "_client", lambda: None)
    monkeypatch.setattr(global_journal_harvester, "CURRICULUM_STATS", data / "curr.json")
    monkeypatch.setattr(global_journal_harvester, "JOURNAL_PRESETS", tmp_path / "presets")
    monkeypatch.setattr(visual_trend_harvester, "TRENDS", data / "trends.json")
    for name in ("PID", "STOP", "LOG", "CONFIG"):
        monkeypatch.setattr(background_daemon, name,
                            data / Path(str(getattr(background_daemon, name))).name)
    monkeypatch.setattr(background_daemon, "DATA", data)
    monkeypatch.setattr(studio_common, "FIGURES", tmp_path / "figures")
    monkeypatch.setattr(studio_common, "TABLES", tmp_path / "tables")
    data.mkdir(parents=True, exist_ok=True)
    yield tmp_path
    import matplotlib.pyplot as plt

    plt.close("all")


@pytest.fixture
def pairs_file(sandbox) -> Path:
    return sandbox / "data" / "feedback_logs" / "training_pairs.jsonl"
