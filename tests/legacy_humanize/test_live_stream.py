import pytest

from scholar_humanize import live_stream
from scholar_humanize.live_stream import clean_post, collect, register_gate

FORMAL = ("Replication matters. Our team repeated the original protocol in three separate "
          "cohorts and found a much smaller effect than the published estimate.")


def test_stage1_strips_and_length():
    cleaned = clean_post("New result \U0001F680 https://x.org/a @bob #physics is out.")
    assert "http" not in cleaned and "@bob" not in cleaned and "#" not in cleaned
    assert "\U0001F680" not in cleaned
    assert register_gate("Great talk.").stage == 1
    assert register_gate(" ".join(["word"] * 61) + ".").stage == 1


@pytest.mark.parametrize("text,label", [
    ("The new method is super fast and the benchmark results look strong overall.", "slang"),
    ("Tbh the replication effort was more successful than expected in every cohort.", "slang"),
    ("Researchers are gonna publish the full dataset after the review concludes.", "slang"),
    ("The fucking results replicated across every single cohort in the study.", "profanity"),
    ("Buy now to access the complete dataset and supplementary analysis files.", "spam"),
])
def test_stage2_slang_profanity_spam(text, label):
    res = register_gate(text)
    assert res.stage == 2 and res.reason.startswith(label)


@pytest.mark.parametrize("text,label", [
    ("The authors don't report confidence intervals for the secondary outcomes.", "contraction"),
    ("They've released the code and the trained weights for the full model.", "contraction"),
    ("The effect replicated in all three independent cohorts of patients!", "exclamation"),
    ("Why did the effect vanish in the third independent cohort of patients??", "repeated"),
    ("The INCREDIBLE effect replicated in all three independent cohorts.", "all-caps"),
    ("I found that the effect replicated in all three independent cohorts.", "first-person"),
    ("The data in my laboratory replicated the effect in three cohorts.", "first-person"),
    ("Your analysis replicated the effect in three independent cohorts.", "second person"),
])
def test_stage3_register(text, label):
    res = register_gate(text)
    assert res.stage == 3 and res.reason.startswith(label)


def test_stage4_cadence_and_grade():
    assert register_gate("The cat sat on the mat and it was a good day.").stage == 4
    assert "punctuation" in register_gate("Results replicated across three cohorts today").reason
    flat = ("The reported effect replicated across three cohorts. The original estimate "
            "shrank across later replications.")
    assert "flat cadence" in register_gate(flat).reason


def test_formal_we_register_passes():
    res = register_gate(FORMAL)
    assert res.passed and res.stage == 0


def test_collect_file(examples):
    posts, used = collect("file", path=examples / "sample_social_stream.jsonl")
    assert used == ["file"] and len(posts) >= 20
    passed = [p for p, g in live_stream.filter_posts(posts) if g.passed]
    assert len(passed) >= 6


def test_collect_auto_falls_through(monkeypatch):
    def dead(*_a, **_k):
        raise ConnectionError("rate limited")

    def alive(*_a, **_k):
        return [live_stream.Post(FORMAL, "mastodon")]

    monkeypatch.setitem(live_stream.COLLECTORS, "bluesky", dead)
    monkeypatch.setitem(live_stream.COLLECTORS, "mastodon", alive)
    monkeypatch.setitem(live_stream.COLLECTORS, "hackernews", dead)
    monkeypatch.setitem(live_stream.COLLECTORS, "reddit", dead)
    logs = []
    posts, used = collect("auto", log=logs.append)
    assert used == ["mastodon"] and len(posts) == 1
    assert sum("skipped" in m for m in logs) == 3


def test_html_to_text():
    assert live_stream.html_to_text("<p>Hello&amp;bye<br>there</p>") == "Hello&bye there"


def test_post_id_is_content_hash():
    a = live_stream.Post("Same text here.", "x")
    b = live_stream.Post("same   TEXT here", "y")
    assert a.id == b.id
