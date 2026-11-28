import json
import shutil

from scholar_humanize.cli import main
from scholar_humanize.continual_trainer import repeated_ngram_positions, run_adaptive
from scholar_humanize.fact_check import compare
from scholar_humanize.replay_buffer import AIBloatExpander, ReplayBuffer, replay_mix

HUMAN = r"Accuracy rose to 91.2\% \cite{a}. Our model used 64 GPUs and helps clinicians."


def test_expander_is_deterministic_and_fact_preserving():
    exp = AIBloatExpander()
    out = exp.expand(HUMAN)
    assert out == exp.expand(HUMAN)
    assert len(out) > len(HUMAN) * 1.4
    assert compare(HUMAN, out) == {}


def test_replay_buffer_dedupe_and_cap(tmp_path):
    buf = ReplayBuffer(tmp_path / "rb.jsonl", cap=3)
    for i in range(5):
        assert buf.add({"id": str(i), "reward": i / 10, "burstiness": 0.1, "human": "x"})
    assert not buf.add({"id": "1", "reward": 1})
    buf.save()
    again = ReplayBuffer(tmp_path / "rb.jsonl", cap=3)
    assert [r["id"] for r in again.records] == ["4", "3", "2"]


def test_replay_mix_ratio():
    anchors = [{"id": f"a{i}", "text": "anchor."} for i in range(100)]
    live = [{"id": f"l{i}", "human": "live."} for i in range(100)]
    mix = replay_mix(anchors, live, 50, 0.7, seed=1)
    assert sum(m["origin"] == "anchor" for m in mix) == 35
    small = replay_mix(anchors, live[:5], 50, 0.7)
    assert sum(m["origin"] == "live" for m in small) == 5 and len(small) == 50


def test_repeated_ngram_positions():
    assert repeated_ngram_positions([1, 2, 3, 4, 1, 2, 3]) == [6]


def _state(tmp_path):
    root = __import__("pathlib").Path(__file__).resolve().parents[2]
    state = tmp_path / "state"
    state.mkdir()
    shutil.copy(root / "state" / "humanize" / "academic_anchors.jsonl", state)
    return root, state


def test_adaptive_run_writes_all_state(tmp_path):
    root, state = _state(tmp_path)
    stream = root / "examples" / "sample_social_stream.jsonl"
    m1 = run_adaptive(state, "file", stream, max_batches=3, log=lambda _m: None)
    assert m1["step"] == 1 and m1["accepted"] >= 6 and m1["critic_pass_rate"] > 0.5
    for name in ("replay_buffer.jsonl", "live_cadence_model.json", "exemplars.json",
                 "dynamic_blocklist.json", "live_metrics.jsonl", "TRAINING_LOG.md",
                 "burstiness_profile.png"):
        assert (state / name).exists(), name
    model = json.loads((state / "live_cadence_model.json").read_text())
    assert {"step", "buffer_size", "target_burstiness", "critic_pass_rate"} <= set(model)
    ex = json.loads((state / "exemplars.json").read_text())
    assert ex["pairs"][0]["before"] != ex["pairs"][0]["after"]
    assert "| Step |" in (state / "TRAINING_LOG.md").read_text()

    m2 = run_adaptive(state, "file", stream, log=lambda _m: None)
    assert m2["step"] == 2 and m2["accepted"] == 0  # same stream -> all duplicates
    assert len((state / "live_metrics.jsonl").read_text().splitlines()) == 2


def test_auto_falls_back_to_file_when_offline(tmp_path):
    root, state = _state(tmp_path)
    m = run_adaptive(state, "auto", root / "examples" / "sample_social_stream.jsonl",
                     max_batches=1, log=lambda _m: None)
    assert "file-fallback" in m["sources"] and m["accepted"] > 0


def test_cli_live_and_lint(tmp_path, examples, capsys):
    _, state = _state(tmp_path)
    assert main(["live", "--source", "file", "--path",
                 str(examples / "sample_social_stream.jsonl"), "--state-dir", str(state)]) == 0
    assert main(["lint", str(examples / "sample_ai_draft.tex"), "--state-dir", str(state),
                 "--fail-on", "high"]) == 1
    assert main(["lint", str(examples / "sample_humanized.tex"), "--state-dir", str(state),
                 "--fail-on", "high"]) == 0
    assert main(["lint", str(examples / "sample_ai_draft.tex"), "--format", "markdown",
                 "--state-dir", str(state)]) == 0
    out = capsys.readouterr().out
    assert "| [HIGH] |" in out
    png = tmp_path / "p.png"
    assert main(["plot", str(examples / "sample_humanized.tex"), "-o", str(png)]) == 0
    assert png.stat().st_size > 1000
