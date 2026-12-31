# Third-party skills

Copies of two manuscript-formatting skill sets written by other people. They are not part of
scholar-studio's gates and are not covered by its tests.

| Folder | Source | Commit | Author | Licence | What is here |
|---|---|---|---|---|---|
| [journal-manuscript-prep](journal-manuscript-prep) | https://github.com/JYU-412/Academic-paper-formatting-skill | 8f3df9b | Jiao Yu | MIT, see its `LICENSE` | Four skills (GSA, JAMA, Nature, sociology journals), scripts, README |
| [manuscript-formatter](manuscript-formatter) | https://github.com/maxwell2732/my-submission-formatting-agent | 2937ff7 | Chen Zhu | MIT, as stated in its README (no `LICENSE` file upstream) | `/format-manuscript`, `/parse-guidelines`, `/validate-compliance`, their agents, scripts and guideline files |

The upstream READMEs are copied unchanged, so they also describe files that were not copied
(examples, release zips, hooks, settings, templates).

## Use

- **journal-manuscript-prep**: copy one folder from `journal-manuscript-prep/skills/` into
  `~/.claude/skills/`. The .docx scripts need `lxml`.
- **manuscript-formatter**: run Claude Code from inside `manuscript-formatter/` so that its
  commands, agents and relative paths resolve. It needs `pandoc` and `PyYAML`. Before the first
  export, create the Word reference file:

  ```bash
  mkdir -p templates manuscripts
  pandoc -o templates/reference.docx --print-default-data-file reference.docx
  ```
