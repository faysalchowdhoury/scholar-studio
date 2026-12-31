---
name: nature-manuscript-prep
description: Prepare, polish, check, and revise manuscripts for Nature Portfolio journals in health, aging, and behavior - the npj journals (npj Aging, npj Dementia, npj Mental Health Research, npj Digital Medicine, npj Health Systems, npj Women's Health, and other npj health titles), Nature Aging, Nature Human Behaviour, Nature Medicine, Nature Mental Health, Nature Health, Nature Communications, Communications Medicine, and Scientific Reports. Use for abstracts, plain language summaries, titles, word and display-item limits, trims, Nature reference and statistics style, table and layout checks, table formatting, data and code availability statements, reporting summaries, cover letters, mock reviews, reviewer responses, and moving a paper between these journals, even if the user just says "get this ready for npj Aging" or "submit to Nature Communications".
---

# Nature Portfolio Manuscript Prep

A toolkit for getting a manuscript ready for a Nature Portfolio journal in health, aging, and behavior, and for the revision stage. The user is the author: their science and their voice come first. This skill formats, checks, condenses, and drafts, and it shows every change so the author stays in control.

**What the journals share, and what they don't.** All of these journals follow the Nature Portfolio editorial policies and the same house conventions: format-free first submission, a short unreferenced abstract, Introduction > Results > Discussion > Methods with Methods at the end, numbered Nature-style references, no footnotes, required Data availability, Competing interests, and Author contributions statements, a statistics and reproducibility description, and LLM use documented in the Methods. What differs is the article types and limits (main text, abstract, display items, references), whether the Introduction carries a heading, and a few journal-specific extras (Communications Medicine's structured abstract and plain language summary). So check the shared rules once, then apply the journal's own limits.

## Step 1: Gather the inputs

Every run needs the manuscript (.docx, .pdf, or pasted text). Read it in full first. If it is a .docx, read it with tracked changes accepted (`pandoc file.docx -t plain --track-changes=accept --wrap=none`), since co-author edits are often still tracked.

Confirm, inferring what you can and asking only about what is missing:
1. **Journal** (see the journal reference below). For npj, which npj journal.
2. **Article type**: Article, Brief Communication, Analysis, Resource, Registered Report, Review, Perspective, Comment, Matters Arising.
3. **Design**: observational (cohort, cross-sectional, survey), trial, qualitative, mixed methods, computational or machine learning, review. It sets the reporting guideline and parts of the Reporting Summary.
4. **Stage**: first submission (format-free at all of these journals: the content must be complete, but layout and reference style can wait), revision, or accepted (journal format required).

Stage-specific inputs only when needed: reviewer comments (19), the decision letter and new target (20), author surnames (16, if the author chose double-anonymized review), an earlier paper by the author for voice matching (9, 11).

## Step 2: Show the menu

Present this menu so the author picks only what they need. Accept numbers, ranges, a stage name, or "everything". If the opening message already says what they want, skip the menu and do it.

**Preparing**
1. Journal requirements card for the chosen journal and article type
2. Abstract within the journal's limit and conventions (structured abstract for Communications Medicine)
3. Journal-specific extras: plain language summary (Communications Medicine), title within the word limit, Brief Communication conversion
4. Section order and completeness check (Introduction, Results, Discussion, Methods, end statements)

**Polishing**
6. Style check: Nature reference style, statistics reporting, units and numbers, UK spelling at Scientific Reports
6b. Page layout and heading check (footnotes, Introduction heading, page and line numbers, spacing, leftover tracked changes and comments)
6c. Format my tables: edit a copy of the file so its tables follow Nature Portfolio style, with text fixes as tracked changes (optional decimal alignment)
7. Consistency check: numbers across abstract, text, figure legends, and tables
8. Causal language check
9. Clarity edit in the author's voice

**Fitting the limits**
10. Word count and limits dashboard (main text, abstract, display items, references, Methods, figure legends, title)
11. Trim to fit, with every cut tracked
12. Move-to-Supplementary-Information suggestions

**Submitting**
13. Reporting standards check: statistics and reproducibility, Reporting Summary items, EQUATOR guideline (STROBE, CONSORT, PRISMA, TRIPOD+AI or CONSORT-AI for prediction models and AI, SRQR/COREQ)
14. Reference check (check only)
15. Title page and required statements (Data availability, Code availability, Competing interests, Author contributions, Acknowledgements and funding, ethics, LLM use)
16. Anonymization check (only if the author opts for double-anonymized review where offered)
17. Cover letter draft
18. Pre-submission mock review

**Revising**
19. Response-to-reviewers memo
20. Retarget to another journal in this list, or to a JAMA Network, GSA, or sociology journal (the transfer route between Nature Portfolio journals keeps the reviews)

Run multiple features in this order: requirements (1) and counts (10) first, then checks (4, 6-8, 6b, 13-16), table formatting (6c) only when the author asks, then writing and edits (2, 3, 9, 11, 12), then 17-18.

## Step 3: Get the current requirements

The journal notes below were compiled in December 2026. Each entry is marked **[verified]** (read from the journal's own nature.com page that month) or **[confirm]** (the journal's own page could not be read, so the entry relies on the shared npj template or on secondary sources). Before applying a number, fetch the journal's live Content Types page and Submission Guidelines page. If they differ, the live page wins; tell the author. Many nature.com pages redirect automated fetches to a sign-in page; if that happens, search for the page so the search snippet shows the rule, or ask the author to save the page as a PDF and attach it.

These limits are mostly **guidelines, not hard caps** (the npj journals say they "do not impose strict limits"; Scientific Reports calls its limits guidelines; Nature Communications says "ideally"). Report overages, but rank them: the Nature-branded journals (Nature Aging, Nature Human Behaviour, Nature Medicine, Nature Mental Health, Nature Health) enforce their limits at acceptance far more than the open-access journals do.

Tools (write each from the end of this file to the scratchpad before running; they need `lxml`, `pip install lxml --break-system-packages` if missing):

- **Word counter** `nature_count.py`. Main text = Introduction + Results + Discussion; abstract, Methods, references, figure legends, and end statements don't count.
  ```bash
  python nature_count.py manuscript.docx --text-limit 5000 --abstract-limit 150 --display-limit 10 --ref-limit 70 --title-max-words 15 --legend-max 350 [--methods-limit 3000] [--structured-abstract --pls-limit 120] [--code]
  ```
  It also flags references or subheadings in the abstract, a title with punctuation, figure legends over the limit, Methods placed before the Discussion, author-date references, Word footnotes, and missing Data availability, Competing interests, Author contributions (and, with `--code`, Code availability) statements. The journal table gives each journal's flags.
- **Table checker** `table_check.py --style nature` (P values keep the leading zero, commas in thousands, ± allowed when the legend says s.d. or s.e.m.).
- **Layout checker** `layout_check.py --journal <code>` (codes in the journal table).
- **Table formatter** `table_format.py --style nature -o <name>_tables.docx [--decimal-align]`, only when the author asks (feature 6c).

## Journal reference

### Author page URLs and codes

| Journal | Code | Content types / guidelines | Status |
|---|---|---|---|
| npj Aging | npj | https://www.nature.com/npjamd/content-types ; https://www.nature.com/npjamd/for-authors-and-referees/submission-guidelines | verified |
| npj Mental Health Research | npj | https://www.nature.com/npjmentalhealth/content-types ; https://www.nature.com/npjmentalhealth/for-authors-and-referees/submisions | verified |
| npj Digital Medicine | npj | https://www.nature.com/npjdigitalmed/content-types | verified |
| npj Dementia, npj Health Systems, npj Women's Health, npj Cardiovascular Health, npj Metabolic Health and Disease, npj Biological Timing and Sleep, npj Parkinson's Disease, npj Primary Care Respiratory Medicine | npj | each journal's /content-types page on nature.com | confirm (npj template) |
| Nature Aging | nataging | https://www.nature.com/nataging/content | verified |
| Nature Human Behaviour | nathumbehav | https://www.nature.com/nathumbehav/content | verified |
| Nature Medicine | natmed | https://www.nature.com/nm/content | verified |
| Nature Mental Health | natmentalhealth | https://www.nature.com/natmentalhealth/content | verified |
| Nature Health (launched January 2026) | nathealth | https://www.nature.com/naturehealth/content | verified |
| Nature Communications | ncomms | https://www.nature.com/ncomms/submit/article ; https://www.nature.com/documents/ncomms-manuscript-checklist.pdf | verified |
| Communications Medicine | commsmed | https://www.nature.com/commsmed/submit/content-types ; https://www.nature.com/documents/commsj-med-style-formatting-checklist-article.pdf | verified |
| Scientific Reports | srep | https://www.nature.com/srep/publish/guidelines | verified |

### Main research article at a glance

Main text excludes the abstract, Methods, references, and figure legends unless stated.

| Journal | Main text | Abstract | Display items | References | Title | Counter flags |
|---|---|---|---|---|---|---|
| npj journals [verified for npj Aging, npj Mental Health Research, npj Digital Medicine] | no strict limit ("write concisely") | ≤150, no subheadings | not stated | ~60, not strictly enforced | ≤15 words, no punctuation, idioms, or puns | `--abstract-limit 150 --ref-limit 60 --title-max-words 15 --legend-max 350` |
| Nature Aging [verified] | ≤4,500 | ≤150, unreferenced | ≤8 | confirm (Nature journals typically ~50) | confirm | `--text-limit 4500 --abstract-limit 150 --display-limit 8` |
| Nature Human Behaviour [verified] | ≤5,000 | ≤150, unreferenced | ≤8 | confirm | confirm | `--text-limit 5000 --abstract-limit 150 --display-limit 8` |
| Nature Medicine [verified] | ≤4,000 | ≤150, unreferenced | ≤6 | confirm (~60 in secondary guides) | confirm | `--text-limit 4000 --abstract-limit 150 --display-limit 6` |
| Nature Mental Health [verified] | ≤3,000 (excludes figure and table captions) | ≤150, unreferenced | ≤6 | ~50 | not stated | `--text-limit 3000 --abstract-limit 150 --display-limit 6 --ref-limit 50 --methods-limit 3000` |
| Nature Health [verified] | ≤4,000 | ≤150, unreferenced | ≤6 | ~60 | confirm | `--text-limit 4000 --abstract-limit 150 --display-limit 6 --ref-limit 60` |
| Nature Communications [verified] | ideally ≤5,000 | ≤200 on the Article page; ≤150 on the checklist (aim for ≤150) | ≤10, scaled to length | ~70 | ≤15 words, no punctuation | `--text-limit 5000 --abstract-limit 150 --display-limit 10 --ref-limit 70 --title-max-words 15 --methods-limit 3000 --legend-max 350` |
| Communications Medicine [verified] | <~5,000; Methods not limited and not counted | ≤250, structured: Background, Methods, Results, Conclusions; plus a plain language summary of ~120 | ≤10 (about 5 for ~2,500 words) | not stated | ≤15 words, one statement of the key finding | `--text-limit 5000 --abstract-limit 250 --structured-abstract --pls-limit 120 --display-limit 10 --title-max-words 15` |
| Scientific Reports [verified] | ~4,500 (about 11 typeset pages) | ≤200, no references, no heading | ≤8 (≤4 under 2,000 words) | ~60, not strict | ≤20 words | `--text-limit 4500 --abstract-limit 200 --display-limit 8 --ref-limit 60 --title-max-words 20 --legend-max 350 --methods-limit 1500` |

### Journal notes

**npj journals (shared template) [verified: npj Aging, npj Mental Health Research, npj Digital Medicine; confirm for the other npj titles].** Online-only, fully open access (APC). The npj content types pages say the series does "not impose strict limits on word count or page numbers" but asks authors to write concisely and follow the format for each type. **Article**: title ≤15 words, free of punctuation, idioms, and puns; title page with full author list, affiliations (institution, city, country), and corresponding author email; abstract ≤150 words, no subheadings; Introduction with no subheadings; Results with subheadings; **Discussion with no subheadings and no separate limitations or conclusions sections**; Methods with subheadings. **Brief Communication**: abstract ≤70 words; main text 1,000-1,500 words with no subheadings (excluding abstract, Methods, references, legends); ~20 references. **Review**: abstract ≤70; typically 3,000-4,000 words; ~60 references. **Perspective**: abstract ≤70; ≤3,000 words; ~70 references. **Comment**: abstract ≤70; 1,000-2,000 words; ≤25 references. **Matters Arising**: ≤1,200 words; ≤15 references, the original article cited first. Figure legends ≤350 words per figure on the content types pages (npj Aging's submission guidelines say 250, so follow the stricter number there). First submission is format-free (PDF or Word, figures inline or at the end; LaTeX at acceptance as compiled PDF). Submission guidelines (npj Aging): Methods subdivided by short bold headings, with subsections for statistics encouraged; **Data Availability** as its own section after Methods and before References; Code availability statement in Methods when custom code is central; Author contributions by initials; Acknowledgements with grant numbers; Competing interests required for all papers; tables at the end of the text document, with legends describing error analysis and ranges; figure legends with a title and a description of each panel, error bars defined; numbered Nature-style references; no footnotes; units with a single space, SI, thousands separated by commas. A Reporting Summary and Editorial Policy Checklist are encouraged at submission. LLM use is documented in Methods.

**Nature Aging [verified].** Article: main text ≤4,500 words; abstract ≤150, unreferenced; ≤8 display items; Introduction **without a heading**, then Results, Discussion, Online Methods. Brief Communication: abstract 3 sentences, ≤70 words; title ≤10 words (or 90 characters); main text 1,500 words **including** abstract, references, and legends, no headings; 2-3 display items. Resource: main text ≤4,500. Scope runs from the biology of aging to its impact on society, so population and social science papers fit if they offer a broad advance.

**Nature Human Behaviour [verified].** Article: main text ≤5,000 words; abstract ≤150, unreferenced; ≤8 display items; Introduction without heading, Results, Discussion, Methods. Also publishes Registered Reports (Stage 1 and Stage 2; check the journal's Registered Report guidelines) and Resources. References are numbered in the order main text, Methods, Data availability, tables, figure legends (secondary sources; confirm).

**Nature Medicine [verified].** Article: a complete new study in translational or clinical medicine; main text ≤4,000 words; abstract ≤150, unreferenced; ≤6 display items; Online Methods. Brief Communication: abstract ≤150; main text ≤2,000 words **including** abstract, references, and legends, no headings; ≤2 display items; Online Methods included.

**Nature Mental Health [verified].** Article (from short communications to full studies): main text ≤3,000 words excluding abstract, Methods, references, and figure and table captions; abstract ≤150, unreferenced; ≤6 display items (no schemes); Introduction without heading, then Results and Discussion (Conclusions optional); **Methods ≤3,000 words** with topical subheadings and **no figures or tables in Methods**; ~50 references. Analysis: main text ≤4,000; abstract 100-150; ≤8 display items. Reviews, Perspectives, and Comments are subscription-only (not open access).

**Nature Health [verified].** Launched January 2026; public, global, and population health, health policy and practice. Article: main text ≤4,000; abstract ≤150, unreferenced; ≤6 display items; Introduction (no heading), Results, Discussion, Methods; Results and Methods with topical subheadings, Discussion without; ~60 references. Brief Communication: abstract ≤150; main text ≤2,000 words including abstract, references, and legends, no headings. A natural home for population aging and health-policy papers.

**Nature Communications [verified].** One research format, the Article. Main text ideally ≤5,000 words; title ≤15 words (checklist: no punctuation); abstract with no references, ≤200 words on the Article page but ≤150 on the manuscript checklist, so aim for ≤150; up to 10 display items depending on length; references ~70, numbered in order of citation in text, then figure legends, table legends, and boxes; Methods typically ≤3,000 words (2019 submission guide). Section order on the checklist: Title, Abstract, Introduction, Results, Discussion, Methods, References, End Notes, Figure legends, Tables; abbreviations defined at first use; supplementary items cited as (Supplementary Fig. 1), (Supplementary Table 1). Format-free initial submission; open access with APC; no submission fee.

**Communications Medicine [verified].** Clinical, translational, and public health research; open access. Article: main text recommended <~5,000 words, **Methods not limited and not counted**; up to 10 display items (about 5 for ~2,500 words). Formatting is needed only at acceptance. **Title** ≤15 words, a single statement of the key findings. **Abstract** ≤250 words, accessible to non-specialists, with four headings: **Background** (context and rationale), **Methods** (how, including statistics), **Results** (starting "Here we show" or equivalent), **Conclusions**; no references, acronyms, or hyperbole. **Plain language summary** (mandatory) right after the abstract, headed "Plain language summary", ~120 words or fewer, simple language. The Introduction has a heading and ends with a brief summary of the main results; Results (or "Results and Discussion"); Discussion optional; Methods with a separate "Statistics and Reproducibility" section; then Data availability, Code availability, References, Acknowledgements (funding goes here; no separate funding section), Author contributions (each author's contributions listed), Competing interests ("The authors declare no competing interests" if none). Tables editable with a caption; bar and line graphs show all data points; one item per reference; no footnotes.

**Scientific Reports [verified].** One format, the Article; limits are guidelines. Main text ~4,500 words (about 11 typeset pages); title ≤20 words; abstract ≤200 words, no references, no heading, readable by any scientist; ≤8 display items (≤4 under 2,000 words); figure legends ≤350 words each; ~60 references; Methods ≤1,500 words recommended; no footnotes. Order: title page (corresponding author marked *), Introduction, Results (subheadings), Discussion (no subheadings), Methods (including the **Data Availability Statement**), References, Acknowledgements, Author Contributions (initials), Additional Information with the **Competing interests** statement (required even if none), figure legends, tables (≤1 page each, editable, with error analysis in the legend). Sections may be combined or reordered. Layout: single column, **unjustified**, page numbers in the footer, standard fonts, **UK English spelling**. Files: txt, doc, docx, or tex; first submission may be one combined file ≤3 MB.

## Style reference

### Nature reference style (all journals)
- Numbered in order of first citation: text, then tables, then figure legends (Nature Communications and Scientific Reports state this order). References cited only in Methods continue the numbering.
- In-text: superscript numbers (or numbers in square brackets in first submissions; both are fine before acceptance).
- List: all authors up to five; with six or more, the first author followed by et al. Journal names abbreviated and italic; volume bold; only the first word of the article title capitalized. Example: Smith, J. A., Lee, K. & Chen, Y. Neighbourhood walkability and cognitive decline. *J. Gerontol. B Psychol. Sci. Soc. Sci.* **79**, 1–10 (2024).
- One publication per reference; no footnotes anywhere; URLs for websites go in the text in parentheses (npj) rather than the reference list; only published, accepted, preprint, or data repository items.
- Convert author-date drafts from GSA, JAMA, or sociology journals with the reference manager (the Zotero and EndNote "Nature" style matches these journals closely).

### Statistics and numbers
- Include a statistics and reproducibility section (npj, Communications Medicine): for each test give the name, n (and what n is), whether one- or two-tailed, the alpha level, and **exact P values**; "significant" always comes with a P value; adjust for multiple comparisons.
- Summaries: n, a labeled center, and a labeled spread; say whether ± is s.d. or s.e.m.; define error bars in every legend; show data distributions (dot or box plots; individual points on bars).
- P values keep the leading zero in Nature style: P = 0.03, P < 0.001 (italic P).
- Units: a space between number and unit, SI units, commas for thousands (2,449), true minus sign (−).
- Spelling: UK English at Scientific Reports; Nature-branded journals copyedit to their house style.

### Causal language (all journals)
Observational designs (cohort, survey, registry, cross-sectional) support "associated with", not "affects", "reduces", or "leads to", unless the design identifies a causal effect (trial, natural experiment, instrumental variable, difference-in-differences with stated assumptions). Nature-branded abstracts favor a clear "Here we show" finding; keep it accurate to the design.

### Table formatting (Nature Portfolio)
- Editable Word or LaTeX tables, not images, at the end of the manuscript (npj, Scientific Reports), each with a numbered title and a legend that defines abbreviations, error measures, and ranges; ≤1 page each at Scientific Reports.
- Journals re-set tables in house style, so keep construction simple: horizontal rules only, no shading or colored text, one value per cell.
- P values with leading zeros, exact where possible; commas in thousands; true minus signs; consistent decimals within a column.
- Supplementary tables go in one Supplementary Information PDF, cited as Supplementary Table 1.

## How to do each feature

Principles that apply to all of them:
- **Never invent content.** Build abstracts, summaries, statements, cover letters, and responses only from the manuscript, the reviewer comments, or what the author says. Use marked placeholders like `[DATA REPOSITORY DOI NEEDED]` and list them at the end.
- **Keep the author's voice.** Note sentence length, hedging words, transitions, and preferred terms before editing. Delete before rewriting; reuse the author's own phrasing.
- **Show every change.** Edits come with a change log (original, revised, reason, words saved). Checks list location, a short quote, the issue, and a fix. The author decides.
- **Flag, don't fix, the science.** Mismatches between Methods and Results, missing statistics, or unstated limitations are questions for the author.
- **References are checked, not generated.** Point the author to their reference manager.
- **Say what's unverified.** For [confirm] journals and items, every requirements card and dashboard names what to confirm.

**1. Requirements card.** Fetch the live Content Types and Submission Guidelines pages. Give: journal, article type, main text limit and what counts, abstract (length, structure), title limit, display items, references, figure legends, section order and headings (Introduction heading or not), Methods rules, required statements, Reporting Summary, peer review model (single-anonymized by default; double-anonymized by author choice where offered; check the journal's peer review page), open access and APC, transfer options, anything new vs this file, verification status, date checked. Say plainly that the limits apply at acceptance and that first submission is format-free.

**2. Abstract.** One unreferenced paragraph unless the journal is Communications Medicine. For Nature-branded journals and Nature Communications: one or two sentences of background and rationale, the gap, then the main finding introduced with "Here we show" or an equivalent, then the key result with numbers if it helps, then why it matters; avoid acronyms and abbreviations where possible. For npj: same shape, ≤150 words. For Scientific Reports: a general introduction plus a non-technical summary of the main results, ≤200. For Communications Medicine: Background, Methods (including statistics), Results ("Here we show..."), Conclusions, ≤250 words, accessible to non-specialists. Every fact must appear in the main text. Count words.

**3. Journal-specific extras.** Plain language summary for Communications Medicine (~120 words or fewer, no jargon, explains what was studied, how, what was found, and why it matters to the public). Title within the limit and without punctuation where the journal says so (npj, Nature Communications); offer 3 options, from descriptive to finding-led (Communications Medicine wants the finding). Brief Communication conversion when the paper is short: abstract ≤70 (npj, Nature Aging) or ≤150 (Nature Medicine, Nature Health), no headings, merged text.

**4. Section order.** Check: title page; abstract (and plain language summary); Introduction (unheaded at Nature-branded journals at acceptance; headed at npj and Communications Medicine); Results with topical subheadings; Discussion without subheadings (npj: no separate limitations or conclusions sections, so fold limitations into the Discussion); Methods last with subheadings and a statistics section; Data availability; Code availability if relevant; References; Acknowledgements; Author contributions; Competing interests; figure legends; tables. Flag Methods placed before Results (common in drafts from other journals).

**6. Style check.** Apply the Nature reference style, statistics, and number rules from the style reference. Run the table checker with `--style nature`. Report as a table (location | quote | issue | fix), grouping repeated issues.

**6b. Page layout and heading check.** Run `layout_check.py --journal <code>`. Report must-fix items marked "journal requirement" (all journals: no Word footnotes; Nature-branded journals: no Introduction heading at acceptance; Scientific Reports: unjustified text and page numbers in the footer) and suggestions (page and line numbers help reviewers; double spacing is common but not required). Tell the author to resolve tracked changes and comments. Don't edit layout unless asked; if asked, edit a copy with the docx skill.

**6c. Format my tables.** Only when asked. (1) Run the table checker with `--style nature` and show the findings. (2) Suggest resolving tracked changes inside tables first. (3) Run `python table_format.py manuscript.docx --style nature -o <name>_tables.docx`, adding `--decimal-align` if the author wants decimal alignment and `--include-supplement` for supplementary tables. (4) It sets horizontal rules only, removes shading and colored text, repeats the header row, and makes tracked fixes to P values (adds the leading zero, .000 to <0.001), minus signs, and comma separators; it never changes values, decimals, wording, or order. (5) Re-run the checker on the output and list what remains by hand (table legends with abbreviations and error measures, exact P values in place of asterisks if the journal prefers, consistent decimals). (6) Deliver the .docx and the change log.

**7. Consistency check.** Fact table (N through the sample flow, key estimates with CIs or SEs, P values, years) checked across abstract, plain language summary, text, figure legends, tables, and supplement. Recompute percentages from counts.

**8. Causal language.** As in the style reference. Pay special attention to the abstract's "Here we show" sentence.

**9. Clarity edit.** Show a 3-5 bullet voice profile first. Edit for clarity and grammar only; give the edited text and a change log. Use UK spelling for Scientific Reports.

**10. Dashboard.** Run `nature_count.py` with the journal's flags from the table. Table: item | count | limit | status, per-section counts, figure legend lengths, and where cuts would hurt least. Remind the author that Methods don't count toward the main text at any of these journals, which is often the easiest place to move detail.

**11. Trim to fit.** Target the overage with a ~2% buffer. Move detailed methods from the Introduction and Results into Methods (not counted); cut literature that lists studies one by one; cut Results text that repeats tables; cut Discussion restatements of Results. For a .docx, deliver a copy with suggested cuts as Word comments (or tracked changes if asked).

**12. Move to Supplementary Information.** One combined Supplementary Information file (PDF preferred), items named Supplementary Fig. 1, Supplementary Table 1, Supplementary Note 1, cited in the text. Nature-branded journals also allow Extended Data figures and tables (up to 10, check the journal's limit) for material integral to the work.

**13. Reporting standards.** Check the statistics and reproducibility description (tests, n, exact P, multiple comparisons, software and versions), sample flow and exclusions, missing data, sensitivity analyses, ethics approval and consent, data and code availability, and the EQUATOR guideline for the design (STROBE, CONSORT, PRISMA, TRIPOD+AI or CONSORT-AI for prediction models and AI tools, SRQR/COREQ). List the Reporting Summary items the author will need to fill in.

**14. Reference check.** Check citations against the list (both directions), numbering in order of first citation (text, then tables, then legends), Nature style (≤5 authors then et al., abbreviated italic journal, bold volume, year in parentheses at the end), DOIs, duplicates, and compound references. Report problems; don't rewrite the list.

**15. Title page and statements.** Title page: title, full author list, affiliations (institution, city, country), corresponding author email (marked * at Scientific Reports). Draft missing statements from the manuscript with placeholders: Data availability (where the data are, access conditions, accession numbers or DOIs; for restricted survey data such as HRS, state how others can apply), Code availability (repository and DOI) when custom code is central, Competing interests (required even if none), Author contributions by initials (Communications Medicine: each author's contributions listed), Acknowledgements with funding and grant numbers, ethics approval and consent in Methods, and an LLM-use description in Methods if an LLM did more than copy editing.

**16. Anonymization check.** Only if the author chose double-anonymized review (offered at Nature-branded journals and some Communications journals; check the journal's peer review page). Run `nature_count.py --authors` and `layout_check.py --blinded`, and check self-citations, acknowledgments, ethics board names, and file properties.

**17. Cover letter.** Explain the advance and why it fits this journal's readership; state related manuscripts under consideration elsewhere (required); suggested and excluded reviewers if wanted; prior transfers or discussions with editors. Keep to one page.

**18. Mock review.** If the gerontology-paper-review skill is available and the paper is on aging, life course, or health, load it with the target journal in mind. Otherwise: summary, significance for the journal's broad readership (the main bar at Nature-branded journals), rigor and reproducibility, statistics, alternative explanations, major and minor comments, top 3 fixes.

**19. Response to reviewers.** Number and quote each comment; respond in the author's voice with the change and its location; [DESCRIBE CHANGE] and [AUTHOR TO CONFIRM] placeholders. Nature Portfolio journals increasingly publish the peer review file (transparent peer review), so keep the tone professional. Rerun the dashboard on the revised file.

**20. Retarget.** Use the automated transfer link when an editor offers it (Nature-branded journal → Nature Communications, Communications Medicine, npj, or Scientific Reports keeps the reviews). List every difference: limits and what counts, abstract (structured at Communications Medicine), plain language summary, title limit, Introduction heading, display items, statements. From a JAMA, GSA, or sociology journal: convert to numbered Nature references, move Methods after the Discussion, merge limitations into the Discussion (npj), drop footnotes, and reframe the opening for a broad readership. Draft a new cover letter.

## Output
- Checks and the dashboard: a short report grouped as must fix, should fix, optional, with a one-line verdict at the top.
- New text: ready to paste, with word counts and placeholders.
- Edits: revised text and change log; for a .docx, an edited copy with comments or tracked changes.
- End with open items: placeholders, author decisions, and anything marked [confirm].

Springer Nature's AI policy: LLMs can't be authors; LLM use is documented in the Methods (or a suitable alternative section); AI-assisted copy editing for readability, grammar, and style need not be declared; generative AI images are not accepted. When this skill writes or edits text beyond copy editing (features 2, 3, 11, 17, 19), remind the author once per session to document that use as the journal requires.

## Word counter

Write this to the scratchpad as `nature_count.py` before running it. Pass the journal's flags from the journal table.

```python
#!/usr/bin/env python3
"""Word count, limits, and compliance scan for Nature Portfolio manuscripts
(npj journals, Nature-branded journals, Nature Communications, Communications Medicine,
Scientific Reports).

Usage:
  python nature_count.py manuscript.docx --text-limit 5000 --abstract-limit 150 \
      [--display-limit 10] [--ref-limit 70] [--title-max-words 15] [--legend-max 350] \
      [--methods-limit 3000] [--structured-abstract] [--pls-limit 120] [--json]

Main text = Introduction + Results + Discussion (+ Conclusions), the Nature definition.
Abstract, Methods, references, figure legends, and end statements are not counted.
Reads .docx with tracked changes ACCEPTED (insertions counted, deletions ignored),
or .md/.txt. Also checks: title length, references or subheadings in the abstract,
plain language summary length (Communications Medicine), each figure legend's length,
Methods placement and length, numbered vs author-date references, Word footnotes
(Nature journals don't use footnotes), and the required end statements.
Section detection relies on standard headings; check the "sections found" line.
"""
import argparse
import json
import re
import sys
import zipfile
from pathlib import Path

W = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"

HEADINGS = [
    ("keywords", r"key\s*words?"),
    ("statement", r"(research\s+)?highlights|relevance\s+statement|plain\s+language\s+summary"),
    ("abstract", r"(structured\s+)?abstract"),
    ("introduction", r"(introduction|background|theoretical\s+background|literature\s+review|theory(\s+and\s+hypotheses)?|prior\s+research)"),
    ("methods", r"((online\s+)?methods?|statistics\s+and\s+reproducibility|data|data\s+and\s+methods?|data,\s+measures,?\s+and\s+methods?|measures|analytic\s+(strategy|approach)|research\s+design\s+and\s+methods|materials\s+and\s+methods|design\s+and\s+methods|the\s+present\s+study)"),
    ("results", r"(results?|findings)"),
    ("discussion", r"(discussion|discussion\s+and\s+(implications|conclusions?)|general\s+discussion|conclusion\s+and\s+discussion)"),
    ("implications", r"(implications|policy\s+implications|practice\s+implications|implications\s+for\s+(policy|practice|research)(\s+and\s+(policy|practice|research))?)"),
    ("limitations", r"(strengths\s+and\s+)?limitations?"),
    ("conclusions", r"conclusions?"),
    ("backmatter", r"(funding|conflicts?\s+of\s+interest|competing\s+(financial\s+)?interests?|data\s+availability(\s+statement)?|"
                   r"code\s+availability(\s+statement)?|acknowledge?ments?|author\s+notes|author\s+contributions?(\s+statement)?|"
                   r"article\s+information|declarations?|ethics(\s+statement)?|additional\s+information|reporting\s+summary|"
                   r"inclusion\s+(and|&)\s+ethics)"),
    ("notes", r"(notes|endnotes|footnotes)"),
    ("references", r"(references|bibliography|literature\s+cited|works\s+cited)"),
    ("appendix", r"(appendix(\s+[a-z0-9]+)?(\s*[.:].*)?|appendices)"),
    ("legends", r"(figure\s+legends?|figures?|figure\s+captions?|table\s+titles\s+and\s+figure\s+captions|figure\s+titles?(\s+and\s+legends)?)"),
    ("tables", r"tables?(\s*/\s*figures)?"),
    ("supplement", r"(supplement(ary|al)?(\s+(material|materials|online\s+content|appendix))?(\s*\d+)?|online\s+supplement|online\s+appendix)"),
]
MAIN = ["introduction", "results", "discussion", "implications", "limitations", "conclusions"]
END_STATEMENTS = [("Data availability", r"data\s+availability"), ("Competing interests", r"competing\s+(financial\s+)?interests?|conflicts?\s+of\s+interest"),
                  ("Author contributions", r"author\s+contributions?")]
ABS_SUB = ["background and objectives", "research design and methods", "results", "discussion and implications",
           "objectives", "objective", "methods", "discussion", "background", "conclusions", "conclusion"]
TABLE_WORDS = [0]
LEGENDS = []  # one list of paragraphs per figure legend
PARTS = ("text", "abstract", "notes", "refs", "appendix", "tables")


def words(t):
    return len(t.split())


def norm(t):
    return re.sub(r"\s+", " ", t.replace("\u00a0", " ")).strip()


def classify(line):
    t = norm(line).strip("#*_ ").rstrip(":").strip()
    if not t or len(t) > 90:
        return None, t
    for name, pat in HEADINGS:
        if re.fullmatch(pat, t, flags=re.IGNORECASE):
            return name, t
    return None, t


def para_text(p):
    out = []
    for el in p.iter():
        if el.tag == W + "t":
            # skip text inside moved-from or deleted containers
            anc = el.getparent()
            bad = False
            while anc is not None and anc is not p:
                if anc.tag in (W + "del", W + "moveFrom"):
                    bad = True
                    break
                anc = anc.getparent()
            if not bad and el.text:
                out.append(el.text)
        elif el.tag in (W + "tab",):
            out.append(" ")
    return "".join(out)


def read_docx(path):
    from lxml import etree
    with zipfile.ZipFile(path) as z:
        root = etree.fromstring(z.read("word/document.xml"))
    body = root.find(W + "body")
    items = []  # ("p", text) or ("tbl", n_words)

    def walk(node):
        for ch in node:
            if ch.tag == W + "p":
                items.append(("p", para_text(ch)))
            elif ch.tag == W + "tbl":
                items.append(("tbl", sum(words(para_text(p)) for p in ch.iter(W + "p"))))
            elif ch.tag == W + "sdt":
                c = ch.find(W + "sdtContent")
                if c is not None:
                    walk(c)
    walk(body)
    return items


def read_text(path):
    items, in_tbl = [], False
    for line in Path(path).read_text(encoding="utf-8", errors="replace").splitlines():
        if line.strip().startswith("|"):
            if not in_tbl:
                items.append(("tbl", 0))
            in_tbl = True
            continue
        in_tbl = False
        items.append(("p", line))
    return items


def by_len(section):
    return len(section[1])


def split(items):
    title, sections, cur = None, [["front", []]], "front"
    abs_seen, n_tbl_main = set(), 0
    for kind, val in items:
        if kind == "tbl":
            if cur not in ("supplement",):
                n_tbl_main += 1
                TABLE_WORDS[0] += val
            if cur == "references":
                cur = "displays"
                sections.append(["displays", []])
            continue
        text = norm(val)
        if not text:
            continue
        name, clean = classify(text)
        low = clean.lower()
        if title is None and name is None and cur == "front":
            title = clean
            continue
        # inline "Keywords: a; b; c" line: record it, then the next lines belong to no section
        # until a real heading appears (keeps them out of the abstract count)
        if re.match(r"^key\s*words?\s*:", low):
            sections.append(["keywords", [re.sub(r"^key\s*words?\s*:\s*", "", text, flags=re.I)]])
            cur = "between"
            sections.append(["between", []])
            continue
        if re.match(r"^((research )?highlights|relevance statement)\s*:", low):
            sections.append(["statement", [re.sub(r"^[^:]+:\s*", "", text)]])
            cur = "statement"
            continue
        # abstract subheadings stay inside the abstract the first time they appear
        if cur == "abstract" and low in ABS_SUB and low not in abs_seen and name not in ("keywords", "statement", "introduction"):
            abs_seen.add(low)
            continue
        if cur == "abstract" and re.match(r"^[A-Za-z][A-Za-z ,()]{0,45}:\s", text):
            sections[-1][1].append(re.sub(r"^[^:]+:\s*", "", text))
            continue
        # captions or supplement items end the reference list
        if cur == "references" and re.match(r"^(e?table|e?figure|fig\.|supplementary (table|figure))\s*\d", low):
            cur = "displays"
            sections.append(["displays", []])
        if re.match(r"^(fig\.?|figure)\s*\d+\s*[.:|\u2014\u2013-]", low) and cur not in ("supplement",):
            LEGENDS.append([text])
            if cur not in ("legends", "displays"):
                cur = "displays"
                sections.append(["displays", []])
            sections[-1][1].append(text)
            continue
        if cur in ("legends", "displays") and LEGENDS and not name and not re.match(r"^(e?table)\s*\d", low):
            LEGENDS[-1].append(text)
        if name:
            cur = name
            sections.append([name, []])
            continue
        if cur == "keywords":
            # a Keywords heading holds one line of keywords; anything after it is unsectioned
            if by_len(sections[-1]) >= 1:
                cur = "between"
                sections.append(["between", []])
        sections[-1][1].append(text)
    # No Introduction heading (common in drafts): treat long paragraphs before Methods
    # that sit outside the abstract and keywords as the Introduction.
    names = [n for n, _ in sections]
    if "introduction" not in names and "methods" in names:
        mi = names.index("methods")
        for i in range(mi):
            n, lines = sections[i]
            if n in ("front", "between"):
                move = [l for l in lines if words(l) >= 40]
                if move:
                    sections[i] = [n, [l for l in lines if words(l) < 40]]
                    sections.insert(i + 1, ["introduction", move])
                    break
    return title, sections, n_tbl_main


def word_notes(path):
    """Words in Word's own footnotes and endnotes (not separators)."""
    if Path(path).suffix.lower() != ".docx":
        return 0, 0
    from lxml import etree
    n_notes, n_words = 0, 0
    with zipfile.ZipFile(path) as z:
        for part in ("word/footnotes.xml", "word/endnotes.xml"):
            if part not in z.namelist():
                continue
            root = etree.fromstring(z.read(part))
            for f in root:
                if f.get(W + "type") in ("separator", "continuationSeparator", "continuationNotice"):
                    continue
                n_notes += 1
                n_words += words(" ".join(para_text(p) for p in f.iter(W + "p")))
    return n_notes, n_words


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("path")
    ap.add_argument("--text-limit", type=int, help="main text (Introduction to Discussion)")
    ap.add_argument("--abstract-limit", type=int)
    ap.add_argument("--structured-abstract", action="store_true", help="Communications Medicine: Background/Methods/Results/Conclusions")
    ap.add_argument("--pls-limit", type=int, help="plain language summary (Communications Medicine: about 120)")
    ap.add_argument("--display-limit", type=int)
    ap.add_argument("--ref-limit", type=int)
    ap.add_argument("--title-max-words", type=int)
    ap.add_argument("--legend-max", type=int, help="words per figure legend (Scientific Reports, npj: 350)")
    ap.add_argument("--methods-limit", type=int, help="Methods words (Scientific Reports recommends 1,500; Nature Mental Health 3,000)")
    ap.add_argument("--code", action="store_true", help="custom code is central to the claims: require a Code availability statement")
    ap.add_argument("--authors", default="", help="semicolon-separated surnames to flag (double-anonymized submission)")
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args()

    p = Path(a.path)
    if not p.exists():
        sys.exit(f"File not found: {p}")
    if p.suffix.lower() == ".docx":
        items = read_docx(p)
    elif p.suffix.lower() in (".md", ".txt"):
        items = read_text(p)
    else:
        sys.exit("Use .docx, .md, or .txt (extract PDFs with pdftotext first).")

    title, sections, n_tbl = split(items)
    by = {}
    for n, lines in sections:
        by.setdefault(n, []).extend(lines)
    sw = {n: sum(words(l) for l in ls) for n, ls in by.items()}
    main_w = sum(sw.get(s, 0) for s in MAIN)
    abs_lines = by.get("abstract", [])
    abs_w = sw.get("abstract", 0)
    pls = [l for n, ls in sections if n == "statement" for l in ls]
    pls_w = sum(words(l) for l in pls)
    meth_w = sw.get("methods", 0)
    raw_refs = [l for l in by.get("references", []) if l.strip()]
    numbered = [l for l in raw_refs if re.match(r"^\s*\[?\d{1,3}[.)\]]?\s+\S", l)]
    yearish = [l for l in raw_refs if re.search(r"(\((19|20)\d\d[a-z]?\)|\b(19|20)\d\d[a-z]?\.)", l)]
    ref_lines = numbered if numbered else raw_refs
    n_refs = len(ref_lines)

    all_text = "\n".join(norm(v) for k, v in items if k == "p")
    pre_supp = re.split(r"\nSupplementary (Information|Material)", all_text)[0]
    cap_tables = set(re.findall(r"^Table\s+(\d+)\b", pre_supp, flags=re.M | re.I))
    figs = set(re.findall(r"^(?:Figure|Fig\.?)\s*(\d+)\b", pre_supp, flags=re.M | re.I))
    n_t = max(len(cap_tables), n_tbl)
    n_f = len(figs)

    def st(c, lim):
        return "-" if lim is None else ("OK" if c <= lim else f"OVER by {c - lim}")

    rows = [("Main text (Intro to Discussion)", main_w, a.text_limit), ("Abstract", abs_w, a.abstract_limit),
            ("Display items (tables + figures)", n_t + n_f, a.display_limit), ("References", n_refs, a.ref_limit),
            ("Methods", meth_w, a.methods_limit), ("Title (words)", words(title or ""), a.title_max_words)]
    if a.pls_limit or pls:
        rows.append(("Plain language summary", pls_w, a.pls_limit))

    warn = []
    miss = [s for s in ["results", "discussion", "methods"] if s not in by]
    if miss:
        warn.append("Sections not detected: " + ", ".join(miss) + " (check headings; Nature journals use Results, Discussion, Methods)")
    if "abstract" not in by:
        warn.append("No Abstract heading found.")
    if title and re.search(r"[:;?!]", title):
        warn.append("The title has punctuation (colon, semicolon, or question mark); npj journals and Nature Communications ask for titles without punctuation.")
    abs_txt = " ".join(abs_lines)
    if re.search(r"\[\d+(?:[,\u2013-]\d+)*\]|\(\w[^()]*,? (19|20)\d\d\)", abs_txt):
        warn.append("The abstract appears to cite references; Nature Portfolio abstracts are unreferenced.")
    if not a.structured_abstract and re.search(r"\b(Background|Objectives?|Methods|Results|Conclusions?)\s*:", abs_txt):
        warn.append("The abstract has subheadings; npj, Nature-branded journals, Nature Communications, and Scientific Reports want one unstructured paragraph.")
    if a.structured_abstract:
        have = [h for h in ("Background", "Methods", "Results", "Conclusions") if re.search(r"\b" + h + r"\b", " ".join(abs_lines) + " " + all_text[:4000])]
        if len(have) < 4:
            warn.append("Communications Medicine wants abstract headings Background, Methods, Results, Conclusions; found: " + (", ".join(have) or "none") + ".")
        if not pls:
            warn.append("No 'Plain language summary' found (Communications Medicine requires one right after the abstract).")
    if a.legend_max:
        for lg in LEGENDS:
            n = sum(words(x) for x in lg)
            if n > a.legend_max:
                warn.append(f"Figure legend \"{lg[0][:40]}...\" is {n} words; limit {a.legend_max}.")
    # Methods should follow the Discussion
    order = [n for n, _ in sections]
    if "methods" in order and "discussion" in order and order.index("methods") < order.index("discussion"):
        warn.append("Methods comes before the Discussion. Nature Portfolio research papers put Methods after the Discussion (Scientific Reports allows reordering).")
    if raw_refs and not numbered and yearish:
        warn.append(f"References look author-date ({len(yearish)} entries). Nature Portfolio uses numbered references in order of citation.")
    wn_count, wn_words = word_notes(p)
    if wn_count:
        warn.append(f"{wn_count} Word footnote/endnote(s) found. Nature Portfolio journals don't use footnotes; move the content into the text or Methods.")
    need = END_STATEMENTS + ([("Code availability", r"code\s+availability")] if a.code else [])
    for lab, pat in need:
        if not re.search(r"(^|\n)\s*(" + pat + r")\b", all_text, flags=re.I | re.M):
            warn.append(f"No '{lab}' statement found.")
    for name in [n.strip() for n in a.authors.split(";") if n.strip()]:
        c = len(re.findall(r"\b" + re.escape(name) + r"\b", all_text))
        if c:
            warn.append(f"Author name '{name}' appears {c} time(s) (matters only if you chose double-anonymized review).")
    if sw.get("front", 0) > 0:
        warn.append(f"{sw['front']} words before the first heading treated as title page (not counted).")

    res = {"title": title, "rows": [{"item": r[0], "count": r[1], "limit": r[2], "status": st(r[1], r[2])} for r in rows],
           "tables": n_t, "figures": n_f, "legend_words": [sum(words(x) for x in lg) for lg in LEGENDS],
           "by_section": {s: sw[s] for s in MAIN if s in sw}, "methods": meth_w,
           "sections_found": [n for n, _ in sections if n not in ("front",)], "warnings": warn}
    if a.json:
        print(json.dumps(res, indent=2))
        return
    print(f"Title: {title}\n")
    print(f"{'Item':40} {'Count':>7} {'Limit':>7}  Status")
    print("-" * 70)
    for r in res["rows"]:
        print(f"{r['item']:40} {r['count']:>7} {('-' if r['limit'] is None else r['limit']):>7}  {r['status']}")
    print(f"  (tables: {n_t}, figures: {n_f}; figure legends: {', '.join(map(str, res['legend_words'])) or 'none found'} words)\n")
    print("Main text by section:")
    for s_, w in res["by_section"].items():
        print(f"  {s_:13} {w:>6}  ({100 * w / main_w if main_w else 0:4.1f}%)")
    seen = []
    for n in res["sections_found"]:
        if not seen or seen[-1] != n:
            seen.append(n)
    print("\nSections found: " + " > ".join(seen))
    if warn:
        print("\nWarnings:")
        for w in warn:
            print("  - " + w)


if __name__ == "__main__":
    main()
```

## Table checker

Write this to the scratchpad as `table_check.py` before running it. Use `--style nature`.

```python
#!/usr/bin/env python3
"""Table formatting checker for journal manuscripts (.docx).

Usage:
    python table_check.py manuscript.docx --style ama   # JAMA Network, JGA (AMA 11)
    python table_check.py manuscript.docx --style apa   # JGB, The Gerontologist, Innovation in Aging, PPAR (APA 7)
    python table_check.py manuscript.docx --style ama --allow-asterisks   # JGA (AMA; asterisk P notes allowed)

Checks every Word table before the Supplement (add --include-supplement to check
eTables too) and reports, per table:
  - construction: vertical lines, cell shading, colored text, tabs/multiple spaces or
    line breaks used to align values inside cells, empty cells, tables pasted as images
  - numbers: mixed decimal places within a column, hyphens used as minus signs,
    "±" instead of mean (SD), percentages with decimals when the group n is < 100 (AMA)
  - P values: leading zeros, "P = .000", "P < 0.05" style thresholds, uppercase/lowercase
  - notes: symbol footnote markers (*, †, ‡) where letters are required, missing "Note." (APA)
  - titles: missing or long titles (AMA: 10-15 words)
Reads tracked changes as accepted. Findings are suggestions to review, not automatic fixes.
"""
import argparse
import re
import sys
import zipfile
from collections import defaultdict
from pathlib import Path

# A table title: "Table 1", "Table 1.", "Table 1: ...", or "Table 1 Sample ..." (not "Table 1 shows ...")
# A number, a number with a parenthetical (mean (SD)), or a lone SE in parentheses: (0.03)
NUMERIC_CELL_RE = r'''(?:[−\-<>]?\s*(?=[\d., ]*\d)(?:\d[\d, ]*)?(?:\.\d+)?\*{0,3}(?:\s*[\(\[].*[\)\]])?|[\(\[]\s*[−\-]?(?=[\d.,]*\d)(?:\d[\d,]*)?(?:\.\d+)?\s*[\)\]]\*{0,3})\s*'''
CAPTION_RE = r'''^(?i:e?table)\s*[A-Z]?\d+(?:\s*$|\s*[.:|—–-]|\s+(?=[A-Z(“"']))'''

W = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"
NUM = re.compile(r"(?<![\w.])[−\-]?\d+(?:,\d{3})*(?:\.(\d+))?")
PVAL_COL = re.compile(r"^\s*\*?p\*?\s*(value)?", re.I)


def text_of(node):
    out = []
    for el in node.iter(W + "t", W + "tab", W + "br"):
        anc, bad = el.getparent(), False
        while anc is not None and anc is not node:
            if anc.tag in (W + "del", W + "moveFrom"):
                bad = True
                break
            anc = anc.getparent()
        if bad:
            continue
        if el.tag == W + "tab":
            out.append("\t")
        elif el.tag == W + "br":
            out.append("\n")
        else:
            out.append(el.text or "")
    return "".join(out)


def border_on(el):
    if el is None:
        return False
    v = el.get(W + "val")
    return v not in (None, "nil", "none")


def style_borders(styles_root, style_id):
    """Return the set of borders ('left','right','insideV') switched on by a table style."""
    on = set()
    if styles_root is None or not style_id:
        return on
    seen = set()
    while style_id and style_id not in seen:
        seen.add(style_id)
        st = styles_root.find(f"{W}style[@{W}styleId='{style_id}']")
        if st is None:
            break
        b = st.find(f"{W}tblPr/{W}tblBorders")
        if b is not None:
            for side in ("left", "right", "insideV", "start", "end"):
                if border_on(b.find(W + side)):
                    on.add(side)
        based = st.find(W + "basedOn")
        style_id = based.get(W + "val") if based is not None else None
    return on


def has_decimal_tab(tc):
    for t in tc.iter(W + "tab"):
        if t.getparent().tag == W + "tabs" and t.get(W + "val") == "decimal":
            return True
    return False


def check_table(idx, tbl, title, styles_root, style, allow_asterisks=False, decimal_align=False):
    issues = defaultdict(list)
    tblpr = tbl.find(W + "tblPr")
    # --- vertical lines
    vert = set()
    sid = tblpr.find(W + "tblStyle").get(W + "val") if tblpr is not None and tblpr.find(W + "tblStyle") is not None else None
    vert |= style_borders(styles_root, sid)
    tb = tblpr.find(W + "tblBorders") if tblpr is not None else None
    if tb is not None:
        for side in ("left", "right", "insideV", "start", "end"):
            el = tb.find(W + side)
            if el is not None:
                (vert.add if border_on(el) else vert.discard)(side)
    cell_vert = 0
    shaded = 0
    colored = 0
    for tc in tbl.iter(W + "tc"):
        tcb = tc.find(f"{W}tcPr/{W}tcBorders")
        if tcb is not None and any(border_on(tcb.find(W + s)) for s in ("left", "right", "start", "end")):
            cell_vert += 1
        shd = tc.find(f"{W}tcPr/{W}shd")
        if shd is not None and (shd.get(W + "fill") or "auto").upper() not in ("AUTO", "FFFFFF", ""):
            shaded += 1
        for c in tc.iter(W + "color"):
            if (c.get(W + "val") or "auto").upper() not in ("AUTO", "000000"):
                colored += 1
                break
    if vert or cell_vert:
        issues["Construction"].append("Vertical lines found (table style or cell borders). " + ("Nature Portfolio re-sets tables in house style with horizontal rules only; remove vertical lines so the editable table matches." if style == "nature" else "Neither AMA/JAMA nor APA/GSA journals use vertical rules; keep only horizontal lines."))
    if shaded:
        issues["Construction"].append(f"{shaded} shaded cell(s). Remove shading (" + ("Nature Portfolio re-sets tables in house style)." if style == "nature" else "GSA journals ban shading; JAMA re-creates tables in house style).") )
    if colored:
        issues["Construction"].append(f"{colored} cell(s) with colored text. Use black text only.")

    # --- grid of cell texts
    rows = []
    for tr in tbl.iter(W + "tr"):
        row = []
        for tc in tr.findall(W + "tc"):
            row.append(text_of(tc))
        rows.append(row)
    if not rows:
        return issues
    n_cols = max(len(r) for r in rows)

    tab_cells = [c for r in rows for c in r if "\t" in c or re.search(r"\S {3,}\S", c)]
    if tab_cells:
        issues["Construction"].append(f"{len(tab_cells)} cell(s) use tabs or runs of spaces to position text (e.g., \"{tab_cells[0].strip()[:40]}\"). Put each value in its own cell; use cell alignment or an indent instead.")
    br_cells = [c for r in rows for c in r if "\n" in c.strip()]
    if br_cells:
        issues["Construction"].append(f"{len(br_cells)} cell(s) stack several values with line breaks (e.g., \"{br_cells[0].strip()[:40].replace(chr(10), ' / ')}\"). Use one row per value so data stay in separate cells.")
    header0 = [c.strip() for c in rows[0]]
    pcols0 = {j for j, h in enumerate(header0) if PVAL_COL.match(h)}
    empty = 0
    p_spans = 0
    for r in rows[1:]:
        data = [(j, c) for j, c in enumerate(r) if j > 0]
        filled = [j for j, c in data if c.strip()]
        if not filled:
            continue  # section/category row with no data
        if all(j in pcols0 for j in filled):
            continue  # category row that carries only the overall P value
        for j, c in data:
            if not c.strip():
                if j in pcols0:
                    p_spans += 1
                else:
                    empty += 1
    if p_spans and style == "ama":
        issues["Construction"].append(f"{p_spans} empty P value cell(s) under category rows. JAMA: when a value applies to several rows (e.g., an overall P value), merge the cells vertically or place the P value on the category row only.")
    if empty:
        if style == "ama":
            issues["Construction"].append(f"{empty} empty data cell(s) in rows that have other values. JAMA asks to avoid empty cells: use NA (defined in a footnote) or merge cells vertically for values spanning rows.")
        else:
            issues["Construction"].append(f"{empty} empty data cell(s) in rows that have other values. Use an em dash (—) or NA for not applicable/not available and define it in the table note, or merge cells for values spanning rows.")

    # --- header row and column roles
    header = [c.strip() for c in rows[0]] + [""] * (n_cols - len(rows[0]))
    pcols = {j for j, h in enumerate(header) if PVAL_COL.match(h)}

    # group n from header like "(n = 72)" or "n = 72", or a "Number of participants" row
    col_n = {}
    for j, h in enumerate(header):
        m = re.search(r"\b[nN]\s*=\s*([\d,]+)", h)
        if m:
            col_n[j] = int(m.group(1).replace(",", ""))
    for r in rows[1:4]:
        if r and re.match(r"(number of participants|no\. of participants|^n$|^n\b|total)", r[0].strip(), re.I):
            for j, c in enumerate(r[1:], start=1):
                m = re.fullmatch(r"\s*([\d,]+)\s*", c)
                if m and j not in col_n:
                    col_n[j] = int(m.group(1).replace(",", ""))

    # --- decimals per column (skip stub and P columns)
    mixed = []
    for j in range(1, n_cols):
        if j in pcols:
            continue
        dec_counts = defaultdict(int)
        for r in rows[1:]:
            if j >= len(r):
                continue
            c = r[j]
            if "%" in c:
                continue  # percentages checked separately
            m = NUM.search(c.replace("−", "-"))
            if m and m.group(0) and not re.fullmatch(r"\s*[\d,]+\s*\(.*\)\s*", c):
                d = len(m.group(1)) if m.group(1) else 0
                if "." in c or d:
                    dec_counts[d] += 1
        if len(dec_counts) > 1:
            label = header[j][:30] or f"column {j + 1}"
            mixed.append(f"{label} ({', '.join(f'{k} dp x{v}' for k, v in sorted(dec_counts.items()))})")
    if mixed:
        issues["Numbers"].append("Mixed decimal places among continuous values in the same column: " + "; ".join(mixed) + ". Use the same number of decimals for comparable values (e.g., all means and SDs to 1 decimal); differences are fine only between rows measured on different scales.")

    pct_dec = defaultdict(int)
    for r in rows[1:]:
        for j, c in enumerate(r[1:], start=1):
            for m in re.finditer(r"\(\s*\d+\.(\d+)\s*%?\s*\)|\b\d+\.(\d+)\s*%", c):
                if j in col_n and col_n[j] < 100:
                    pct_dec[j] += 1
    if pct_dec and style == "ama":
        cols = ", ".join(header[j][:30] if "=" in header[j] else f"{header[j][:25] or 'column ' + str(j + 1)} (n = {col_n[j]})" for j in pct_dec)
        issues["Numbers"].append(f"Percentages with decimals in groups with n < 100: {cols}. JAMA Network: \"Do not use decimal places (ie, xx%, not xx.xx%) if the sample size is less than 100.\"")
    elif pct_dec:
        cols = ", ".join(header[j][:30] if "=" in header[j] else f"{header[j][:25] or 'column ' + str(j + 1)} (n = {col_n[j]})" for j in pct_dec)
        issues["Numbers"].append(f"Percentages with decimals in small groups ({cols}). Consider whole-number percentages when n < 100.")

    hyphen_neg = [c.strip() for r in rows[1:] for c in r[1:] if re.search(r"(^|[\s(\[,;])-\d", c)]
    if hyphen_neg:
        issues["Numbers"].append(f"{len(hyphen_neg)} cell(s) use a hyphen as a minus sign (e.g., \"{hyphen_neg[0][:30]}\"). Use the true minus sign (−, U+2212), and write ranges with negative values with \"to\" (−0.4 to −0.2).")
    pm = [c for r in rows for c in r if "±" in c]
    if pm and style == "nature":
        issues["Numbers"].append(f"{len(pm)} cell(s) use ±. Nature Portfolio allows it, but the table legend must say whether ± is s.d. or s.e.m.")
    elif pm:
        issues["Numbers"].append(f"{len(pm)} cell(s) use ±. Report mean (SD) (AMA/JAMA) or separate M and SD columns (APA), and say which measure of variability is shown.")
    commas = [c for r in rows[1:] for c in r[1:] if re.search(r"\b\d{1,3},\d{3}\b", c)]
    if commas and style == "ama":
        issues["Numbers"].append(f"{len(commas)} cell(s) use commas in numbers (e.g., \"{commas[0].strip()[:20]}\"). AMA style: no comma in 4-digit numbers (2449); a thin space for 5+ digits (12 450).")
    if style in ("apa", "asa", "nature"):
        nocomma = [c for r in rows[1:] for c in r[1:] if re.search(r"(?<![\d.,])\d{4,}(?![\d.,])", c) and not re.search(r"\b(19|20)\d\d\b", c)]
        if nocomma:
            issues["Numbers"].append(f"{len(nocomma)} cell(s) have 4+ digit numbers without commas (e.g., \"{nocomma[0].strip()[:20]}\"). {'APA' if style == 'apa' else 'ASA (Chicago-based)'} style uses commas (2,449)." if style != "nature" else f"{len(nocomma)} cell(s) have 4+ digit numbers without commas (e.g., \"{nocomma[0].strip()[:20]}\"). Nature Portfolio separates thousands with commas (2,449).")

    # --- P values anywhere in the table
    alltext = "\n".join(c for r in rows for c in r)
    lead = re.findall(r"(?<![\d.])0\.\d+", "\n".join(rows[i][j] for i in range(1, len(rows)) for j in range(len(rows[i])) if j in pcols))
    lead += re.findall(r"[pP]\s*[<=>≤]\s*0\.\d+", alltext)
    if lead and style != "nature":
        issues["P values"].append(f"{len(lead)} P value(s) with a leading zero (e.g., \"{lead[0]}\"). Both AMA and APA drop the leading zero: .04, <.001.")
    pcells = [rows[i][j] for i in range(1, len(rows)) for j in range(len(rows[i])) if j in pcols]
    if style == "nature":
        nolead = re.findall(r"(?<![\d.])\.\d+", "\n".join(pcells)) + re.findall(r"[pP]\s*[<=>≤]\s*\.\d+", alltext)
        if nolead:
            issues["P values"].append(f"{len(nolead)} P value(s) without a leading zero (e.g., \"{nolead[0]}\"). Nature Portfolio writes P = 0.04 and P < 0.001, and asks for exact P values.")
    if re.search(r"[pP]\s*[=<]\s*0?\.000\b", alltext) or any(re.fullmatch(r"\s*[<=]?\s*0?\.0+\s*", c) for c in pcells):
        issues["P values"].append("A P value is shown as .000. Report it as " + ("<0.001." if style == "nature" else "<.001."))
    if style == "ama":
        two_dec = [c.strip() for i in range(1, len(rows)) for j, c in enumerate(rows[i]) if j in pcols and re.fullmatch(r"\s*[<>=]?\s*0?\.\d{4,}\s*", c)]
        if two_dec:
            issues["P values"].append(f"P values with more than 3 decimals (e.g., \"{two_dec[0]}\"). AMA: 2 digits in general, 3 when P < .01, <.001 as the floor.")
    if style == "asa":
        stars = re.search(r"\d\*", alltext)
        if stars and not re.search(r"(one|two)[- ]tailed", (title or "") + alltext, re.I):
            issues["Notes"].append("Significance asterisks are used; ASA journals ask you to state in the note whether tests are one- or two-tailed (e.g., \"*p < .05, **p < .01, ***p < .001 (two-tailed tests)\"). Don't mark p < .10 as significant.")
    if decimal_align:
        numeric_cells = 0
        aligned = 0
        for tr_i, tr in enumerate(tbl.iter(W + "tr")):
            if tr_i == 0:
                continue
            for ci, tc in enumerate(tr.findall(W + "tc")):
                if ci == 0:
                    continue
                txt = text_of(tc).strip()
                if re.fullmatch(NUMERIC_CELL_RE, txt):
                    numeric_cells += 1
                    if has_decimal_tab(tc):
                        aligned += 1
        if numeric_cells and aligned < numeric_cells:
            issues["Construction"].append(f"{numeric_cells - aligned} of {numeric_cells} numeric cell(s) are not aligned on the decimal point. JHSB and SRE ask to align numbers by decimal; the table formatter's --decimal-align option sets decimal tabs in each cell.")
    if style == "apa" and pcols:
        hdr = header[min(pcols)]
        if hdr and not re.match(r"^\s*p\b", hdr):
            issues["P values"].append(f"P value column headed \"{hdr}\": APA uses an italic lowercase p.")

    # --- footnote markers
    syms = re.findall(r"[†‡§¶]", alltext)
    if syms:
        issues["Notes"].append(f"Symbol footnote markers ({' '.join(sorted(set(syms)))}) found. Use superscript lowercase letters (a, b, c) for footnotes{'; asterisks only for significance levels' if style in ('apa', 'asa') else ''}. (PRPR is an exception: it uses \u2020 for p < .10.)")
    if style == "ama" and not allow_asterisks and re.search(r"\d\*|\*\s*$", alltext):
        issues["Notes"].append("Asterisks found next to values. JAMA Network tables mark footnotes with superscript letters and generally report exact P values rather than significance asterisks.")

    # --- title
    if not title:
        issues["Title"].append("No \"Table N.\" title found just above this table.")
    else:
        words_n = len(re.sub(r"^table\s+\d+\.?\s*", "", title, flags=re.I).split())
        if style == "ama" and words_n > 15:
            issues["Title"].append(f"Title is {words_n} words; JAMA asks for a brief descriptive phrase, preferably 10-15 words.")
        if style == "apa" and re.match(r"^table\s*\d+[.:]?\s+\S", title, re.I):
            issues["Title"].append("APA puts the table number on its own line in bold (**Table 1**) and the title on the next line in italic Title Case, with no period after the number.")
        if re.search(r"\((?:[A-Z][a-z]+ )+(?:Study|Survey)[^)]*\d{4}\)", title):
            issues["Title"].append("Title includes a data source/year in parentheses; consider moving it to a table note.")
    return issues


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("path")
    ap.add_argument("--style", choices=["ama", "apa", "asa", "nature"], required=True,
                    help="nature = Nature Portfolio (npj, Nature journals, Nature Communications, Communications Medicine, Scientific Reports)")
    ap.add_argument("--decimal-align", action="store_true", help="flag numeric cells not aligned on the decimal point (JHSB)")
    ap.add_argument("--include-supplement", action="store_true")
    ap.add_argument("--allow-asterisks", action="store_true", help="JGA: asterisk P value notes are allowed")
    a = ap.parse_args()
    p = Path(a.path)
    if p.suffix.lower() != ".docx":
        sys.exit("table_check.py reads .docx files only.")
    from lxml import etree
    with zipfile.ZipFile(p) as z:
        root = etree.fromstring(z.read("word/document.xml"))
        styles_root = etree.fromstring(z.read("word/styles.xml")) if "word/styles.xml" in z.namelist() else None
    body = root.find(W + "body")

    items = []

    def walk(node):
        for ch in node:
            if ch.tag == W + "p":
                items.append(("p", text_of(ch).strip(), ch))
            elif ch.tag == W + "tbl":
                items.append(("tbl", "", ch))
            elif ch.tag == W + "sdt":
                c = ch.find(W + "sdtContent")
                if c is not None:
                    walk(c)
    walk(body)

    in_supp, last_title, n, caption_titles, report = False, None, 0, [], []
    since_title = 99
    for kind, txt, node in items:
        if kind == "p":
            if re.fullmatch(r"(supplement(ary|al)?( material| online content)?( \d+)?|emethods|eappendix)", txt, re.I):
                in_supp = True
            if re.match(r"^(e?table)\s*\d+[.:]?\s", txt, re.I) and re.match(CAPTION_RE, txt) or re.fullmatch(r"(e?table)\s*\d+[.:]?", txt, re.I):
                last_title, since_title = txt, 0
                if not txt.lower().startswith("e"):
                    caption_titles.append(txt)
            elif txt:
                since_title += 1
                if since_title == 1 and last_title and re.fullmatch(r"(e?table)\s*\d+", last_title, re.I):
                    last_title = last_title + " " + txt  # APA: number line, then title line
        else:
            if in_supp and not a.include_supplement:
                continue
            n += 1
            title = last_title if since_title <= 2 else None
            report.append((n, title, check_table(n, node, title, styles_root, a.style, a.allow_asterisks, a.decimal_align)))
            last_title, since_title = None, 99

    if len(caption_titles) > n and not a.include_supplement:
        report.append((None, None, {"Construction": [f"{len(caption_titles)} table titles but only {n} Word table(s) before the Supplement: a table may be pasted as an image or typed with tabs. Tables must be editable Word tables."]}))

    if not report:
        print("No tables found before the Supplement.")
        return
    total = 0
    for num, title, issues in report:
        head = f"Table {num}" if num else "Document"
        print(f"\n=== {head}: {title or ''}".rstrip())
        if not any(issues.values()):
            print("  No issues found.")
        for cat in ("Construction", "Numbers", "P values", "Notes", "Title"):
            for msg in issues.get(cat, []):
                total += 1
                print(f"  [{cat}] {msg}")
    print(f"\n{total} item(s) to review. These are checks, not fixes; confirm each against the journal's instructions.")


if __name__ == "__main__":
    main()
```

## Layout checker

Write this to the scratchpad as `layout_check.py` before running it. Use the journal code from the journal table.

```python
#!/usr/bin/env python3
"""Page layout and heading checker for journal manuscripts (.docx).

Usage:
    python layout_check.py manuscript.docx --journal jama   # JAMA Network journals
    python layout_check.py manuscript.docx --journal jga    # Journals of Gerontology Series A
    python layout_check.py manuscript.docx --journal jgb    # Journals of Gerontology Series B
    python layout_check.py manuscript.docx --journal tg     # The Gerontologist
    python layout_check.py manuscript.docx --journal ia     # Innovation in Aging
    python layout_check.py manuscript.docx --journal ppar   # Public Policy & Aging Report
    Sociology and demography: asr, ajs, sf, socius, esr, bjs, jhsb, ssm, shi, demography,
    pdr, prpr, alcr, ssr, rssm, smx (Sociological Methodology), smr, sre
    Nature Portfolio: npj, nataging, nathumbehav, natmed, natmentalhealth, nathealth, ncomms,
    commsmed, srep
    add --blinded when checking the anonymized file

Checks the file as Word would render it (styles and defaults resolved):
  page: paper size, margins, orientation of text pages
  text: body font and size, line spacing, justification, highlighting
  numbering: page numbers in a header/footer, line numbers
  structure: page breaks before the sections that must start on a new page,
             tables each on their own page (GSA), footnotes/endnotes (GSA bans them)
  headings: detected heading levels and APA 7 level formatting (GSA journals) or
            consistency (JAMA), title case
  file hygiene: unresolved tracked changes, comments, and author names in the
                document properties (for blinded files)
Findings are suggestions to review; rules that a journal does not state are marked "suggested".
"""
import argparse
import re
import sys
import zipfile
from collections import Counter, defaultdict
from pathlib import Path

# A table title: "Table 1", "Table 1.", "Table 1: ...", or "Table 1 Sample ..." (not "Table 1 shows ...")
CAPTION_RE = r'''^(?i:e?table)\s*[A-Z]?\d+(?:\s*$|\s*[.:|—–-]|\s+(?=[A-Z(“"']))'''

W = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"
R = "{http://schemas.openxmlformats.org/officeDocument/2006/relationships}"

# Journal rules. "req" = stated in the journal's instructions (checked Oct 2026); "sug" = common practice.
RULES = {
    "jama": dict(name="JAMA Network", font=None, sizes=(10, 11, 12), size_src="req", font_src=None,
                 double="req", ragged="req", margins=None, pagenum="req", lines=None, footnotes=None,
                 newpage=["key_points", "abstract", "text", "references", "legends", "tables"], each_table_page=False,
                 apa_headings=False),
    "jga": dict(name="Journals of Gerontology Series A", font="Times New Roman", sizes=(12,), size_src="req", font_src="req",
                double="req", ragged="sug", margins=None, pagenum="sug", lines=None, footnotes="req",
                newpage=["abstract", "references", "legends", "tables"], each_table_page=True, apa_headings=False),
    "jgb": dict(name="Journals of Gerontology Series B", font="Times New Roman", sizes=(12,), size_src="req", font_src="req",
                double="req", ragged="sug", margins=1440, pagenum="sug", lines="none", footnotes="req",
                newpage=["abstract", "references", "legends", "tables"], each_table_page=True, apa_headings=True),
    "tg": dict(name="The Gerontologist", font=None, sizes=(12,), size_src="sug", font_src=None,
               double="sug", ragged="sug", margins=1440, pagenum="sug", lines=None, footnotes="req",
               newpage=["references", "legends", "tables"], each_table_page=True, apa_headings=True),
    "ia": dict(name="Innovation in Aging", font=None, sizes=(12,), size_src="sug", font_src=None,
               double="sug", ragged="sug", margins=1440, pagenum="sug", lines=None, footnotes="req",
               newpage=["abstract", "references", "tables"], each_table_page=True, apa_headings=True),
    "ppar": dict(name="Public Policy & Aging Report", font=None, sizes=(12,), size_src="sug", font_src=None,
                 double="req", ragged="sug", margins=1440, pagenum="sug", lines=None, footnotes="req",
                 newpage=["references", "tables"], each_table_page=True, apa_headings=True),
}

# Sociology and demography journals (checked Oct 2026 where pages were reachable; "sug" where not stated)
def _soc(name, **kw):
    base = dict(name=name, font=None, sizes=(12,), size_src="sug", font_src=None, double="sug", ragged="sug",
                margins=None, pagenum="sug", lines=None, footnotes=None, newpage=["references"],
                each_table_page=False, apa_headings=False, word_notes=None, no_intro_heading=False,
                caps_l1=False)
    base.update(kw)
    return base


RULES.update({
    "asr": _soc("American Sociological Review", font="Times New Roman", size_src="req", font_src="req", double="req",
                margins=1440, pagenum="none", word_notes="sug", newpage=["references"]),
    "jhsb": _soc("Journal of Health and Social Behavior", font="Times New Roman", size_src="req", font_src="req",
                 double="req", margins=(1440, 14400), margin_src="req", word_notes="req", no_intro_heading=True,
                 newpage=["text", "notes", "references", "tables"], each_table_page=True),
    "sre": _soc("Sociology of Race and Ethnicity", font="Times New Roman", size_src="req", font_src="req",
                double="req", margins=(1440, 2160), margin_src="req", word_notes="req",
                newpage=["text", "notes", "references", "tables"], each_table_page=True),
    "smx": _soc("Sociological Methodology", font="Times New Roman", size_src="req", font_src="req", double="req",
                margins=1800, margin_src="req", word_notes="sug"),
    "smr": _soc("Sociological Methods & Research", size_src="req", double="req", margins=1800, margin_src="req"),
    "socius": _soc("Socius", double="req", pagenum="req"),
    "ajs": _soc("American Journal of Sociology", sizes=(11, 12), size_src="req", double="req", margins=1440,
                newpage=["references", "tables"]),
    "sf": _soc("Social Forces", newpage=["references", "tables"], each_table_page=True),
    "esr": _soc("European Sociological Review", double="req", pagenum="req"),
    "bjs": _soc("British Journal of Sociology", double="req", newpage=["references", "tables"], each_table_page=True),
    "demography": _soc("Demography", size_src="req", double="req", ragged="req", margins=1440, margin_src="req",
                       pagenum="req", newpage=["references", "tables"], each_table_page=True),
    "prpr": _soc("Population Research and Policy Review", size_src="req", double="req", ragged="req", margins=1440,
                 margin_src="req", pagenum="req", lines="none", caps_l1=True, newpage=["text", "references", "tables"], each_table_page=True),
    "ssm": _soc("Social Science & Medicine (and SSM journals)"),
    "shi": _soc("Sociology of Health & Illness", double="req"),
    "pdr": _soc("Population and Development Review"),
    "alcr": _soc("Advances in Life Course Research", pagenum="sug", lines="sug"),
    "ssr": _soc("Social Science Research", pagenum="sug", lines="sug"),
    "rssm": _soc("Research in Social Stratification and Mobility", pagenum="sug", lines="sug"),
})

# Nature Portfolio (checked Dec 2026). First submissions are format-free, so most layout
# items are suggestions; footnotes are not used across the portfolio, and Scientific Reports
# states single-column, unjustified text with page numbers in the footer.
def _nat(name, **kw):
    base = dict(footnotes="req", lines="sug", pagenum="sug", double="sug", ragged="sug", newpage=[],
                size_src="sug", sizes=(10, 11, 12), no_intro_heading=False, nature=True)
    base.update(kw)
    return _soc(name, **base)


RULES.update({
    "npj": _nat("npj journals (npj Aging, npj Dementia, npj Mental Health Research, npj Digital Medicine, and others)"),
    "nataging": _nat("Nature Aging", no_intro_heading=True),
    "nathumbehav": _nat("Nature Human Behaviour", no_intro_heading=True),
    "natmed": _nat("Nature Medicine", no_intro_heading=True),
    "natmentalhealth": _nat("Nature Mental Health", no_intro_heading=True),
    "nathealth": _nat("Nature Health", no_intro_heading=True),
    "ncomms": _nat("Nature Communications"),
    "commsmed": _nat("Communications Medicine"),
    "srep": _nat("Scientific Reports", ragged="req", pagenum="req"),
})
for _r in RULES.values():
    for k, v in dict(word_notes=None, no_intro_heading=False, caps_l1=False).items():
        _r.setdefault(k, v)

SECTION_PATTERNS = {
    "key_points": r"key points",
    "abstract": r"(structured )?abstract",
    "text": r"(introduction|background)",
    "references": r"(references|bibliography|literature cited)",
    "notes": r"(notes|endnotes)",
    "legends": r"(figure legends?|figure captions?|figure titles?( and legends)?|table titles and figure captions)",
}
SMALL_WORDS = {"a", "an", "the", "and", "but", "or", "nor", "for", "so", "yet", "as", "at", "by", "in", "of", "off",
               "on", "per", "to", "up", "via", "vs", "vs."}
SHADE_OK = {"auto", "ffffff", "none", ""}


class Styles:
    def __init__(self, root):
        self.root = root
        self.by_id = {}
        self.default_p = None
        self.default_char = None
        if root is None:
            return
        for st in root.findall(W + "style"):
            self.by_id[st.get(W + "styleId")] = st
            if st.get(W + "default") == "1":
                if st.get(W + "type") == "paragraph":
                    self.default_p = st.get(W + "styleId")
                elif st.get(W + "type") == "character":
                    self.default_char = st.get(W + "styleId")
        dd = root.find(W + "docDefaults")
        self.dd_rpr = dd.find(f"{W}rPrDefault/{W}rPr") if dd is not None else None
        self.dd_ppr = dd.find(f"{W}pPrDefault/{W}pPr") if dd is not None else None

    def chain(self, sid):
        out, seen = [], set()
        while sid and sid not in seen and sid in self.by_id:
            seen.add(sid)
            st = self.by_id[sid]
            out.append(st)
            b = st.find(W + "basedOn")
            sid = b.get(W + "val") if b is not None else None
        return out


def first(*vals):
    for v in vals:
        if v is not None:
            return v
    return None


def get_ppr_prop(ppr, styles, pstyle, tag, attr):
    """Resolve a paragraph property: direct -> style chain -> docDefaults."""
    if ppr is not None:
        el = ppr.find(W + tag)
        if el is not None and el.get(W + attr) is not None:
            return el.get(W + attr)
    for st in styles.chain(pstyle or styles.default_p):
        el = st.find(f"{W}pPr/{W}{tag}")
        if el is not None and el.get(W + attr) is not None:
            return el.get(W + attr)
    if styles.dd_ppr is not None:
        el = styles.dd_ppr.find(W + tag)
        if el is not None and el.get(W + attr) is not None:
            return el.get(W + attr)
    return None


def run_props(run, styles, pstyle):
    """Resolve font, size, bold, italic, highlight for a run."""
    rpr = run.find(W + "rPr")
    chains = []
    if rpr is not None and rpr.find(W + "rStyle") is not None:
        chains += styles.chain(rpr.find(W + "rStyle").get(W + "val"))
    chains += styles.chain(pstyle or styles.default_p)

    def look(tag, attr=None):
        cands = [rpr] + [st.find(W + "rPr") for st in chains] + [styles.dd_rpr]
        for c in cands:
            if c is None:
                continue
            el = c.find(W + tag)
            if el is not None:
                if attr is None:
                    v = el.get(W + "val")
                    return v not in ("0", "false", "none")
                if el.get(W + attr) is not None:
                    return el.get(W + attr)
        return None

    font = look("rFonts", "ascii") or look("rFonts", "hAnsi")
    if font is None:
        theme = look("rFonts", "asciiTheme")
        font = f"(theme font: {theme})" if theme else None
    sz = look("sz", "val")
    return dict(font=font, size=int(sz) / 2 if sz else None, b=bool(look("b")), i=bool(look("i")),
                hl=look("highlight", "val"))


def para_text(p):
    out = []
    for el in p.iter(W + "t", W + "tab"):
        anc, bad = el.getparent(), False
        while anc is not None and anc is not p:
            if anc.tag in (W + "del", W + "moveFrom"):
                bad = True
                break
            anc = anc.getparent()
        if not bad:
            out.append(" " if el.tag == W + "tab" else (el.text or ""))
    return "".join(out).replace(" ", " ").strip()


def visible_runs(p):
    runs = []
    for r in p.iter(W + "r"):
        anc, bad = r.getparent(), False
        while anc is not None and anc is not p:
            if anc.tag in (W + "del", W + "moveFrom"):
                bad = True
                break
            anc = anc.getparent()
        if bad:
            continue
        t = "".join((x.text or "") for x in r.findall(W + "t"))
        if t.strip():
            runs.append((r, t))
    return runs


def is_title_case(t):
    words = re.findall(r"[A-Za-z][A-Za-z'\-]*", t)
    if not words:
        return True
    for k, w in enumerate(words):
        if k > 0 and w.lower() in SMALL_WORDS:
            continue
        if len(w) >= 4 and w[0].islower():
            return False
        if k == 0 and w[0].islower():
            return False
    return True


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("path")
    ap.add_argument("--journal", choices=sorted(RULES), required=True)
    ap.add_argument("--blinded", action="store_true", help="this is the anonymized file")
    a = ap.parse_args()
    rules = RULES[a.journal]
    p = Path(a.path)
    if p.suffix.lower() != ".docx":
        sys.exit("layout_check.py reads .docx files only.")
    from lxml import etree
    z = zipfile.ZipFile(p)
    names = z.namelist()
    root = etree.fromstring(z.read("word/document.xml"))
    styles = Styles(etree.fromstring(z.read("word/styles.xml")) if "word/styles.xml" in names else None)
    theme_fonts = {}
    th = [n for n in names if re.match(r"word/theme/theme\d*\.xml", n)]
    if th:
        A = "{http://schemas.openxmlformats.org/drawingml/2006/main}"
        tr = etree.fromstring(z.read(th[0]))
        for kind in ("major", "minor"):
            el = tr.find(f".//{A}{kind}Font/{A}latin")
            if el is not None:
                theme_fonts[kind] = el.get("typeface")
    body = root.find(W + "body")
    out = defaultdict(list)

    def add(cat, msg, src=None):
        tag = {"req": " (journal requirement)", "sug": " (suggested; not stated by the journal)"}.get(src, "")
        out[cat].append(msg + tag)

    # ---------- page setup
    sects = list(root.iter(W + "sectPr"))
    sizes, margins_bad, has_pgnum_ref, lnnum = Counter(), [], False, False
    portrait_sections = 0
    for sp in sects:
        pg = sp.find(W + "pgSz")
        if pg is not None:
            w, h = int(pg.get(W + "w", 0)), int(pg.get(W + "h", 0))
            if pg.get(W + "orient") == "landscape" or w > h:
                continue  # landscape pages are fine for wide tables
            portrait_sections += 1
            sizes["US Letter" if (w, h) == (12240, 15840) else ("A4" if abs(w - 11906) < 30 and abs(h - 16838) < 30 else f"{w / 1440:.2f} x {h / 1440:.2f} in")] += 1
        mar = sp.find(W + "pgMar")
        if mar is not None and rules["margins"]:
            vals = {k: int(mar.get(W + k, 0)) for k in ("top", "bottom", "left", "right")}
            m = rules["margins"]
            lo, hi = (m if isinstance(m, tuple) else (m, m))
            if any(v < lo - 20 or v > hi + 20 for v in vals.values()):
                margins_bad.append(", ".join(f"{k} {v / 1440:.2f} in" for k, v in vals.items()))
        if sp.find(W + "lnNumType") is not None:
            lnnum = True
        if sp.findall(W + "footerReference") or sp.findall(W + "headerReference"):
            has_pgnum_ref = True
    if sizes:
        add("Page setup", "Paper size: " + ", ".join(f"{k} ({v} section{'s' if v > 1 else ''})" for k, v in sizes.items()) + ". US Letter or A4 are both accepted by these journals.")
    if margins_bad:
        m = rules["margins"]
        lo, hi = (m if isinstance(m, tuple) else (m, m))
        want = (f"{lo / 1440:g} inch" if lo == hi else f"at least {lo / 1440:g} inch" if hi >= 14400
                else f"between {lo / 1440:g} and {hi / 1440:g} inches")
        add("Page setup", f"Margins should be {want} on every side; found {margins_bad[0]}.",
            "req" if a.journal == "jgb" or rules.get("margin_src") == "req" else "sug")
    if lnnum and rules["lines"] == "none":
        add("Page setup", f"Line numbering is on. {rules['name']} asks for no line numbering; turn it off (Layout > Line Numbers > None).", "req")
    elif not lnnum and rules["lines"] in ("req", "sug"):
        add("Page setup", "No line numbers. Turn them on (Layout > Line Numbers > Continuous).", rules["lines"])
    elif lnnum:
        add("Page setup", "Line numbering is on. That is fine for review unless the journal says otherwise.")

    # page numbers: look for a PAGE field in headers/footers
    pg_field = False
    for n in names:
        if re.match(r"word/(header|footer)\d*\.xml", n):
            x = z.read(n).decode("utf8", "ignore")
            if re.search(r"instrText[^>]*>\s*PAGE\b|fldSimple[^>]*instr=\"\s*PAGE\b", x):
                pg_field = True
    if pg_field and rules["pagenum"] == "none":
        add("Page setup", f"Page numbers found. {rules['name']} asks authors to remove page numbers (the system renumbers the file).", "req")
    if not pg_field and rules["pagenum"] != "none":
        add("Page setup", "No page numbers found in the header or footer. Insert page numbers (Insert > Page Number)"
            + (", numbered consecutively from the title page." if a.journal == "jama" else "; reviewers cite comments by page."),
            "req" if rules["pagenum"] == "req" else "sug")

    # ---------- body text paragraphs (top-level only, not tables)
    items = []

    def walk(node):
        for ch in node:
            if ch.tag == W + "p":
                items.append(("p", ch))
            elif ch.tag == W + "tbl":
                items.append(("tbl", ch))
            elif ch.tag == W + "sdt":
                c = ch.find(W + "sdtContent")
                if c is not None:
                    walk(c)
    walk(body)

    fonts, fsizes, spacing, just, hl_count = Counter(), Counter(), Counter(), Counter(), 0
    headings = []
    in_refs = False
    in_supp = False
    paras_info = []
    for kind, node in items:
        if kind != "p":
            paras_info.append(("tbl", node, ""))
            continue
        t = para_text(node)
        paras_info.append(("p", node, t))
        if not t:
            continue
        low = t.lower().rstrip(":")
        if re.fullmatch(r"(supplement(ary|al)?( material| online content)?( \d+)?|emethods|eappendix)", low):
            in_supp = True
        if in_supp:
            continue
        ppr = node.find(W + "pPr")
        pstyle = ppr.find(W + "pStyle").get(W + "val") if ppr is not None and ppr.find(W + "pStyle") is not None else None
        runs = visible_runs(node)
        props = [run_props(r, styles, pstyle) for r, _ in runs]
        nwords = len(t.split())
        is_heading_style = bool(pstyle and re.match(r"(heading|title)", pstyle, re.I))
        all_bold = bool(props) and all(pr["b"] for pr in props)
        all_ital = bool(props) and all(pr["i"] for pr in props)
        jc = get_ppr_prop(ppr, styles, pstyle, "jc", "val") or "left"
        if (is_heading_style or all_bold) and nwords <= 14 and not re.match(r"^(table|figure|e?table|e?figure)\s*\d", low):
            headings.append(dict(text=t, jc=jc, b=all_bold or is_heading_style, i=all_ital, style=pstyle,
                                 ends_period=t.endswith(".")))
            if re.fullmatch(SECTION_PATTERNS["references"], low):
                in_refs = True
            continue
        if re.match(r"^(table|figure)\s*\d", low):
            continue
        # body paragraph stats
        for pr in props:
            if pr["font"]:
                fonts[pr["font"]] += 1
            if pr["size"]:
                fsizes[pr["size"]] += 1
            if pr["hl"] and pr["hl"] != "none":
                hl_count += 1
        line = get_ppr_prop(ppr, styles, pstyle, "spacing", "line")
        rule = get_ppr_prop(ppr, styles, pstyle, "spacing", "lineRule") or "auto"
        if line and rule == "auto":
            v = int(line) / 240
            spacing["double" if v >= 1.95 else ("1.5" if v >= 1.45 else ("single" if v <= 1.16 else f"{v:.2f}"))] += 1
        elif line:
            spacing[f"exact/at least {int(line) / 20:.0f} pt"] += 1
        else:
            spacing["single"] += 1
        just[jc] += 1

    # fonts and sizes
    if fonts:
        resolved = Counter()
        for f, k in fonts.items():
            if f.startswith("(theme font:"):
                f2 = theme_fonts.get("major" if "major" in f.lower() else "minor") or f
                resolved[f2] += k
            else:
                resolved[f] += k
        fonts = resolved
        main_font, n = fonts.most_common(1)[0]
        others = [f for f in fonts if f != main_font and fonts[f] > 2]
        if rules["font"] and main_font != rules["font"]:
            add("Text", f"Body font is {main_font}; {rules['name']} asks for 12-point {rules['font']}.", rules["font_src"])
        if others:
            add("Text", f"Mixed body fonts: {', '.join([main_font] + others)}. Use one font throughout (often from pasted text or Zotero fields).")
    if fonts and fsizes:
        out["Text"].insert(0, f"Body text: {fonts.most_common(1)[0][0]}, {fsizes.most_common(1)[0][0]:g} pt (most common).")
    if fsizes:
        main_size = fsizes.most_common(1)[0][0]
        if main_size not in rules["sizes"]:
            add("Text", f"Body text is {main_size:g} pt; use {'/'.join(str(s) for s in rules['sizes'])} pt.", rules["size_src"])
        odd = [f"{s:g} pt" for s in fsizes if s != main_size and fsizes[s] > 5]
        if odd:
            add("Text", f"Some body text is in other sizes ({', '.join(odd)}).")
    if spacing:
        total = sum(spacing.values())
        dbl = spacing.get("double", 0)
        if dbl / total < 0.9:
            add("Text", f"Only {100 * dbl / total:.0f}% of body paragraphs are double spaced (found: " + ", ".join(f"{k} {v}" for k, v in spacing.most_common()) + "). Double space the whole manuscript, including references (Home > Line spacing > 2.0).", rules["double"])
    if just.get("both", 0) + just.get("distribute", 0) > 0:
        add("Text", f"{just.get('both', 0) + just.get('distribute', 0)} body paragraph(s) are justified. Use left alignment with a ragged right margin.", rules["ragged"])
    if hl_count:
        add("Text", f"{hl_count} highlighted run(s) in the body text. Remove highlighting before submission.")

    # ---------- footnotes / endnotes
    for part, label in (("word/footnotes.xml", "footnote"), ("word/endnotes.xml", "endnote")):
        if part in names:
            x = etree.fromstring(z.read(part))
            real = [f for f in x if f.get(W + "type") not in ("separator", "continuationSeparator", "continuationNotice")]
            if real and rules.get("word_notes"):
                add("Structure", f"{len(real)} Word {label}(s) found. {rules['name']} wants notes typed in a separate NOTES section after the text (superscript numbers in the text), not Word's built-in note function.", rules["word_notes"])
            elif real and rules["footnotes"] == "req" and rules.get("nature"):
                add("Structure", f"{len(real)} {label}(s) found. Nature Portfolio journals don't use footnotes; move the content into the text, Methods, or acknowledgments.", "req")
            elif real and rules["footnotes"] == "req":
                add("Structure", f"{len(real)} {label}(s) found. GSA journals don't allow footnotes or endnotes; move them to an \"Author Notes\" section (PPAR allows up to 5 short endnotes).", "req")
            elif real:
                add("Structure", f"{len(real)} {label}(s) found. Check the journal's instructions; most medical journals fold notes into the text or the acknowledgments.")

    # ---------- page breaks before sections and tables
    def starts_new_page(idx):
        """True if paragraph idx begins a new page: pageBreakBefore, or a page/section break just before it."""
        kind, node, _ = paras_info[idx]
        if kind == "p":
            ppr = node.find(W + "pPr")
            pstyle = ppr.find(W + "pStyle").get(W + "val") if ppr is not None and ppr.find(W + "pStyle") is not None else None
            v = None
            if ppr is not None and ppr.find(W + "pageBreakBefore") is not None:
                v = ppr.find(W + "pageBreakBefore").get(W + "val", "1")
            else:
                for st in styles.chain(pstyle):
                    el = st.find(f"{W}pPr/{W}pageBreakBefore")
                    if el is not None:
                        v = el.get(W + "val", "1")
                        break
            if v not in (None, "0", "false"):
                return True
            for br in node.iter(W + "br"):
                if br.get(W + "type") == "page":
                    return True
        j = idx - 1
        while j >= 0:
            k2, n2, t2 = paras_info[j]
            if k2 == "tbl":
                return False
            for br in n2.iter(W + "br"):
                if br.get(W + "type") == "page":
                    return True
            if n2.find(f"{W}pPr/{W}sectPr") is not None:
                return True
            if t2:
                return False
            j -= 1
        return False

    wanted = rules["newpage"]
    found_sections = {}
    first_table_idx = None
    caption_idx = []
    for idx, (kind, node, t) in enumerate(paras_info):
        if kind == "p" and t:
            low = t.lower().rstrip(":").strip()
            for key, pat in SECTION_PATTERNS.items():
                if key not in found_sections and re.fullmatch(pat, low):
                    found_sections[key] = idx
            if re.match(CAPTION_RE, t) and not t.lower().startswith("e"):
                caption_idx.append(idx)
        if kind == "tbl" and first_table_idx is None:
            first_table_idx = idx
    if "text" in wanted and "text" not in found_sections:
        # no Introduction heading: the first long paragraph is the start of the text
        for idx, (kind, node, t) in enumerate(paras_info):
            if kind == "p" and len(t.split()) >= 40:
                found_sections["text"] = idx
                break
    labels = {"notes": "Notes", "key_points": "Key Points", "abstract": "Abstract", "text": "the main text (Introduction)",
              "references": "References", "legends": "Figure legends/captions", "tables": "Tables"}
    for key in wanted:
        if key == "tables":
            continue
        if key in found_sections and not starts_new_page(found_sections[key]):
            add("Structure", f"{labels[key]} does not start on a new page. Insert a page break before it (Ctrl/Cmd+Enter).", "req" if a.journal in ("jama", "jgb", "jga", "jhsb", "prpr", "demography") else "sug")
    if caption_idx:
        not_new = [paras_info[i][2][:20] for i in caption_idx if not starts_new_page(i)]
        if rules["each_table_page"] and not_new:
            add("Structure", f"{len(not_new)} table(s) don't start on their own page ({', '.join(not_new[:3])}...). {rules['name']} wants each table on a separate page at the end of the file.", "req" if a.journal in ("jga", "jgb", "tg", "ia", "ppar", "jhsb", "sf", "demography", "prpr", "bjs") else "sug")
        elif not rules["each_table_page"] and not_new and len(not_new) == len(caption_idx):
            add("Structure", "Tables don't start on a new page after the references/legends. JAMA asks for tables at the end of the manuscript file, starting on a new page.", "req")

    # ---------- headings
    if headings:
        levels = []
        for h in headings:
            if h["b"] and h["jc"] == "center" and not h["i"]:
                lvl = 1
            elif h["b"] and h["i"] and h["jc"] != "center":
                lvl = 3
            elif h["b"] and h["jc"] != "center":
                lvl = 2
            else:
                lvl = 0
            levels.append(lvl)
        summary = "; ".join(f"{h['text'][:28]} [{'L' + str(l) if l else '?'}{', centered' if h['jc'] == 'center' else ''}{', italic' if h['i'] else ''}]" for h, l in zip(headings[:12], levels[:12]))
        add("Headings", f"{len(headings)} heading(s) detected (first 12): {summary}.")
        styled = sum(1 for h in headings if h["style"] and re.match(r"heading", h["style"], re.I))
        if styled < len(headings) / 2:
            add("Headings", "Most headings are bold body text rather than Word Heading styles. Applying Heading 1/2/3 styles keeps formatting consistent and gives editors a navigable outline (suggested).")
        if rules.get("no_intro_heading") and any(h["text"].lower().rstrip(".:") == "introduction" for h in headings):
            if rules.get("nature"):
                add("Headings", f"Remove the \"Introduction\" heading at acceptance: {rules['name']} Articles open with an unheaded introduction, then Results, Discussion, and Methods (needed at acceptance; first submissions are format-free).", "req")
            else:
                add("Headings", "Remove the \"Introduction\" heading: JHSB text starts with the full title and goes straight into the introduction, followed by Background, Data and Methods, Results, Discussion.", "req")
        if rules.get("caps_l1"):
            for h in headings:
                low = h["text"].lower().rstrip(".:")
                if low in ("introduction", "background", "data and methods", "results", "discussion and conclusion", "discussion", "conclusion", "references") and h["text"] != h["text"].upper():
                    add("Headings", f"\"{h['text']}\": PRPR Level 1 headings are 14-pt bold ALL CAPS on their own line.", "req")
        if rules["apa_headings"]:
            main_names = {"introduction", "methods", "method", "results", "discussion", "conclusions", "conclusion",
                          "research design and methods", "background and objectives", "discussion and implications", "implications",
                          "background", "data and methods", "findings", "discussion and conclusion"}
            for h, l in zip(headings, levels):
                low = h["text"].lower().rstrip(".:")
                if low in main_names and l != 1:
                    add("Headings", f"\"{h['text']}\" looks like a main section heading but isn't formatted as APA Level 1 (centered, bold, Title Case).", "sug")
                if not is_title_case(h["text"].rstrip(".")) and l in (1, 2, 3):
                    add("Headings", f"\"{h['text']}\" is not in Title Case (APA Levels 1-5 use Title Case).", "sug")
            if a.journal == "ia":
                names_present = {h["text"].lower().rstrip(".:") for h in headings}
                for need in ("background and objectives", "research design and methods", "results", "discussion and implications"):
                    if need not in names_present:
                        add("Headings", f"No \"{need.title()}\" heading. Innovation in Aging lists Background and Objectives, Research Design and Methods, Results, and Discussion and Implications as the text headings.", "req")
        else:
            # JAMA: check consistency within tier (same alignment/italics for same-looking headings)
            main_names = {"introduction", "methods", "results", "discussion", "conclusions", "limitations",
                          "background", "data and methods", "findings", "conclusion"}
            fmt = {(h["jc"], h["i"]) for h in headings if h["text"].lower().rstrip(".:") in main_names - {"limitations"}}
            if len(fmt) > 1:
                add("Headings", "Main section headings (Introduction, Methods, Results, Discussion, Conclusions) are formatted inconsistently (alignment or italics differ). Give them one style.")
            for h in headings:
                if h["text"].endswith(" ") or re.search(r"\s{2,}", h["text"]):
                    add("Headings", f"Heading \"{h['text'].strip()}\" has extra spaces.")

    # ---------- file hygiene
    doc_x = z.read("word/document.xml").decode("utf8", "ignore")
    n_ins, n_del = doc_x.count("<w:ins "), doc_x.count("<w:del ")
    if n_ins or n_del:
        authors = sorted(set(re.findall(r'<w:(?:ins|del) [^>]*w:author="([^"]+)"', doc_x)))
        add("File", f"{n_ins} tracked insertion(s) and {n_del} deletion(s) are still unresolved (by {', '.join(authors[:5])}). Accept or reject all changes in the submission copy (Review > Accept > Accept All Changes).")
    if "word/comments.xml" in names:
        n_c = len(re.findall(r"<w:comment ", z.read("word/comments.xml").decode("utf8", "ignore")))
        if n_c:
            add("File", f"{n_c} comment(s) remain. Delete all comments in the submission copy (Review > Delete > Delete All Comments in Document).")
    if a.blinded and "docProps/core.xml" in names:
        core = z.read("docProps/core.xml").decode("utf8", "ignore")
        who = [m for m in re.findall(r"<(?:dc:creator|cp:lastModifiedBy)>([^<]+)<", core) if m.strip()]
        if who:
            add("File", f"Document properties name {', '.join(sorted(set(who)))}. For the blinded file, remove personal info (Word: File > Info > Check for Issues > Inspect Document > Document Properties and Personal Information).", "req")

    # ---------- report
    print(f"Layout check for {rules['name']}: {p.name}")
    total = 0
    for cat in ("Page setup", "Text", "Structure", "Headings", "File"):
        msgs = out.get(cat, [])
        if not msgs:
            continue
        print(f"\n[{cat}]")
        for m in msgs:
            total += 1
            print("  - " + m)
    print(f"\n{total} item(s). Requirements are marked; everything else is a suggestion. Confirm against the journal's live instructions.")


if __name__ == "__main__":
    main()
```

## Table formatter

Write this to the scratchpad as `table_format.py` before running it, only when the author asks to format the tables (feature 6c). Use `--style nature`. It writes a new file and a change log; it never modifies the original.

```python
#!/usr/bin/env python3
"""Format the tables in a manuscript (.docx) to AMA (JAMA Network, JGA) or APA (JGB,
The Gerontologist, Innovation in Aging, PPAR) conventions. Writes a NEW file; the
original is never touched.

Usage:
    python table_format.py manuscript.docx --style ama -o manuscript_tables.docx
    python table_format.py manuscript.docx --style apa -o manuscript_tables.docx
    python table_format.py manuscript.docx --style asa -o manuscript_tables.docx   # sociology (ASA, Chicago)
Options:
    --decimal-align       align numeric cells on the decimal point with a decimal tab (JHSB requires it;
                          optional elsewhere)
    --round-small-pct     (AMA) round percentages to whole numbers in groups with n < 100
    --include-supplement  also format eTables / supplementary tables
    --no-track            apply text fixes directly instead of as tracked changes
    --author NAME         name shown on tracked changes (default "Table formatter")

What it changes
  Layout (applied directly, listed in the change log):
    - borders: horizontal rules only (top of table, below the header row, bottom);
      vertical lines, inside grid lines, and per-cell side borders removed
    - cell shading, colored text, and highlighting removed
    - header row set to repeat on each page
    - APA only: stub (first) column left-aligned, all other cells centered
  Text (as tracked changes by default, so each one can be accepted or rejected):
    - P values: leading zero dropped (0.04 -> .04, < 0.001 -> <.001); .000 -> <.001
    - hyphens used as minus signs -> true minus sign (U+2212)
    - number separators: AMA removes commas (2,449 -> 2449; 12,450 -> 12 450 with a
      thin space); APA adds commas to 4+ digit counts (2449 -> 2,449; years left alone)
    - optional (--round-small-pct): 30 (62.5) -> 30 (63) where the column's n < 100
What it never changes: numeric values, decimals (except the opt-in rounding),
column or row order, wording, ±, or anything outside tables.
Tracked changes already in the table are left alone; accept or reject them first for
a complete pass. A change log (Markdown) is written next to the output file.
"""
import argparse
import copy
import difflib
import re
import shutil
import sys
import tempfile
import zipfile
from decimal import Decimal, ROUND_HALF_UP
from pathlib import Path

# A table title: "Table 1", "Table 1.", "Table 1: ...", or "Table 1 Sample ..." (not "Table 1 shows ...")
CAPTION_RE = r'''^(?i:e?table)\s*[A-Z]?\d+(?:\s*$|\s*[.:|—–-]|\s+(?=[A-Z(“"']))'''

W = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"
XML_SPACE = "{http://www.w3.org/XML/1998/namespace}space"
PVAL_COL = re.compile(r"^\s*\*?p\*?\s*(value)?", re.I)
DATE = "2026-01-01T00:00:00Z"


def q(tag):
    return W + tag


def in_revision(el, stop):
    anc = el.getparent()
    while anc is not None and anc is not stop:
        if anc.tag in (q("ins"), q("del"), q("moveFrom"), q("moveTo")):
            return True
        anc = anc.getparent()
    return False


def cell_text(tc):
    out = []
    for t in tc.iter(q("t")):
        if not in_revision(t, tc) or t.getparent().getparent().tag == q("ins"):
            out.append(t.text or "")
    return "".join(out)


# ---------------- text transforms ----------------
def fix_p(text, style):
    if style == "nature":
        new = re.sub(r"(?<![\d.])0?\.0{3,}(?!\d)", "<0.001", text)
        new = re.sub(r"<\s*<", "<", new)
        return re.sub(r"(?<![\d])\.(\d)", r"0.\1", new)
    new = text
    new = re.sub(r"(?<![\d.])0\.0{3,}(?!\d)|(?<![\d.])\.0{3,}(?!\d)", "<.001", new)
    new = re.sub(r"([<>=≤≥]\s*)0(\.\d)", r"\1\2", new)
    new = re.sub(r"(?<![\d.])0(\.\d+)", r"\1", new)
    if style == "ama" and re.fullmatch(r"\s*[<>]\s*\.\d+\s*", new):
        new = re.sub(r"([<>])\s+\.", r"\1.", new)
    return new


def fix_minus(text):
    return re.sub(r"(^|[\s(\[,;:/])-(?=\.?\d)", lambda m: m.group(1) + "−", text)


def fix_separators(text, style):
    if style == "ama":  # apa and asa both use commas
        def ama(m):
            digits = m.group(0).replace(",", "")
            if len(digits) <= 4:
                return digits
            groups = []
            while digits:
                groups.insert(0, digits[-3:])
                digits = digits[:-3]
            return " ".join(groups)
        return re.sub(r"(?<![\d.,])\d{1,3}(?:,\d{3})+(?![\d,]|\.\d)", ama, text)

    def apa(m):  # also used for ASA/Chicago, which use commas too
        s = m.group(0)
        n = int(s)
        if 1900 <= n <= 2099 and len(s) == 4:
            return s  # probably a year
        return f"{n:,}"
    return re.sub(r"(?<![\d., ])\d{4,}(?![\d.,])", apa, text)


def round_pct(text):
    """Round the percentage in a 'count (percent)' cell, e.g. 30 (62.5) -> 30 (63).
    Only whole-cell count (percent) patterns are touched, never mean (SD) or other values."""
    m = re.fullmatch(r"(\s*\d[\d,\u2009]*\s*\(\s*)(\d{1,3}\.\d+)(\s*%?\s*\)\s*)", text)
    if not m:
        return text
    count = int(re.sub(r"[^\d]", "", m.group(1)))
    pct = Decimal(m.group(2))
    if pct > 100 or count == 0 and pct != 0:
        return text
    return f"{m.group(1)}{pct.quantize(Decimal('1'), rounding=ROUND_HALF_UP)}{m.group(3)}"


# ---------------- tracked replacement ----------------
class Ids:
    def __init__(self, start):
        self.n = start

    def next(self):
        self.n += 1
        return str(self.n)


def make_run(rpr, text, deleted=False):
    r = etree.Element(q("r"))
    if rpr is not None:
        r.append(copy.deepcopy(rpr))
    t = etree.SubElement(r, q("delText") if deleted else q("t"))
    t.text = text
    t.set(XML_SPACE, "preserve")
    return r


def replace_run_text(run, old, new, track, ids, author):
    """Replace the text of a single-text run, marking only the changed characters."""
    if not track:
        ts = run.findall(q("t"))
        ts[0].text = new
        ts[0].set(XML_SPACE, "preserve")
        for t in ts[1:]:
            run.remove(t)
        return
    rpr = run.find(q("rPr"))
    parent = run.getparent()
    pos = parent.index(run)
    pieces = []
    sm = difflib.SequenceMatcher(a=old, b=new, autojunk=False)
    for op, i1, i2, j1, j2 in sm.get_opcodes():
        if op == "equal":
            pieces.append(make_run(rpr, old[i1:i2]))
            continue
        if i2 > i1:
            d = etree.Element(q("del"), {q("id"): ids.next(), q("author"): author, q("date"): DATE})
            d.append(make_run(rpr, old[i1:i2], deleted=True))
            pieces.append(d)
        if j2 > j1:
            ins = etree.Element(q("ins"), {q("id"): ids.next(), q("author"): author, q("date"): DATE})
            ins.append(make_run(rpr, new[j1:j2]))
            pieces.append(ins)
    parent.remove(run)
    for k, el in enumerate(pieces):
        parent.insert(pos + k, el)


def merge_plain_runs(p):
    """Join adjacent runs with identical formatting (outside revisions) so numbers aren't split."""
    runs = [r for r in p.findall(q("r")) if r.find(q("t")) is not None and all(ch.tag in (q("rPr"), q("t")) for ch in r)]
    prev = None
    for r in runs:
        if prev is not None and r.getprevious() is prev:
            a = prev.find(q("rPr"))
            b = r.find(q("rPr"))
            sa = etree.tostring(a) if a is not None else b""
            sb = etree.tostring(b) if b is not None else b""
            if sa == sb:
                pt = prev.findall(q("t"))
                pt[-1].text = "".join(t.text or "" for t in pt) + "".join(t.text or "" for t in r.findall(q("t")))
                pt[-1].set(XML_SPACE, "preserve")
                for t in pt[:-1]:
                    prev.remove(t)
                p.remove(r)
                continue
        prev = r


def transform_cell(tc, funcs, track, ids, author, log, where):
    """Apply text fixes to plain runs in a cell. Runs inside existing tracked changes and runs
    holding tabs, breaks, fields, or drawings are left untouched and counted as skipped."""
    skipped = 0
    for p in tc.iter(q("p")):
        skipped += sum(1 for r in p.iter(q("r")) if in_revision(r, p))
        merge_plain_runs(p)
        for r in list(p.findall(q("r"))):
            ts = r.findall(q("t"))
            if not ts:
                continue
            if any(ch.tag not in (q("rPr"), q("t")) for ch in r):
                skipped += 1
                continue
            old = "".join(t.text or "" for t in ts)
            new = old
            for f in funcs:
                new = f(new)
            if new != old:
                replace_run_text(r, old, new, track, ids, author)
                log.append(f"| {where} | `{old.strip()}` | `{new.strip()}` |")
    return skipped


# ---------------- layout ----------------
def border(tag, val="single", sz="8"):
    el = etree.Element(q(tag))
    el.set(q("val"), val)
    if val != "nil":
        el.set(q("sz"), sz)
        el.set(q("space"), "0")
        el.set(q("color"), "000000")
    return el


def set_child(parent, tag, el, order_before=None):
    old = parent.find(q(tag))
    if old is not None:
        parent.replace(old, el)
    else:
        parent.append(el)


TABS_BEFORE = ("suppressAutoHyphens", "kinsoku", "wordWrap", "overflowPunct", "topLinePunct", "autoSpaceDE",
               "autoSpaceDN", "bidi", "adjustRightInd", "snapToGrid", "spacing", "ind", "contextualSpacing",
               "mirrorIndents", "suppressOverlap", "jc", "textDirection", "textAlignment", "textboxTightWrap",
               "outlineLvl", "divId", "cnfStyle", "rPr", "sectPr", "pPrChange")
# A number, a number with a parenthetical (mean (SD)), or a lone SE in parentheses: (0.03)
NUMERIC_CELL = re.compile(r'''(?:[−\-<>]?\s*(?=[\d., ]*\d)(?:\d[\d, ]*)?(?:\.\d+)?\*{0,3}(?:\s*[\(\[].*[\)\]])?|[\(\[]\s*[−\-]?(?=[\d.,]*\d)(?:\d[\d,]*)?(?:\.\d+)?\s*[\)\]]\*{0,3})\s*''')


def decimal_align(tbl, log, label):
    """Put a decimal tab in each numeric data cell so values line up on the decimal point."""
    n, skipped_int = 0, 0
    rows = tbl.findall(q("tr"))
    grid = [int(g.get(q("w"), 0)) for g in tbl.findall(f"{q('tblGrid')}/{q('gridCol')}")]
    # one tab position per column, so every value in a column lines up; move it left of
    # center when values in that column carry a trailing parenthetical, e.g. 74.2 (6.8)
    trailing = set()
    for ri, tr in enumerate(rows[1:], 1):
        for ci, tc in enumerate(tr.findall(q("tc"))):
            txt = cell_text(tc).strip()
            if ci and NUMERIC_CELL.fullmatch(txt or "x") and re.search(r"\d\S*\s*[\(\[]", txt):
                trailing.add(ci)
    for ri, tr in enumerate(rows):
        if ri == 0:
            continue
        for ci, tc in enumerate(tr.findall(q("tc"))):
            if ci == 0 or not NUMERIC_CELL.fullmatch(cell_text(tc).strip() or "x"):
                continue
            if re.match(r"[\u2212\-<>]?\s*\d[\d,\u2009]*\s*[\(\[][^\)\]]*\.", cell_text(tc).strip()):
                # e.g. 721 (69.9): a decimal tab would align on the percentage's point, not the count
                skipped_int += 1
                continue
            tcw = tc.find(f"{q('tcPr')}/{q('tcW')}")
            width = int(tcw.get(q("w"), 0)) if tcw is not None and tcw.get(q("type")) == "dxa" else (grid[ci] if ci < len(grid) else 1440)
            txt = cell_text(tc).strip()
            # put the decimal point a little left of center when a parenthetical follows
            pos = max(360, int(width * (0.40 if ci in trailing else 0.50)))
            for p in tc.findall(q("p")):
                ppr = p.find(q("pPr"))
                if ppr is None:
                    ppr = etree.Element(q("pPr"))
                    p.insert(0, ppr)
                old = ppr.find(q("tabs"))
                if old is not None:
                    ppr.remove(old)
                tabs = etree.Element(q("tabs"))
                tab = etree.SubElement(tabs, q("tab"))
                tab.set(q("val"), "decimal")
                tab.set(q("pos"), str(pos))
                anchor = None
                for t in TABS_BEFORE:
                    anchor = ppr.find(q(t))
                    if anchor is not None:
                        break
                if anchor is not None:
                    anchor.addprevious(tabs)
                else:
                    ppr.append(tabs)
                jc = ppr.find(q("jc"))
                if jc is not None:
                    jc.set(q("val"), "left")
            n += 1
    log.append(f"- {n} numeric cell(s) aligned on the decimal point (decimal tab)")
    if skipped_int:
        log.append(f"- {skipped_int} cell(s) like \"721 (69.9)\" left as they were: a decimal tab would line up the percentage's decimal point instead of the count. Consider separate n and % columns, or align these by hand.")


def format_layout(tbl, style, log, label):
    changes = []
    tblpr = tbl.find(q("tblPr"))
    if tblpr is None:
        tblpr = etree.SubElement(tbl, q("tblPr"))
        tbl.insert(0, tblpr)
    tb = etree.Element(q("tblBorders"))
    for side, val in (("top", "single"), ("left", "nil"), ("bottom", "single"), ("right", "nil"),
                      ("insideH", "nil"), ("insideV", "nil")):
        tb.append(border(side, val))
    old = tblpr.find(q("tblBorders"))
    # schema order inside tblPr: tblStyle, ..., tblW, jc, ..., tblBorders, shd, tblLayout, tblCellMar, tblLook
    if old is not None:
        tblpr.replace(old, tb)
    else:
        anchor = None
        for t in ("shd", "tblLayout", "tblCellMar", "tblLook", "tblCaption", "tblDescription"):
            anchor = tblpr.find(q(t))
            if anchor is not None:
                break
        if anchor is not None:
            anchor.addprevious(tb)
        else:
            tblpr.append(tb)
    changes.append("borders set to horizontal rules only (top, below header, bottom)")

    rows = tbl.findall(q("tr"))
    n_shade = n_color = n_side = 0
    for ri, tr in enumerate(rows):
        for ci, tc in enumerate(tr.findall(q("tc"))):
            tcpr = tc.find(q("tcPr"))
            if tcpr is None:
                tcpr = etree.Element(q("tcPr"))
                tc.insert(0, tcpr)
            shd = tcpr.find(q("shd"))
            if shd is not None and (shd.get(q("fill")) or "auto").lower() not in ("auto", "ffffff"):
                tcpr.remove(shd)
                n_shade += 1
            tcb = tcpr.find(q("tcBorders"))
            if tcb is not None:
                for side in ("left", "right", "start", "end", "insideV", "insideH", "top", "bottom", "tl2br", "tr2bl"):
                    el = tcb.find(q(side))
                    if el is not None:
                        tcb.remove(el)
                        n_side += 1
            if ri == 0:
                if tcb is None:
                    tcb = etree.Element(q("tcBorders"))
                    # tcBorders goes after tcW/gridSpan/vMerge, before shd/vAlign
                    anchor = None
                    for t in ("shd", "noWrap", "tcMar", "textDirection", "tcFitText", "vAlign", "hideMark"):
                        anchor = tcpr.find(q(t))
                        if anchor is not None:
                            break
                    if anchor is not None:
                        anchor.addprevious(tcb)
                    else:
                        tcpr.append(tcb)
                tcb.append(border("bottom"))
            elif tcb is not None and len(tcb) == 0:
                tcpr.remove(tcb)
            for p in tc.iter(q("p")):
                ppr = p.find(q("pPr"))
                if ppr is not None and ppr.find(q("shd")) is not None:
                    ppr.remove(ppr.find(q("shd")))
                    n_shade += 1
                for rpr in p.iter(q("rPr")):
                    for tag in ("color", "highlight", "shd"):
                        el = rpr.find(q(tag))
                        if el is not None and (tag != "color" or (el.get(q("val")) or "auto").lower() not in ("auto", "000000")):
                            rpr.remove(el)
                            n_color += 1
                if style == "apa":
                    if ppr is None:
                        ppr = etree.Element(q("pPr"))
                        p.insert(0, ppr)
                    jc = ppr.find(q("jc"))
                    want = "left" if ci == 0 else "center"
                    if jc is None:
                        jc = etree.Element(q("jc"))
                        # jc comes late in pPr; before rPr/sectPr/pPrChange
                        anchor = None
                        for t in ("textDirection", "textAlignment", "textboxTightWrap", "outlineLvl", "divId", "cnfStyle", "rPr", "sectPr", "pPrChange"):
                            anchor = ppr.find(q(t))
                            if anchor is not None:
                                break
                        if anchor is not None:
                            anchor.addprevious(jc)
                        else:
                            ppr.append(jc)
                    jc.set(q("val"), want)
    if n_shade:
        changes.append(f"{n_shade} shading setting(s) removed")
    if n_color:
        changes.append(f"{n_color} text color/highlight setting(s) removed")
    if n_side:
        changes.append(f"{n_side} cell-level border(s) removed")
    if style == "apa":
        changes.append("stub column left-aligned, other cells centered")
    if rows:
        trpr = rows[0].find(q("trPr"))
        if trpr is None:
            trpr = etree.Element(q("trPr"))
            anchor = rows[0].find(q("tblPrEx"))
            if anchor is not None:
                anchor.addnext(trpr)
            else:
                rows[0].insert(0, trpr)
        if trpr.find(q("tblHeader")) is None:
            th = etree.Element(q("tblHeader"))
            anchor = None
            for t in ("ins", "del", "trPrChange"):
                anchor = trpr.find(q(t))
                if anchor is not None:
                    break
            if anchor is not None:
                anchor.addprevious(th)
            else:
                trpr.append(th)
            changes.append("header row set to repeat on each page")
    log.append(f"\n**{label}: layout**\n")
    for c in changes:
        log.append(f"- {c}")


def main():
    global etree
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("path")
    ap.add_argument("--style", choices=["ama", "apa", "asa", "nature"], required=True,
                    help="nature = Nature Portfolio: P values keep the leading zero (P < 0.001), commas in thousands")
    ap.add_argument("--decimal-align", action="store_true")
    ap.add_argument("-o", "--output", required=True)
    ap.add_argument("--round-small-pct", action="store_true")
    ap.add_argument("--include-supplement", action="store_true")
    ap.add_argument("--no-track", action="store_true")
    ap.add_argument("--author", default="Table formatter")
    a = ap.parse_args()
    from lxml import etree as _et
    etree = _et
    src, dst = Path(a.path), Path(a.output)
    if src.resolve() == dst.resolve():
        sys.exit("Output must be a different file; the original is never overwritten.")
    with zipfile.ZipFile(src) as z:
        xml = z.read("word/document.xml")
    root = etree.fromstring(xml)
    ids = Ids(max([int(x) for x in re.findall(rb'w:id="(\d+)"', xml)] or [0]) + 1000)
    body = root.find(q("body"))

    items = []

    def walk(node):
        for ch in node:
            if ch.tag == q("p"):
                items.append(("p", ch))
            elif ch.tag == q("tbl"):
                items.append(("tbl", ch))
            elif ch.tag == q("sdt"):
                c = ch.find(q("sdtContent"))
                if c is not None:
                    walk(c)
    walk(body)

    how = "applied directly" if a.no_track else 'tracked changes by "' + a.author + '"'
    log = [f"# Table formatting change log ({a.style.upper()} style)\n",
           f"Source: `{src.name}`  \nOutput: `{dst.name}`  \nText changes are {how}; layout changes are applied directly and listed below.\n"]
    in_supp, last_title, n_done, skipped_total = False, None, 0, 0
    for kind, node in items:
        if kind == "p":
            t = "".join(x.text or "" for x in node.iter(q("t"))).strip()
            if re.fullmatch(r"(supplement(ary|al)?( material| online content)?( \d+)?|emethods|eappendix)", t, re.I):
                in_supp = True
            if re.match(CAPTION_RE, t):
                last_title = t[:60]
            continue
        if in_supp and not a.include_supplement:
            continue
        n_done += 1
        label = last_title or f"Table {n_done}"
        format_layout(node, a.style, log, label)
        if a.decimal_align:
            decimal_align(node, log, label)
        rows = node.findall(q("tr"))
        header = [cell_text(tc).strip() for tc in rows[0].findall(q("tc"))] if rows else []
        pcols = {j for j, h in enumerate(header) if PVAL_COL.match(h)}
        col_n = {}
        for j, h in enumerate(header):
            m = re.search(r"\b[nN]\s*=\s*([\d,  ]+)", h)
            if m:
                col_n[j] = int(re.sub(r"[^\d]", "", m.group(1)))
        for r in rows[1:4]:
            tcs = r.findall(q("tc"))
            if tcs and re.match(r"(number of participants|no\. of participants|^n$|total)", cell_text(tcs[0]).strip(), re.I):
                for j, tc in enumerate(tcs[1:], start=1):
                    m = re.fullmatch(r"\s*([\d,]+)\s*", cell_text(tc))
                    if m and j not in col_n:
                        col_n[j] = int(m.group(1).replace(",", ""))
        log.append(f"\n**{label}: text**\n\n| Cell | Before | After |\n|---|---|---|")
        before = len(log)
        for ri, tr in enumerate(rows):
            tcs = tr.findall(q("tc"))
            stub = cell_text(tcs[0]).strip()[:30] if tcs else ""
            for ci, tc in enumerate(tcs):
                if ci == 0:
                    continue  # stub labels are words, leave them
                funcs = []
                if ri == 0:
                    funcs.append(lambda s: fix_separators(s, a.style))
                else:
                    if ci in pcols:
                        funcs.append(lambda s: fix_p(s, a.style))
                    else:
                        funcs.append(fix_minus)
                        funcs.append(lambda s: fix_separators(s, a.style))
                        if a.round_small_pct and a.style == "ama" and col_n.get(ci, 1000) < 100:
                            funcs.append(round_pct)
                where = f"{stub or 'header'} / {header[ci][:25] if ci < len(header) else ci + 1}"
                skipped_total += transform_cell(tc, funcs, not a.no_track, ids, a.author, log, where)
        if len(log) == before:
            log.append("| (no text changes) | | |")

    if n_done == 0:
        sys.exit("No tables found to format.")
    if skipped_total:
        log.append(f"\n> {skipped_total} run(s) were left as they are because they sit inside existing tracked changes or contain tabs, line breaks, or fields. Accept or reject earlier changes and fix tab-aligned cells, then run again for a complete pass.")
    log.append("\nNot changed by this tool (review by hand): ± (use mean (SD) or separate M and SD columns), decimal places other than the opt-in rounding, P values with more than 3 decimals, footnote markers, titles, and notes.")

    tmp = Path(tempfile.mkdtemp())
    with zipfile.ZipFile(src) as zin, zipfile.ZipFile(tmp / "out.docx", "w", zipfile.ZIP_DEFLATED) as zout:
        for item in zin.infolist():
            data = zin.read(item.filename)
            if item.filename == "word/document.xml":
                data = etree.tostring(root, xml_declaration=True, encoding="UTF-8", standalone=True)
            zout.writestr(item, data)
    shutil.move(str(tmp / "out.docx"), dst)
    log_path = dst.with_suffix(".changes.md")
    log_path.write_text("\n".join(log) + "\n", encoding="utf8")
    n_text = sum(1 for line in log if line.startswith("| ") and "(no text changes)" not in line and "Cell |" not in line and not line.startswith("|---"))
    print(f"Formatted {n_done} table(s): {n_text} text change(s){' (tracked)' if not a.no_track else ''} plus layout changes.")
    print(f"Output: {dst}\nChange log: {log_path}")


if __name__ == "__main__":
    main()
```
