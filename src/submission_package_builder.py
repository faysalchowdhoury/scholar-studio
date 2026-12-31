"""2026 journal submission package: declarations, highlights, graphical abstract, bios, cover letter.

Input is a ``submission.json`` (see ``examples/demo/submission.json``). The builder never invents
facts: a declaration whose source field is missing is emitted as a ``[TODO: ...]`` marker and
reported as a finding, and statements such as "no competing interests" are only written when the
JSON says ``"none"`` explicitly.

Outputs (``outputs/submission/<slug>/``): ``declarations.md`` / ``declarations.tex``,
``highlights.txt`` (3-5 bullets, <= 85 characters each, no abbreviations),
``graphical_abstract.png``/``.pdf`` (exact 1328 x 531 aspect, >= 1328 x 531 px),
``biographies.tex`` (IEEE), ``cover_letter.md``/``.tex``, the manuscript files, ``manifest.json``
and a ``.zip`` that must stay under the preset's package limit (40 MB by default).
"""

from __future__ import annotations

import json
import re
import shutil
import zipfile
from datetime import date
from pathlib import Path

from studio_common import GITHUB_USER, OUTPUTS, GateResult, Issue, write_json

CREDIT_ROLES = (
    "Conceptualization", "Data curation", "Formal analysis", "Funding acquisition",
    "Investigation", "Methodology", "Project administration", "Resources", "Software",
    "Supervision", "Validation", "Visualization", "Writing – original draft",
    "Writing – review & editing",
)
_CREDIT_NORM = {re.sub(r"[^a-z]", "", r.lower()): r for r in CREDIT_ROLES}
HIGHLIGHT_MAX = 85
GA_W, GA_H = 1328, 531
ABBREV = re.compile(r"\b(?:[A-Z]{2,}[a-z]?s?|[A-Za-z]*\d+[A-Za-z]+[A-Za-z\d]*|[A-Za-z]+\d+[A-Za-z]*)\b")
TODO = "[TODO: {}]"


def _todo(gate: GateResult, sev: str, rule: str, what: str) -> str:
    gate.issues.append(Issue(sev, rule, what))
    return TODO.format(what)


# ------------------------------------------------------------------------ declarations

def credit_statement(authors: list[dict], gate: GateResult) -> str:
    parts = []
    for a in authors:
        roles = []
        for r in a.get("credit", []):
            key = re.sub(r"[^a-z]", "", r.lower())
            if key in _CREDIT_NORM:
                roles.append(_CREDIT_NORM[key])
            else:
                gate.issues.append(Issue("HIGH", "credit-role", f"{a['name']}: '{r}' is not a "
                                         "CRediT role"))
        if not roles:
            roles = [_todo(gate, "HIGH", "credit-missing", f"CRediT roles for {a['name']}")]
        parts.append(f"**{a['name']}:** " + ", ".join(roles) + ".")
    return " ".join(parts)


def availability(sub: dict, gate: GateResult) -> tuple[str, str]:
    repos = sub.get("repos", [])
    if repos:
        links = [f"https://github.com/{r if '/' in r else f'{GITHUB_USER}/{r}'}" for r in repos]
        code = ("The code that supports the findings of this study is openly available at "
                + ", ".join(links) + ".")
    elif sub.get("code_statement"):
        code = sub["code_statement"]
    else:
        code = _todo(gate, "MEDIUM", "code-availability", "code availability statement or repos")
    d = sub.get("data", {})
    if d.get("statement"):
        data = d["statement"]
    elif d.get("datasets"):
        items = [f"{x['name']} ({x['url']})" if x.get("url") else x["name"] for x in d["datasets"]]
        data = "The data analysed in this study are available from " + "; ".join(items) + "."
    else:
        data = _todo(gate, "MEDIUM", "data-availability", "data availability statement")
    return data, code


def competing(sub: dict, gate: GateResult) -> str:
    v = sub.get("competing_interests")
    if isinstance(v, str) and v.strip().lower() == "none":
        return ("The authors declare that they have no known competing financial interests or "
                "personal relationships that could have appeared to influence the work reported "
                "in this paper.")
    return v or _todo(gate, "HIGH", "competing-interests", "competing interests ('none' or text)")


def funding(sub: dict, gate: GateResult) -> str:
    v = sub.get("funding")
    if isinstance(v, str) and v.strip().lower() == "none":
        return ("This research did not receive any specific grant from funding agencies in the "
                "public, commercial, or not-for-profit sectors.")
    if isinstance(v, list) and v:
        return "This work was supported by " + "; ".join(
            f"{f['funder']}" + (f" (grant {f['grant']})" if f.get("grant") else "") for f in v) + "."
    return v or _todo(gate, "HIGH", "funding", "funding statement ('none', text or list)")


GRAMMAR_ONLY_DISCLOSURE = (
    "During the preparation of this manuscript, the authors used a grammar-checking tool to review "
    "grammar, spelling, punctuation, and writing style. The authors reviewed the suggested "
    "corrections and take full responsibility for the final content.")


LANGUAGE_EDITING_DISCLOSURE = (
    "During the preparation of this manuscript, the authors used an AI-assisted tool to improve "
    "language and readability. The authors reviewed and edited the content as needed and take full "
    "responsibility for the final content.")


def ai_disclosure(sub: dict, gate: GateResult) -> str:
    v = sub.get("ai_disclosure")
    if isinstance(v, str) and v.strip().lower() == "none":
        return ("The authors did not use generative AI or AI-assisted technologies in the "
                "preparation of this work.")
    if isinstance(v, str) and v.strip().lower() == "grammar-only":
        return GRAMMAR_ONLY_DISCLOSURE
    if isinstance(v, str) and v.strip().lower() == "language-editing":
        return LANGUAGE_EDITING_DISCLOSURE
    if isinstance(v, dict) and v.get("tool"):
        return (f"During the preparation of this work the author(s) used {v['tool']} in order to "
                f"{v.get('purpose', 'improve the language of the manuscript')}. After using this "
                "tool/service, the author(s) reviewed and edited the content as needed and take(s)"
                " full responsibility for the content of the published article.")
    return _todo(gate, "HIGH", "ai-disclosure", "generative AI disclosure ('none', 'grammar-only', "
                 "'language-editing' or {tool, purpose})")


def declarations(sub: dict, gate: GateResult) -> dict[str, str]:
    data, code = availability(sub, gate)
    return {"CRediT authorship contribution statement": credit_statement(sub["authors"], gate),
            "Data availability": data, "Code availability": code,
            "Declaration of competing interest": competing(sub, gate),
            "Funding": funding(sub, gate),
            "Declaration of generative AI and AI-assisted technologies in the writing process":
                ai_disclosure(sub, gate)}


def _md_to_tex(s: str) -> str:
    s = re.sub(r"\*\*(.+?)\*\*", r"\\textbf{\1}", s)
    for a, b in (("&", r"\&"), ("%", r"\%"), ("_", r"\_"), ("#", r"\#"), ("–", "--")):
        s = s.replace(a, b)
    return re.sub(r"(https?://\S+?)([.;,]?)(?=\s|$)", r"\\url{\1}\2", s)


# -------------------------------------------------------------------------- highlights

_TIGHTEN = ((r"\bin order to\b", "to"), (r"\ba novel\b", "a new"), (r"\bthat is\b ", ""),
            (r"\bsignificantly\b ", ""), (r"\bthe proposed\b", "our"), (r"\bdemonstrates?\b",
                                                                        "shows"),
            (r"\butiliz(e|es|ing)\b", r"us\1"), (r"\s+", " "))


def tighten(h: str) -> str:
    out = h.strip().rstrip(".")
    for pat, rep in _TIGHTEN:
        if len(out) <= HIGHLIGHT_MAX and pat != r"\s+":
            continue
        out = re.sub(pat, rep, out, flags=re.I)
    return out.strip()


def check_highlights(items: list[str], gate: GateResult) -> list[str]:
    out = []
    if not 3 <= len(items) <= 5:
        gate.issues.append(Issue("HIGH", "highlight-count", f"{len(items)} highlights; Elsevier "
                                 "requires 3-5"))
    for i, h in enumerate(items, 1):
        t = tighten(h)
        if len(t) > HIGHLIGHT_MAX:
            gate.issues.append(Issue("HIGH", "highlight-length", f"#{i} has {len(t)} characters "
                                     f"> {HIGHLIGHT_MAX}", target=t))
        ab = ABBREV.findall(t)
        if ab:
            gate.issues.append(Issue("HIGH", "highlight-abbreviation", f"#{i} uses "
                                     f"abbreviation(s) {sorted(set(ab))}; spell them out",
                                     target=t))
        out.append(t)
    return out


# ---------------------------------------------------------------------- graphical abstract

def graphical_abstract(sub: dict, out_dir: Path, gate: GateResult) -> list[Path]:
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.image as mpimg
    import matplotlib.pyplot as plt

    ga = sub.get("graphical_abstract") or {}
    src = None
    if ga.get("spec"):
        import modern_architecture_renderer as mar

        spec = {**ga["spec"], "name": "ga_panel", "width": GA_W / 300}
        spec.pop("panel_b", None)
        res = mar.render(spec, out_dir / "_ga", dpi=300, formats=("png",))
        src = res.paths["png"]
    elif ga.get("image"):
        src = Path(ga["image"])
        if not src.is_absolute():
            src = Path(sub.get("_base", ".")) / src
    if not src or not Path(src).exists():
        gate.issues.append(Issue("MEDIUM", "graphical-abstract", "no graphical_abstract spec or "
                                 "image given; skipped"))
        return []
    scale = 2  # 2656 x 1062 px: exact ratio, comfortably above the minimum
    fig = plt.figure(figsize=(GA_W * scale / 300, GA_H * scale / 300), dpi=300, facecolor="white")
    ax = fig.add_axes((0.02, 0.04, 0.96, 0.92))
    ax.imshow(mpimg.imread(str(src)))
    ax.axis("off")
    paths = []
    for ext in ("png", "pdf"):
        p = out_dir / f"graphical_abstract.{ext}"
        fig.savefig(p, dpi=300, facecolor="white")
        paths.append(p)
    plt.close(fig)
    shutil.rmtree(out_dir / "_ga", ignore_errors=True)
    h, w = mpimg.imread(str(paths[0])).shape[:2]
    if w < GA_W or h < GA_H or abs(w / h - GA_W / GA_H) > 0.01:
        gate.issues.append(Issue("HIGH", "graphical-abstract-size", f"{w}x{h} px does not match "
                                 f"{GA_W}x{GA_H} ratio"))
    return paths


# --------------------------------------------------------------------------------- bios

def ieee_bio(a: dict, gate: GateResult) -> str:
    sents = []
    for d in a.get("degrees", []):
        sents.append(f"received the {d['degree']} degree" + (f" in {d['field']}" if d.get("field")
                                                             else "") +
                     f" from {d['institution']}" + (f" in {d['year']}" if d.get("year") else ""))
    name = a["name"]
    body = f"{name} " + (", and ".join(sents) if sents else
                         _todo(gate, "MEDIUM", "bio-degrees", f"degrees for {name}")) + "."
    if a.get("position"):
        body += f" {a.get('short_name', name.split()[-1])} is currently {a['position']}."
    if a.get("interests"):
        body += " Research interests include " + ", ".join(a["interests"][:-1]) + \
                (", and " if len(a["interests"]) > 1 else "") + a["interests"][-1] + "."
    photo = a.get("photo")
    if photo:
        return (f"\\begin{{IEEEbiography}}[{{\\includegraphics[width=1in,height=1.25in,clip,"
                f"keepaspectratio]{{{photo}}}}}]{{{name}}}\n{body}\n\\end{{IEEEbiography}}")
    return f"\\begin{{IEEEbiographynophoto}}{{{name}}}\n{body}\n\\end{{IEEEbiographynophoto}}"


# -------------------------------------------------------------------------- cover letter

def cover_letter(sub: dict, decl: dict, gate: GateResult) -> str:
    j = sub.get("journal", {})
    corr = next((a for a in sub["authors"] if a.get("corresponding")), sub["authors"][0])
    summary = sub.get("summary") or _todo(gate, "HIGH", "cover-summary", "2-3 sentence summary")
    novelty = sub.get("novelty") or [_todo(gate, "MEDIUM", "cover-novelty", "novelty points")]
    fit = sub.get("fit") or _todo(gate, "MEDIUM", "cover-fit", "why this journal")
    lines = [date.today().strftime("%B %d, %Y"), "",
             f"Dear {j.get('editor', 'Editor')},", "",
             f"We submit the manuscript \"{sub['title']}\" for consideration as "
             f"{sub.get('article_type', 'a research article')} in {j.get('name', '[journal]')}.",
             "", summary, "", "The main contributions are:"]
    lines += [f"- {n}" for n in novelty]
    lines += ["", fit, "",
              "This manuscript is original, has not been published, and is not under "
              "consideration elsewhere. All authors approved the submission.",
              decl["Declaration of competing interest"], ""]
    if sub.get("suggested_reviewers"):
        lines.append("Suggested reviewers:")
        lines += [f"- {r['name']}, {r.get('affiliation', '')}" for r in sub["suggested_reviewers"]]
        lines.append("")
    lines += ["Sincerely,", "", corr["name"],
              *(f for f in [corr.get("affiliation_text", ""), corr.get("email", "")] if f)]
    text = "\n".join(lines) + "\n"
    try:
        from stylometric_humanizer import score_text

        score = score_text(text, "md")[0]
        gate.metrics["cover_letter_style"] = score
    except Exception:  # noqa: BLE001
        pass
    return text


# ------------------------------------------------------------------------------- build

def slug(s: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", s.lower()).strip("-")[:60] or "submission"


def build(submission_json: str | Path, out_root: str | Path | None = None,
          preset: str | None = None) -> tuple[Path, GateResult]:
    sp = Path(submission_json)
    sub = json.loads(sp.read_text(encoding="utf-8"))
    base = sp.parent
    sub["_base"] = str(base)
    gate = GateResult("submission_package")
    out = Path(out_root or OUTPUTS / "submission") / slug(sub["title"])
    if out.exists():
        shutil.rmtree(out)
    out.mkdir(parents=True)
    preset_key = preset or sub.get("journal", {}).get("preset", "elsevier")

    decl = declarations(sub, gate)
    md = "\n\n".join(f"## {k}\n\n{v}" for k, v in decl.items())
    (out / "declarations.md").write_text("# Declarations\n\n" + md + "\n", encoding="utf-8")
    (out / "declarations.tex").write_text("\n\n".join(
        f"\\section*{{{k}}}\n{_md_to_tex(v)}" for k, v in decl.items()) + "\n", encoding="utf-8")

    if sub.get("highlights") is not None or preset_key == "elsevier":
        hl = check_highlights(sub.get("highlights", []), gate)
        (out / "highlights.txt").write_text("\n".join(f"• {h}" for h in hl) + "\n",
                                            encoding="utf-8")
    if sub.get("graphical_abstract") or preset_key == "elsevier":
        graphical_abstract(sub, out, gate)
    if preset_key == "ieee" or sub.get("biographies"):
        bios = [ieee_bio(a, gate) for a in sub["authors"]]
        (out / "biographies.tex").write_text("\n\n".join(bios) + "\n", encoding="utf-8")
    letter = cover_letter(sub, decl, gate)
    (out / "cover_letter.md").write_text(letter, encoding="utf-8")
    (out / "cover_letter.tex").write_text(
        "\\documentclass[11pt]{letter}\n\\usepackage{newtxtext}\n\\usepackage[margin=1in]"
        "{geometry}\n\\usepackage{url}\n\\begin{document}\n\\begin{letter}{}\n\\opening{}\n"
        + _md_to_tex(letter).replace("\n- ", "\n\\textbullet\\ ").replace("\n", "\n\n")
        + "\n\\end{letter}\n\\end{document}\n", encoding="utf-8")

    ms = out / "manuscript"
    ms.mkdir()
    for key in ("manuscript", "bib", "pdf"):
        if sub.get(key) and (base / sub[key]).exists():
            shutil.copy(base / sub[key], ms / Path(sub[key]).name)
        elif sub.get(key):
            gate.issues.append(Issue("HIGH", "missing-file", f"{key} file {sub[key]} not found"))
    for fdir in sub.get("figure_dirs", []):
        if (base / fdir).exists():
            shutil.copytree(base / fdir, ms / Path(fdir).name, dirs_exist_ok=True)

    size_mb = sum(f.stat().st_size for f in out.rglob("*") if f.is_file()) / 2**20
    from journal_presets import get_preset

    limit = get_preset(preset_key).max_package_mb if preset_key else 40
    gate.metrics.update({"package_mb": round(size_mb, 2), "limit_mb": limit})
    if size_mb >= limit:
        gate.issues.append(Issue("HIGH", "package-size", f"{size_mb:.1f} MB >= {limit} MB"))
    write_json(out / "manifest.json", {"title": sub["title"], "preset": preset_key,
                                       "files": sorted(str(p.relative_to(out)).replace("\\", "/")
                                                       for p in out.rglob("*") if p.is_file()),
                                       "issues": [i.to_dict() for i in gate.issues]})
    zpath = out.with_suffix(".zip")
    with zipfile.ZipFile(zpath, "w", zipfile.ZIP_DEFLATED) as z:
        for f in out.rglob("*"):
            if f.is_file():
                z.write(f, f.relative_to(out.parent))
    gate.metrics["zip"] = str(zpath)
    return out, gate
