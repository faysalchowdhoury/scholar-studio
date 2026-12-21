# CLAUDE.md

Rules for Claude Code (and Antigravity or any other coding agent) in this repository and in any
manuscript project that uses it. Full workflow: [`SKILL.md`](SKILL.md).

## Non-negotiable gates

A manuscript, figure or table task is **not finished** until each applicable command below exits
with code 0. Run them from the repository root (`python cli.py ...`). Do not report success while
any gate prints `BLOCKED`.

| Task touches | Command | Passes when |
|---|---|---|
| Any diagram | `python cli.py render-fig spec.json --out <dir>` | critic PASS, aesthetic >= 95, zero overlaps/clips/crossings |
| Any results table | `python cli.py render-table results.csv --spec spec.json --width single\|double\|margin` | compiled width <= class width, no Overfull box |
| Any prose | `python cli.py humanize file.tex -o file.tex` | Stylometric Human-Likeness Score >= 90 |
| Any .tex / .docx | `python cli.py lint file.tex` (`--fix` for mechanical repairs) | no HIGH finding |
| Any section or the paper outline | `python cli.py lint-section main.tex --venue <ISSN or preset>` (`--section results` for one) | section count and order match the venue blueprint; no HIGH per-section finding |
| Any number or citation | `python cli.py guard main.tex --results results_frozen.json --bib refs.bib` | every metric traced, every `\cite` in the .bib |
| Before handing over | `python cli.py verify-build main.tex --preset <key or ISSN>` | zero Overfull `\hbox`, zero `??`, zero undefined cites |
| T-ITS / IEEEtran layout | `python check_ieee_layout.py .` (rules: [`docs/ieee-tits-layout.md`](docs/ieee-tits-layout.md); fix with `/fix-ieee-layout`) | no stacked floats, height caps and `[!tb]`/`[!t]` on every float; supersedes `[htbp]` (rule 4) for these venues |
| All at once | `python cli.py check main.tex --results ... --bib ... --preset ... --venue ...` | prints `ALL GATES PASS` |

## Rules

1. **Never change a fact.** Numbers, citation keys, labels, references and math are frozen.
   Every metric must come from `results_frozen.json`; freeze it with `python cli.py freeze` once
   experiments end. Never invent a reference or a result to satisfy a gate.
2. **Every float is introduced and discussed.** A sentence whose subject is the figure or table,
   followed by an analytical comparison. A bare `(Fig. 2)` is not an introduction.
3. **Captions are short.** Figures 15-35 words, tables 8-20 words, at most 2 sentences. Move
   commentary into the Results prose; `lint --fix` leaves it as a `% scholar-studio` comment
   next to the citing paragraph for you to integrate.
4. **No landscape, no overflow.** Tables use `tabularx` or `\resizebox{\columnwidth}{!}`,
   floats use `[htbp]` plus `\FloatBarrier`; widths are 3.5 in, 7.16 in or 6.5 in.
5. **Figures** come from `modern_architecture_renderer.py` (white background, Times New Roman,
   rounded hairline cards, muted colourblind-safe tones) and ship as SVG + PDF + JPG at 300-400 DPI.
6. **Submission**: `python cli.py package submission.json` writes the declarations. Fill every
   `[TODO: ...]` it emits with facts from the authors; never guess funding, conflicts or AI use.
7. Author block defaults live in `presets/authors.json`; place it below the title using the
   class's own macros (`render_skeleton` does this).
8. **Section architecture follows the venue.** Run `python cli.py harvest-sections <ISSN>` once
   per target journal; it caches the measured blueprint (core section count, order, word share)
   in `presets/journals/{issn}.json`. Then every section must pass its own check: abstract
   150-250 words with problem, method, quantitative result and impact; introduction with
   motivation, gap and a bulleted contribution list; related work organised by theme with a
   booktabs comparison table and a closing gap bridge (never author by author); methodology with
   consistent notation, a discussed architecture figure and implementation details; setup with
   datasets, baselines, hyperparameters and metrics; results with benchmarks, an ablation and
   narrative discussion of every float; discussion with mechanism, limitations and threats to
   validity; conclusion that synthesises (never copies the abstract) and names concrete future
   work. Fix the text; never weaken a check to pass it.

## Working on the code

- Layout: new modules are flat files in `src/` (one per gate); `src/scholar_humanize`,
  `src/scholar_viz` and `src/scholar_radar` are the merged upstream packages and are reused, not
  forked. `cli.py` -> `src/studio_cli.py`.
- Checks: `pip install -e .[dev]`, then `ruff check .` and `pytest`. Both must pass. Tests never
  use the network (`tests/conftest.py` blocks `urlopen` and redirects all data paths to tmp).
- Heavy dependencies (`torch`, `trl`, `peft`, `chromadb`) are optional extras imported lazily.
- Section taxonomy, splitters and blueprints live in `src/section_architecture.py`; the
  per-section checks in `src/manuscript_linter.py` (`SECTION_CHECKS`); the synthetic section
  generators in `src/section_stress.py`. Every DPO pair must carry `section` and
  `section_count` (`log_pair(..., section=..., section_count=...)`).
- `data/`, `outputs/` and `models/` are local and git-ignored. `state/` holds the small, curated
  upstream state (cadence profile, blocklist, viz cookbook, radar profile).
- Commit as `faysalchowdhoury` only; no co-author trailers.
