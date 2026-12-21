# IEEE Transactions on Intelligent Transportation Systems (T-ITS) layout rules

Apply these when the target venue is T-ITS (ISSN 1524-9050) or another IEEEtran two-column
journal. They override the generic `[htbp]` float rule in `CLAUDE.md` for those venues.
Check with `python check_ieee_layout.py <dir or .tex files>`.

## 1. Anti-stacking and float separation (critical)

- Never place two `figure`, `figure*`, `table` or `table*` blocks consecutively without
  analytical prose between them.
- Space consecutive floats by 600-800 words (minimum 250 words, two full paragraphs) so visuals
  spread over every 1-1.5 pages instead of landing on float-only pages.
- Every figure and table is followed by a 120-180 word analytical paragraph that explains why the
  trend occurs and ties the metrics to system mechanisms. Do not restate table values.
- Cite Fig. X or Table Y in the prose at least one paragraph (8-12 lines) before the float block.

## 2. Preventing float backlogs

- Placement: `[!tb]` for single-column floats, `[!t]` for two-column spans (`figure*`,
  `table*`). Never `[h]`, `[H]` or `[htbp]`.
- Height caps on every `\includegraphics`:
  - single column: `width=0.95\columnwidth, height=0.30\textheight, keepaspectratio`
  - double column: `width=0.92\textwidth, height=0.34\textheight, keepaspectratio`
- Keep tables under 0.42\textheight (about 12-14 rows). Split larger ones into two tables
  separated by 250+ words of analysis.
- Place `figure*[!t]` blocks one or two paragraphs earlier in the .tex than where they should
  appear, because IEEEtran renders them at the top of the next page.
- Preamble, before `\begin{document}`: `\renewcommand{\topfraction}{0.85}`,
  `\renewcommand{\bottomfraction}{0.50}`, `\renewcommand{\textfraction}{0.15}`,
  `\renewcommand{\floatpagefraction}{0.85}`.

## 3. Paragraph and section pacing

- Paragraphs of 100-180 words (4-7 sentences). Split anything over 200 words.
- Each `\subsection` holds 2-4 paragraphs (250-550 words).
- Run `python check_ieee_layout.py` before finishing any .tex edit.
