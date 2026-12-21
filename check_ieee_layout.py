"""Layout checker for IEEE T-ITS (IEEEtran two-column) manuscripts.

Usage: python check_ieee_layout.py [PATH ...]   (files or directories; default: cwd)
Exit code 1 when any violation is found.
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

MIN_WORDS_BETWEEN_FLOATS = 250
MAX_PARAGRAPH_WORDS = 200
FLOAT_RE = re.compile(r"\\begin\{(figure\*?|table\*?)\}(\[[^\]]*\])?(.*?)\\end\{\1\}", re.S)
GRAPHICS_RE = re.compile(r"\\includegraphics(\[[^\]]*\])?\{([^}]*)\}")
SKIP_DIRS = {".git", ".venv", "node_modules", "__pycache__", "build"}


def strip_comments(text: str) -> str:
    return re.sub(r"(?<!\\)%.*", "", text)


def count_words(chunk: str) -> int:
    chunk = re.sub(r"\\begin\{(equation|align|eqnarray|IEEEeqnarray)\*?\}.*?\\end\{\1\*?\}", " ", chunk, flags=re.S)
    chunk = re.sub(r"\$[^$]*\$", " ", chunk)
    chunk = re.sub(r"\\[a-zA-Z]+\*?(\[[^\]]*\])?(\{[^}]*\})?", " ", chunk)
    return len(re.findall(r"[A-Za-z]{2,}", chunk))


def line_of(text: str, pos: int) -> int:
    return text.count("\n", 0, pos) + 1


def check_file(path: Path) -> list[str]:
    errors: list[str] = []
    text = strip_comments(path.read_text(encoding="utf-8", errors="replace"))
    if "\\documentclass" not in text and "\\begin{figure" not in text and "\\begin{table" not in text:
        return errors
    floats = list(FLOAT_RE.finditer(text))
    for prev, nxt in zip(floats, floats[1:]):
        words = count_words(text[prev.end():nxt.start()])
        if words < MIN_WORDS_BETWEEN_FLOATS:
            errors.append(f"{path}:{line_of(text, nxt.start())} only {words} words between consecutive floats (need >= {MIN_WORDS_BETWEEN_FLOATS})")
    for m in floats:
        env, spec = m.group(1), m.group(2) or ""
        wide = env.endswith("*")
        want = "[!t]" if wide else "[!tb]"
        if spec != want:
            errors.append(f"{path}:{line_of(text, m.start())} {env} placement {spec or '(none)'} should be {want}")
        body = m.group(3)
        for g in GRAPHICS_RE.finditer(body):
            opts = g.group(1) or ""
            if "height=" not in opts or "keepaspectratio" not in opts:
                errors.append(f"{path}:{line_of(text, m.start())} \\includegraphics{{{g.group(2)}}} needs height cap + keepaspectratio")
        if env.startswith("table") and body.count("\\\\") > 14:
            errors.append(f"{path}:{line_of(text, m.start())} table has {body.count(chr(92) * 2)} rows; split above ~14")
    if "\\documentclass" in text:
        for cmd in ("topfraction", "bottomfraction", "textfraction", "floatpagefraction"):
            if f"\\{cmd}" not in text:
                errors.append(f"{path}: missing \\renewcommand{{\\{cmd}}} in preamble")
    body = re.sub(r"\\begin\{(figure|table)\*?\}.*?\\end\{\1\*?\}", " ", text, flags=re.S)
    for para in re.split(r"\n\s*\n", body):
        if para.lstrip().startswith("\\") and "\n" not in para.strip():
            continue
        words = count_words(para)
        if words > MAX_PARAGRAPH_WORDS:
            errors.append(f"{path}:{line_of(text, text.find(para.strip()[:40]))} paragraph has {words} words (split above {MAX_PARAGRAPH_WORDS})")
    return errors


def collect(args: list[str]) -> list[Path]:
    files: list[Path] = []
    for a in args or ["."]:
        p = Path(a)
        if p.is_dir():
            files += [f for f in sorted(p.rglob("*.tex")) if not SKIP_DIRS & set(f.parts)]
        elif p.suffix == ".tex":
            files.append(p)
    return files


def main() -> int:
    errors: list[str] = []
    for f in collect(sys.argv[1:]):
        errors += check_file(f)
    if errors:
        print("LAYOUT VIOLATIONS FOUND:")
        for e in errors:
            print(" -", e)
        return 1
    print("PASS: All IEEE T-ITS float spacing and height rules satisfied.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
