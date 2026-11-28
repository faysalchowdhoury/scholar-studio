import os
from pathlib import Path

import pytest

os.environ.setdefault("MPLBACKEND", "Agg")

ROOT = Path(__file__).resolve().parents[2]
EXAMPLES = ROOT / "examples"


@pytest.fixture
def examples() -> Path:
    return EXAMPLES


@pytest.fixture(autouse=True)
def no_network(monkeypatch):
    """Unit tests never touch the network; collectors are tested with stubs."""
    import urllib.request

    def blocked(*_a, **_k):
        raise OSError("network disabled in tests")

    monkeypatch.setattr(urllib.request, "urlopen", blocked)
    monkeypatch.delenv("OPENAI_API_KEY", raising=False)
    monkeypatch.delenv("SH_BENCHMARK_URLS", raising=False)
