Read docs/ieee-tits-layout.md and run `python check_ieee_layout.py .` to detect every stacked float, missing height cap, bad placement specifier and over-long text stretch across all .tex files.
Fix every violation by:
1. Ensuring main.tex sets `\renewcommand{\topfraction}{0.85}`, `\renewcommand{\bottomfraction}{0.50}`, `\renewcommand{\textfraction}{0.15}` and `\renewcommand{\floatpagefraction}{0.85}` before `\begin{document}`.
2. Adding `height=0.30\textheight, keepaspectratio` (single column) or `height=0.34\textheight, keepaspectratio` (double column) to every `\includegraphics` call.
3. Changing single-column float flags to `[!tb]` and double-column flags to `[!t]`.
4. Redistributing figure and table blocks so at least 250 words (aim for 600) of analytical prose separate every float.
5. Writing any missing 120-180 word analytical paragraph that explains the quantitative trend and the system mechanism behind each figure and table. Never change numbers, citations, labels or equations, and never invent results.
Re-run `python check_ieee_layout.py .` until zero errors remain, then run `python cli.py check` as usual.
