# scholar-studio

A self-training studio for academic writing and publication-grade visuals. It merges
[scholar-humanize](https://github.com/faysalchowdhoury/scholar-humanize) (stylometry and
fact preservation), [scholar-viz](https://github.com/faysalchowdhoury/scholar-viz) (figures,
TikZ, booktabs) and the crawler of
[scholar-radar](https://github.com/faysalchowdhoury/scholar-radar), and adds the gates a
manuscript needs before submission: an anti-AI stylometric score, a modern diagram renderer with
a geometry critic, caption and float-discussion checks, margin enforcement, evidence integrity,
a zero-warning build verifier and a submission package builder. It also learns the section
architecture of each target journal from open-access full texts and gates the manuscript section
by section. Every repair becomes a DPO preference pair, tagged with its paper section, for a
continual LoRA fine-tuning loop.

![Demo figure: architecture panel with tensor badges and an inline latency/accuracy chart](examples/demo/figures/pipeline.jpg)

## Quick start

```bash
git clone https://github.com/faysalchowdhoury/scholar-studio && cd scholar-studio
python -m venv .venv && . .venv/bin/activate       # Windows: .venv\Scripts\activate
pip install -e .[dev]
python setup_check.py                              # Python, packages, Times New Roman, LaTeX
python cli.py check examples/demo/main.tex --results examples/demo/results_frozen.json \
    --bib examples/demo/refs.bib --preset elsevier # -> ALL GATES PASS
```

`examples/demo/bad_main.tex` is the counterpart that fails almost every gate.

## Commands

| Command | Module | What it does |
|---|---|---|
| `humanize` | `stylometric_humanizer.py` | Splits stacked sentences, removes AI cliches (delve, pivotal, testament, underscore, tapestry, realm, foster, intricate, groundbreaking, ...), replaces em-dashes, swaps repeated verbs/adjectives in a 3-sentence window, then scores burstiness against 12/30/35/15/8% (<=10, 11-16, 17-24, 25-32, 33+ words). Blocks below 90/100. Any change to a number, citation, label or equation discards the rewrite. |
| `render-fig` | `modern_architecture_renderer.py`, `diagram_critic.py` | JSON spec -> SVG + PDF + JPG (300-400 DPI). White background, Times New Roman, `rx=8` cards, 0.75 pt hairlines, slate/teal/amber/coral/lavender tints, stage zones, tensor badges, operator nodes, orthogonal bus or Bezier routing, optional Panel B micro-chart. The critic checks the geometry sidecar exactly (overlaps, clipped labels, crossings, edges through cards, width fit) plus the raster, and refines up to 3 times until aesthetics >= 95. |
| `render-table` | `modern_table_styler.py` | booktabs + threeparttable + colortbl shading, grouped headers, bold best / underlined second, `\rule` mini-bars, `tabularx` at 3.5 / 7.16 / 6.5 in; compiles it to prove the width. Also writes a fixed-layout .docx table. |
| `lint` | `manuscript_linter.py` | Orphan floats, bare `(Fig. 2)` callouts, undiscussed floats; captions 15-35 words (figures) and 8-20 (tables), max 2 sentences; `[htbp]`, `\FloatBarrier`, width bounds, no landscape; .docx autofit, table width and floating images. `--fix` repairs the mechanical issues and moves (never deletes) caption commentary. |
| `harvest-sections` | `global_journal_harvester.py`, `section_architecture.py` | Crawls open-access full texts of a journal (Europe PMC JATS XML, Semantic Scholar S2ORC records from a local file or shard URL, OpenAlex best-OA PDFs), splits each into `abstract`, `introduction`, `related_work`, `methodology`, `experimental_setup`, `results`, `discussion`, `conclusion`, and caches a `section_blueprint` in `presets/journals/{issn}.json` (reused for 30 days unless `--refresh`). Real sections that pass the section gate become chosen sides of section pairs. |
| `lint-section` | `manuscript_linter.py` | Section-count and section-order gate against the venue blueprint (ISSN, preset or family), word share per section, then one structural check per section (see below). Works on .tex, .md and .docx; `--section` limits it to one section and `--text` lints a file that holds a single section. |
| `mine-norms` | `layout_ref_miner.py` | Measures references per article (OpenAlex) and words between floats (PMC open-access XML) for the watched journals into `state/norms/layout_refs.json`; the `layout-norms` workflow runs it daily. `lint` blocks stacked floats and flags thin bridges (`thin-bridge`); the full `lint-section` run flags a thin reference list (`reference-count`). |
| `guard`, `freeze` | `evidence_integrity_guard.py` | Every decimal/percentage must match `results_frozen.json` at its written precision; SHA-256 lock; every `\cite` must exist in the .bib (optional Crossref/arXiv check). |
| `verify-build` | `build_verifier.py` | pdflatex -> bibtex -> pdflatex x2, chktex; fails on Overfull `\hbox`, `??`, undefined citations, oversized floats; checks every page for margin crossings and image/text overlap; title/abstract/keyword (3-10) limits and package size < 40 MB. |
| `package` | `submission_package_builder.py` | CRediT, data and code availability (GitHub links), competing interests, funding, generative-AI disclosure, highlights (<= 85 chars, no abbreviations), 1328 x 531 graphical abstract, IEEE biographies, cover letter, zip. Missing facts become `[TODO]`s, never guesses. |
| `presets`, `profile-journal` | `journal_presets.py`, `global_journal_harvester.py` | Elsevier, IEEE, Nature/Scientific Reports, ACM, Springer, Wiley, ASCE presets and portrait skeletons with the author block under the title. `profile-journal <ISSN or name>` distils the top 50 recent high-impact papers of any journal (OpenAlex, Crossref, Semantic Scholar, DOAJ, Europe PMC full text) into `presets/journals/{issn}.json`. |
| `harvest` | `global_journal_harvester.py`, `visual_trend_harvester.py` | Streams random open-access papers across all fields in batches. Human paragraphs and concise captions become chosen sides of pairs; figure panel counts, chart types and table designs update `data/visual_trends.json` and the scholar-viz cookbook. `harvest own` learns from your public LaTeX on GitHub. Full texts live in memory or a temp dir deleted after each paper. |
| `collect-diff` | `structural_dpo_collector.py` | Turns your own git edits into pairs; `--install-hook` adds a post-commit hook. |
| `train` | `continuous_trainer.py` | Filters pairs with rule-based rewards (section pairs are re-scored by the section gate), keeps a hash-based held-out split, trains an incremental LoRA-DPO step on `Qwen/Qwen2.5-7B-Instruct` with 30% replay stratified by section, and rolls back if held-out preference accuracy (overall or for any section) or generated style scores regress. Updates the RAG store (ChromaDB if installed, JSONL otherwise) with one collection per category and one per section. `--retag` backfills section tags on old pairs. |
| `daemon` | `background_daemon.py`, `section_stress.py` | 24/7 loop: when the machine is idle it generates and repairs bloated captions, over-wide tables, orphan floats, crowded diagrams and AI-styled text, then runs one section stress cycle (below); harvests and refreshes the blueprints of `section_journals` periodically; trains when enough new pairs exist. |
| `check` | `studio_cli.py` | Runs humanize-score, lint, guard and verify-build together; `--venue` adds the section gate. |

## Section architecture

`harvest-sections` measures, per journal, which canonical sections appear in at least half of
the parsed papers, their median order, the core section count (median and p10-p90 range) and the
median word share of each section. With fewer than five parsed papers it falls back to a
publisher prior: `nature` (Abstract > Introduction > Results > Discussion > Methods, 5-6
sections), `ieee_elsevier` (Abstract > Introduction > Related Work > Methodology > Experimental
Setup > Results > Discussion > Conclusion, 6-8 sections) or `imrad`. A run on Scientific Reports
(ISSN 2045-2322, 12 JATS full texts, November 2026) measured the Nature order:

```json
"section_blueprint": {
  "order": ["abstract", "introduction", "results", "discussion", "methodology", "conclusion"],
  "core_section_count": {"median": 5, "p10": 4, "p90": 6, "target": [4, 6]},
  "order_family": "nature",
  "word_share": {"abstract": 0.0344, "introduction": 0.112, "results": 0.2934,
                 "discussion": 0.2375, "methodology": 0.2623, "conclusion": 0.0604},
  "word_share_range": {"results": [0.2128, 0.3705], "methodology": [0.2006, 0.3991]},
  "frequency": {"abstract": 1.0, "introduction": 1.0, "discussion": 0.917,
                "methodology": 0.75, "results": 0.667, "conclusion": 0.583,
                "related_work": 0.25},
  "n_papers": 12, "sources": {"jats": 12}, "source": "measured"
}
```

(`word_share_range` is shown for two sections only; the file lists every core section.)

`lint-section` blocks (HIGH) on:

| Section | Required |
|---|---|
| structure | core section count inside the venue range; no section out of venue order; no frequent venue section missing |
| `abstract` | 150-250 words; a problem, a method, a quantitative result (number plus result word) and an impact sentence |
| `introduction` | motivation, technical gap, a bulleted contribution list (`itemize`/`enumerate`, or `-` lines) |
| `related_work` | thematic taxonomy (two or more themed subsections or a grouping sentence); no chronological author-by-author chain; a booktabs comparison table without vertical rules and with a width bound; a closing gap bridge |
| `methodology` | one typesetting style per vector symbol and one meaning per defined symbol; a sentence that discusses the architecture or pipeline figure; implementation details |
| `experimental_setup` | datasets, baselines, hyperparameters, metrics (checked inside Methods when the venue has no Setup section) |
| `results` | benchmark comparison, ablation study, at least one figure/table citation, and a narrative (not parenthetical) discussion of every float placed or cited in Results |
| `discussion` | mechanistic interpretation, explicit limitations, threats to validity |
| `conclusion` | under 25% of its 6-word phrases shared with the abstract; future work (MEDIUM when it is generic) |

Every training pair in `data/feedback_logs/training_pairs.jsonl` carries `category`, `section`
(`abstract` ... `conclusion`), `section_count` and `section_source` (`explicit` or `inferred`).
The daemon's section stress cycle writes, per canonical section, a chosen version that passes
the gate and a rejected version with one fault: abstract without a number, introduction with
prose contributions, related work as a chronological author list, mixed vector notation, setup
without baselines, results without an ablation, discussion without limitations, a conclusion
that copies the abstract, plus a manuscript in the wrong section order for IEEE or Nature. A pair
is logged only when the gate confirms the fault, so the labels stay clean.

## Training requirements

The LoRA-DPO step needs a CUDA GPU (about 16 GB VRAM for 7B in 4-bit) and
`pip install -e .[train]`. Without them, `train` and the daemon still collect, audit and prepare
the dataset (`data/feedback_logs/dpo_dataset.jsonl`) and skip the optimisation step.
`pip install -e .[rag]` switches the exemplar store to ChromaDB.

Run the daemon permanently:

```powershell
# Windows (Task Scheduler, at log-on)
schtasks /create /tn scholar-studio /sc onlogon /tr "\"%CD%\.venv\Scripts\python.exe\" \"%CD%\cli.py\" daemon"
```

```bash
# Linux (systemd user service)
systemd-run --user --unit scholar-studio --working-directory="$PWD" .venv/bin/python cli.py daemon
```

Stop it with `python cli.py daemon --stop`. Settings go in `data/daemon_config.json`
(see `DEFAULT_CONFIG` in `src/background_daemon.py`). Set `OPENALEX_MAILTO` to use the OpenAlex
polite pool and `S2_API_KEY` for Semantic Scholar.

## Limits worth knowing

- The humanizer only makes edits that are safe without a language model. When the sentence-length
  distribution is off, it says which buckets to move and the writer (you or Claude) rewrites.
- Publisher presets follow 2026 author guidelines but individual journals override them; check
  the `guidelines` URL in each preset, or profile the exact journal by ISSN.
- The stress-test generators produce synthetic pairs (tagged `synthetic`). Real edits and
  harvested human text should dominate the training mix.
- The per-section checks are cue-based (regular expressions over the text), not a language
  model. They reliably catch a missing ablation or limitations paragraph, but they cannot judge
  whether a stated gap is real or a contribution is novel.
- Section blueprints are only as good as the parsed sample. JATS (Europe PMC) is exact; PDF
  heading detection is heuristic and many publisher PDF links return HTML, so PDF-only journals
  can fall back to the publisher prior. S2ORC shards need `S2_API_KEY` (or a local export).

## Bundled third-party skills

[`skills/`](skills/README.md) holds copies of two MIT-licensed manuscript-formatting skill sets by
other authors, with sources and commits listed there.

## Layout

```
cli.py, setup_check.py     entry points
src/*.py                   one module per gate (see table)
src/section_architecture.py section taxonomy, manuscript splitters, venue blueprints
src/section_stress.py      synthetic section stress tests for the daemon
src/scholar_humanize/      merged upstream package (stylometry, fact check, bib verify)
src/scholar_viz/           merged upstream package (plot recipes, TikZ, booktabs, cookbook)
src/scholar_radar/         merged upstream package (multi-source crawler)
state/{humanize,viz,radar} curated upstream state
presets/                   authors.json and journals/{issn}.json profiles
examples/demo/             manuscript that passes every gate + one that fails
tests/                     new tests + legacy suites of the three upstream repos
```

MIT licence.
