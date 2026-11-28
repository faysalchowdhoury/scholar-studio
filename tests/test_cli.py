from studio_cli import build_parser, main

COMMANDS = {"humanize", "render-fig", "render-table", "profile-journal", "lint", "verify-build",
            "harvest-sections", "lint-section",
            "package", "harvest", "train", "daemon", "guard", "freeze", "critic", "presets",
            "collect-diff", "check"}


def test_all_required_commands_exist():
    sub = next(a for a in build_parser()._actions if a.dest == "cmd")
    assert COMMANDS <= set(sub.choices)


def test_lint_and_guard_exit_codes(demo, capsys):
    assert main(["lint", str(demo / "main.tex")]) == 0
    assert main(["lint", str(demo / "bad_main.tex")]) == 1
    assert main(["guard", str(demo / "main.tex"), "--results",
                 str(demo / "results_frozen.json"), "--bib", str(demo / "refs.bib")]) == 0


def test_humanize_and_render(tmp_path, demo, capsys):
    out = tmp_path / "h.tex"
    assert main(["humanize", str(demo / "main.tex"), "-o", str(out), "--no-log"]) == 0
    assert out.exists()
    assert main(["render-fig", "example", "--out", str(tmp_path), "--no-refine"]) == 0
    assert (tmp_path / "example_pipeline.svg").exists()


def test_presets_and_train_status(capsys):
    assert main(["presets"]) == 0
    assert "elsevier" in capsys.readouterr().out
    assert main(["train", "--status"]) == 0
    assert main(["presets", "--show", "nope"]) == 2
