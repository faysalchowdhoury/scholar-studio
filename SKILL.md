---
name: scholar-studio
description: Write, humanize, illustrate and package a scientific manuscript with publication gates. Use when drafting or revising a paper section, building a figure, diagram or results table, checking captions and float references, verifying numbers and citations, compiling the PDF, or preparing a journal submission package, or reviewing a draft for research gap, methods-results consistency and reference accuracy. Also checks that the section count and order match the target journal and that every section (abstract, introduction, related work, methodology, experimental setup, results, discussion, conclusion) meets its structural requirements. Enforces a stylometric score >= 90, diagram aesthetics >= 95, zero overflow and zero LaTeX warnings.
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
- Section blueprint: `python cli.py harvest-sections 0968-090X` parses open-access full texts
  (Europe PMC JATS, S2ORC records via `--s2orc`, OpenAlex OA PDFs) section by section and caches
  the journal's core section count, section order and word share per section. Nature-family
  journals measure as Intro > Results > Discussion > Methods; IEEE/Elsevier as Intro > Related
  Work > Methodology > Setup > Results > Discussion > Conclusion. Without an ISSN, `--venue ieee`
  (or nature, elsevier, acm, springer, wiley, asce) uses the publisher prior.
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
   Balanced layout: two floats may not sit back to back (`stacked-floats`, blocking), and a bridge
   of only a line or two between floats is flagged (`thin-bridge`). Fix it with analysis of real
   results, never filler. After building, look at the pages too, since LaTeX can still move floats
   together and leave half-empty pages; lower the height of tall figures when that happens.
5. `python cli.py lint-section main.tex --venue <ISSN or preset>` checks section count and order,
   then each section (use `--section <name>` while drafting one section, or `--text --section
   <name>` on a file that holds just that section):
   - abstract: 150-250 words; problem, method, quantitative result, impact.
   - introduction: motivation, technical gap, bulleted contribution list.
   - related_work: thematic subsections, booktabs comparison table bounded to the column, last
     paragraph states the gap. No "In 2019, X et al. proposed ..." chains.
   - methodology: one notation per symbol, architecture figure discussed in a sentence,
     implementation details.
   - experimental_setup: datasets, baselines, hyperparameters, metrics (inside Methods for
     Nature-family venues).
   - results: benchmark against baselines, ablation study, narrative discussion of every float.
   - discussion: mechanism, limitations, threats to validity.
   - conclusion: synthesis that does not repeat the abstract; concrete future work.
   The full `lint-section` run also reports `reference-count` when a paper cites fewer sources than
   three quarters of recent articles in the venue. Pass the ISSN as `--venue` to compare with that
   journal. Add only references you have verified and that support the sentence citing them.
   `python cli.py mine-norms [ISSN ...]` refreshes `state/norms/layout_refs.json`; the
   `layout-norms` workflow does it daily.
6. `python cli.py guard main.tex --results results_frozen.json --bib refs.bib [--online]`.
7. T-ITS or other IEEEtran two-column targets: follow `docs/ieee-tits-layout.md` and run
   `python check_ieee_layout.py .` (stacked floats, height caps, `[!tb]`/`[!t]` placement, paragraph
   length). `/fix-ieee-layout` repairs the violations. These rules replace the `[htbp]` default.

## 4. Substance review (before build, and when reviewing a draft)

Clean English does not repair weak reasoning, and passing gates does not prove it is sound. Read
the whole paper as a sceptical reviewer and report each failure with its location. Do not polish
over it.

- Introduction: a reader can name what earlier studies left unresolved and why this paper is
  needed now.
- Methods to results: every variable and analysis announced in the methods has a reported result,
  and every result has a described method. List the orphans on both sides. A full `lint-section`
  run warns about common analyses and metrics only (`methods-without-result`,
  `result-without-method`); check study variables and anything else by reading.
- Internal consistency: explanations, terms and claims agree from one section to the next.
- References: each one exists and supports the sentence that cites it. A key present in the .bib
  proves neither, so run `guard --online` and then check the claim against the source. Mark any
  source you could not open as unverified.
- Figures and tables: numbering, cross-references, values and captions match the text.
- Limitations: stated specifically, with their effect on the conclusions.
- Author ownership: ask the authors why each method was chosen, what each main result means and
  where the work stops holding. Do not write an answer for them that they have not given.

## 5. Build and submit

1. `python cli.py check main.tex --results results_frozen.json --bib refs.bib --preset <p>
   --venue <ISSN or preset>` must print `ALL GATES PASS` (it runs humanize-score, lint, the
   section gate, guard and verify-build).
2. `python cli.py package submission.json` produces declarations (CRediT, data and code
   availability, competing interests, funding, generative-AI disclosure), highlights (<= 85
   characters, no abbreviations), the 1328 x 531 graphical abstract, IEEE biographies, the cover
   letter and a zip under 40 MB. Resolve every `[TODO: ...]` with the authors.

AI disclosure: ask the authors what AI was used on this manuscript and set `ai_disclosure` in
`submission.json`. Use `"grammar-only"` (fixed wording, no tool named) only when AI did nothing
beyond checking grammar, spelling, punctuation and style. If AI drafted or rewrote text, or made
figures, analysis or code, do not use it. If AI only improved language and readability, including
rewriting sentences, `"language-editing"` gives general wording with no product name (check that the
journal does not require the name). Otherwise record it as `{"tool": ..., "purpose": ...}`.

## 6. Learning loop (optional, local)

- Every repair above is logged as a (rejected, chosen) pair in
  `data/feedback_logs/training_pairs.jsonl`. Log your own edits too:
  `python cli.py collect-diff --repo <manuscript repo> --install-hook`.
- `python cli.py harvest all --batches 2` streams open-access papers (nothing stored on disk).
- `python cli.py daemon` runs idle-time stress tests, harvesting and incremental LoRA-DPO
  training of `Qwen/Qwen2.5-7B-Instruct` with rollback (`--once` for one cycle, `--stop` to end).
  Each cycle includes one verified section pair per canonical section plus a wrong-order pair;
  every pair is tagged with `section` and `section_count`, replay is stratified by section and
  a candidate adapter that regresses on any section is rolled back.
- `python cli.py train --retag` backfills section tags on pairs logged by older versions.

## Hard rules

Never alter numbers, citations, labels or equations. Never invent references, results, funding or
conflict statements. Never rotate tables to landscape. Never finish with a gate still BLOCKED.
