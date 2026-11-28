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
| Any number or citation | `python cli.py guard main.tex --results results_frozen.json --bib refs.bib` | every metric traced, every `\cite` in the .bib |
| Before handing over | `python cli.py verify-build main.tex --preset <key or ISSN>` | zero Overfull `\hbox`, zero `??`, zero undefined cites |
| All at once | `python cli.py check main.tex --results ... --bib ... --preset ...` | prints `ALL GATES PASS` |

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

## Working on the code

- Layout: new modules are flat files in `src/` (one per gate); `src/scholar_humanize`,
  `src/scholar_viz` and `src/scholar_radar` are the merged upstream packages and are reused, not
  forked. `cli.py` -> `src/studio_cli.py`.
- Checks: `pip install -e .[dev]`, then `ruff check .` and `pytest`. Both must pass. Tests never
  use the network (`tests/conftest.py` blocks `urlopen` and redirects all data paths to tmp).
- Heavy dependencies (`torch`, `trl`, `peft`, `chromadb`) are optional extras imported lazily.
- `data/`, `outputs/` and `models/` are local and git-ignored. `state/` holds the small, curated
  upstream state (cadence profile, blocklist, viz cookbook, radar profile).
- Commit as `faysalchowdhoury` only; no co-author trailers.
