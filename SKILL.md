---
name: scholar-studio
description: Write, humanize, illustrate and package a scientific manuscript with publication gates. Use when drafting or revising a paper section, building a figure, diagram or results table, checking captions and float references, verifying numbers and citations, compiling the PDF, or preparing a journal submission package. Enforces a stylometric score >= 90, diagram aesthetics >= 95, zero overflow and zero LaTeX warnings.
---

# scholar-studio workflow

Repository: https://github.com/faysalchowdhoury/scholar-studio. Run commands from its root with
`python cli.py <command>`; `python setup_check.py` confirms the environment first.

## 1. Set up the target

- Known publisher: `python cli.py presets --show ieee` (keys: elsevier, ieee, nature, acm,
  springer, wiley, asce).
- Specific journal: `python cli.py profile-journal 0968-090X` (ISSN or name). This distils the
  top 50 recent high-impact papers into `presets/journals/{issn}.json`: section order, caption
  word norms, citation style, abstract/keyword norms. Use the ISSN as `--preset` afterwards.
- New paper: `python cli.py presets --skeleton <preset> --title "..." --out main.tex`.
- Freeze results before writing numbers: `python cli.py freeze results_frozen.json`.

## 2. Figures and tables

1. Write a diagram spec (zones -> nodes -> edges; optional `panel_b` micro-chart). See
   `examples/demo/pipeline_spec.json`. Use tensor-shape `badge`s and `kind: "op"` nodes for
   operators.
2. `python cli.py render-fig spec.json --out figures` renders, critiques and refines (<= 3
   iterations). Read the JPG yourself as a final visual check.
3. `python cli.py render-table results.csv --spec table_spec.json --width single` writes the
   LaTeX and .docx tables and compiles the LaTeX at the target width.
4. Data plots: use the scholar-viz recipes (`src/scholar_viz/plot_recipes.py`) and check them with
   `diagram_critic.critique_chart(fig)`.

## 3. Prose: Writer <-> Critic loop

1. Write or revise the section. Introduce each float with a sentence whose subject is the float,
   then interpret it (compare, quantify, explain).
2. `python cli.py humanize section.tex -o section.tex --show-edits` applies safe repairs (AI
   cliches, em-dashes, 3-sentence repetition, stacked clauses) and scores the result.
3. If it prints BLOCKED, apply the MEDIUM suggestions yourself (bucket shares: <=10 words 12%,
   11-16 30%, 17-24 35%, 25-32 15%, 33+ 8%; vary openers), then rerun. Never pad with filler.
4. `python cli.py lint main.tex` (and `--fix` for placement, barriers, width bounds, captions).
5. `python cli.py guard main.tex --results results_frozen.json --bib refs.bib [--online]`.

## 4. Build and submit

1. `python cli.py check main.tex --results results_frozen.json --bib refs.bib --preset <p>` must
   print `ALL GATES PASS` (it runs humanize-score, lint, guard and verify-build).
2. `python cli.py package submission.json` produces declarations (CRediT, data and code
   availability, competing interests, funding, generative-AI disclosure), highlights (<= 85
   characters, no abbreviations), the 1328 x 531 graphical abstract, IEEE biographies, the cover
   letter and a zip under 40 MB. Resolve every `[TODO: ...]` with the authors.

## 5. Learning loop (optional, local)

- Every repair above is logged as a (rejected, chosen) pair in
  `data/feedback_logs/training_pairs.jsonl`. Log your own edits too:
  `python cli.py collect-diff --repo <manuscript repo> --install-hook`.
- `python cli.py harvest all --batches 2` streams open-access papers (nothing stored on disk).
- `python cli.py daemon` runs idle-time stress tests, harvesting and incremental LoRA-DPO
  training of `Qwen/Qwen2.5-7B-Instruct` with rollback (`--once` for one cycle, `--stop` to end).

## Hard rules

Never alter numbers, citations, labels or equations. Never invent references, results, funding or
conflict statements. Never rotate tables to landscape. Never finish with a gate still BLOCKED.
