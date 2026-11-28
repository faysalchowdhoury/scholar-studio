"""Modern LaTeX (booktabs + threeparttable + colortbl) and .docx tables locked to page widths.

Width classes: ``single`` = 3.5 in (``\\columnwidth``), ``double`` = 7.16 in (``table*`` /
``\\textwidth``), ``margin`` = 6.5 in (1-inch margins on US Letter). Tables never rotate to
landscape: when the natural width exceeds the class, the styler steps down the font size and
column padding, then wraps the first column, and finally reports the residual overflow so the
author can split the table. ``tabularx`` keeps the LaTeX output inside the bound by construction.

Spec (JSON) keys: ``columns`` (ordered metric keys), ``labels`` (key -> header text),
``groups`` ([{"label": "Accuracy", "columns": [...]}]), ``directions`` (key -> up|down),
``bars`` (keys that get an inline \\rule mini-bar), ``method_key``, ``caption``, ``label``,
``notes`` (list of table-note strings), ``width`` (single|double|margin), ``std_suffix``.
"""

from __future__ import annotations

import math
from collections.abc import Mapping, Sequence
from dataclasses import dataclass, field
from pathlib import Path

from scholar_viz.table_engine import (
    _decimals_for,
    _escape,
    _num,
    _source_decimals,
    load_results,
    rank_positions,
)
from structural_dpo_collector import log_pair
from studio_common import TABLES, WIDTHS_IN, GateResult, Issue

ROW_SHADE = "F3F5F8"
BAR_COLOR = "2F7F79"
HEADER_COLOR = "334155"
#: (LaTeX size command, nominal pt, \tabcolsep pt)
SIZE_STEPS = (("\\small", 9.0, 5.0), ("\\footnotesize", 8.0, 4.0), ("\\footnotesize", 8.0, 3.0),
              ("\\scriptsize", 7.0, 2.5))
CHAR_EM = 0.48  # average Times glyph width in em (digits are 0.5 em)
REQUIRES = (r"% requires: \usepackage{booktabs,threeparttable,colortbl,tabularx}"
            r" \usepackage[table]{xcolor}")


@dataclass
class TableSpec:
    columns: list[str]
    labels: dict[str, str] = field(default_factory=dict)
    groups: list[dict] = field(default_factory=list)
    directions: dict[str, str] = field(default_factory=dict)
    bars: list[str] = field(default_factory=list)
    method_key: str = "method"
    caption: str = ""
    label: str = "tab:results"
    notes: list[str] = field(default_factory=list)
    width: str = "single"
    std_suffix: str = "_std"
    shade: bool = True

    @classmethod
    def from_dict(cls, d: Mapping) -> TableSpec:
        return cls(**{k: v for k, v in d.items() if k in cls.__dataclass_fields__})


@dataclass
class StyledTable:
    latex: str
    width_in: float
    natural_width_in: float
    size: str
    gate: GateResult
    docx_path: Path | None = None
    tex_path: Path | None = None


# ----------------------------------------------------------------------------- cells

def _decimals(rows: Sequence[Mapping], key: str, vals: Sequence[float | None]) -> int:
    """Decimal places as written in the source (never invent precision), else magnitude rule."""
    src = _source_decimals(rows, key)
    return src if src is not None else _decimals_for(vals)


def _column_cells(rows: Sequence[Mapping], spec: TableSpec) -> dict[str, list[str]]:
    """Formatted LaTeX cell text per column (best bold, second underlined)."""
    out: dict[str, list[str]] = {}
    for key in spec.columns:
        vals = [_num(r.get(key)) for r in rows]
        d = _decimals(rows, key, vals)
        ranks = rank_positions(vals, spec.directions.get(key))
        finite = [v for v in vals if v is not None and math.isfinite(v)]
        lo, hi = (min(finite), max(finite)) if finite else (0.0, 1.0)
        cells = []
        for r, v, rank in zip(rows, vals, ranks):
            if v is None:
                cells.append("--")
                continue
            s = f"{v:.{d}f}"
            std = _num(r.get(key + spec.std_suffix))
            if std is not None:
                s += f"\\,$\\pm$\\,{std:.{d}f}"
            if rank == 0:
                s = f"\\textbf{{{s}}}"
            elif rank == 1:
                s = f"\\underline{{{s}}}"
            if key in spec.bars:
                frac = 1.0 if hi == lo else (v - lo) / (hi - lo)
                if spec.directions.get(key) == "down":
                    frac = 1 - frac
                s += f"~\\textcolor{{sbar}}{{\\rule{{{0.15 + frac * 1.1:.2f}em}}{{0.7ex}}}}"
            cells.append(s)
        out[key] = cells
    return out


def _visible_len(cell: str) -> float:
    """Rendered width of a cell in em (macros stripped; bars counted)."""
    import re

    bars = sum(float(m) for m in re.findall(r"\\rule\{([\d.]+)em\}", cell))
    plain = re.sub(r"\\rule\{[^}]*\}\{[^}]*\}", "", cell)
    plain = plain.replace("$\\pm$", "±").replace("\\,", " ").replace("~", " ")
    plain = re.sub(r"\\[A-Za-z]+\*?", "", plain)
    plain = re.sub(r"[{}$]", "", plain)
    return len(plain) * CHAR_EM + bars + (0.3 if bars else 0)


def natural_width_in(header: list[str], columns: list[list[str]], size_pt: float,
                     tabcolsep_pt: float) -> float:
    total_pt = 0.0
    for h, cells in zip(header, columns):
        em = max([_visible_len(h)] + [_visible_len(c) for c in cells])
        total_pt += em * size_pt + 2 * tabcolsep_pt
    return total_pt / 72.0


# ----------------------------------------------------------------------------- latex

def to_latex(rows: Sequence[Mapping], spec: TableSpec | Mapping, log: bool = True
             ) -> StyledTable:
    spec = spec if isinstance(spec, TableSpec) else TableSpec.from_dict(spec)
    width = WIDTHS_IN[spec.width]
    cells = _column_cells(rows, spec)
    methods = [_escape(str(r.get(spec.method_key, ""))) for r in rows]
    headers = [_escape(spec.labels.get(k, k.replace("_", " "))) for k in spec.columns]
    for k_i, k in enumerate(spec.columns):
        arrow = {"up": "$\\uparrow$", "down": "$\\downarrow$"}.get(spec.directions.get(k, ""), "")
        if arrow:
            headers[k_i] += " " + arrow
    method_head = _escape(spec.labels.get(spec.method_key, "Method"))
    gate = GateResult("table_styler", metrics={"width_in": width})

    chosen = None
    for step_i, (size, pt, sep) in enumerate(SIZE_STEPS):
        nat = natural_width_in([method_head] + headers, [methods] + [cells[k] for k in
                                                                     spec.columns], pt, sep)
        chosen = (size, pt, sep, nat, False)
        if nat <= width:
            break
        if step_i == len(SIZE_STEPS) - 1:  # still too wide: let the first column wrap
            first = max([_visible_len(method_head)] + [_visible_len(m) for m in methods])
            wrapped = nat - (first * pt) / 72.0 + (6 * CHAR_EM * pt) / 72.0
            chosen = (size, pt, sep, nat, True)
            if wrapped > width:
                gate.issues.append(Issue("HIGH", "table-too-wide", f"natural width "
                                         f"{wrapped:.2f} in > {width:.2f} in even at "
                                         f"{size}; split the table or drop columns",
                                         target=spec.label))
    size, pt, sep, nat, wrap_first = chosen
    gate.metrics.update({"natural_width_in": round(nat, 3), "size": size.lstrip("\\")})
    n = len(spec.columns)
    first_col = ">{\\raggedright\\arraybackslash}X" if wrap_first else "l"
    num_col = ">{\\centering\\arraybackslash}X"
    colspec = first_col + num_col * n  # outer padding stays inside the bound, so shading does too
    env = "table*" if spec.width == "double" else "table"
    bound = "\\textwidth" if spec.width in ("double", "margin") else "\\columnwidth"
    lines = [REQUIRES, f"\\begin{{{env}}}[htbp]", "\\centering",
             f"\\definecolor{{rowshade}}{{HTML}}{{{ROW_SHADE}}}",
             f"\\definecolor{{sbar}}{{HTML}}{{{BAR_COLOR}}}",
             f"\\definecolor{{shead}}{{HTML}}{{{HEADER_COLOR}}}",
             "\\begin{threeparttable}",
             f"\\caption{{{spec.caption}}}\\label{{{spec.label}}}", size,
             f"\\setlength{{\\tabcolsep}}{{{sep:g}pt}}",
             f"\\begin{{tabularx}}{{{bound}}}{{{colspec}}}", "\\toprule"]
    if spec.groups:
        grp_cells, rules, col = [""], [], 2
        for g in spec.groups:
            span = len(g["columns"])
            start = spec.columns.index(g["columns"][0]) + 2
            while col < start:
                grp_cells.append("")
                col += 1
            grp_cells.append(f"\\multicolumn{{{span}}}{{c}}{{\\textcolor{{shead}}"
                             f"{{\\textbf{{{_escape(g['label'])}}}}}}}")
            rules.append(f"\\cmidrule(lr){{{start}-{start + span - 1}}}")
            col += span
        while col <= n + 1:
            grp_cells.append("")
            col += 1
        lines.append(" & ".join(grp_cells) + " \\\\")
        lines.append(" ".join(rules))
    lines.append(" & ".join([f"\\textbf{{{method_head}}}"] + [f"\\textbf{{{h}}}" for h in
                                                              headers]) + " \\\\")
    lines.append("\\midrule")
    for i, m in enumerate(methods):
        row = " & ".join([m] + [cells[k][i] for k in spec.columns]) + " \\\\"
        if spec.shade and i % 2 == 1:
            row = "\\rowcolor{rowshade} " + row
        lines.append(row)
    lines += ["\\bottomrule", "\\end{tabularx}"]
    notes = list(spec.notes)
    if any(spec.directions.get(k) for k in spec.columns):
        notes.insert(0, "Best value in bold, second best underlined; arrows give the better "
                        "direction.")
    if notes:
        lines += ["\\begin{tablenotes}[flushleft]", "\\footnotesize"]
        lines += [f"\\item {nt}" for nt in notes]
        lines.append("\\end{tablenotes}")
    lines += ["\\end{threeparttable}", f"\\end{{{env}}}", "\\FloatBarrier"]
    latex = "\n".join(lines) + "\n"
    if log and nat > width:
        naive = _naive_tabular(methods, headers, cells, spec)
        log_pair(naive, latex, "table_margin", "modern_table_styler",
                 {"natural_width_in": round(nat, 3), "limit_in": width})
    return StyledTable(latex, width, nat, size, gate)


def _naive_tabular(methods, headers, cells, spec: TableSpec) -> str:
    cols = "l" + "c" * len(spec.columns)
    body = [" & ".join([m] + [cells[k][i] for k in spec.columns]) + " \\\\"
            for i, m in enumerate(methods)]
    return "\n".join(["\\begin{table}[h]", f"\\caption{{{spec.caption}}}",
                      f"\\begin{{tabular}}{{|{'|'.join(cols)}|}}", "\\hline",
                      " & ".join(["Method"] + headers) + " \\\\ \\hline", *body, "\\hline",
                      "\\end{tabular}", "\\end{table}"])


# ------------------------------------------------------------------------------ docx

def to_docx(rows: Sequence[Mapping], spec: TableSpec | Mapping, path: str | Path,
            caption_prefix: str = "Table 1.") -> Path:
    """Write a booktabs-style Word table, fixed layout, total width <= the width class."""
    from docx import Document
    from docx.enum.table import WD_TABLE_ALIGNMENT
    from docx.enum.text import WD_ALIGN_PARAGRAPH
    from docx.oxml import OxmlElement
    from docx.oxml.ns import qn
    from docx.shared import Inches, Pt

    spec = spec if isinstance(spec, TableSpec) else TableSpec.from_dict(spec)
    width = min(WIDTHS_IN[spec.width], WIDTHS_IN["margin"])
    doc = Document()
    sec = doc.sections[0]
    sec.left_margin = sec.right_margin = Inches(1)
    style = doc.styles["Normal"]
    style.font.name = "Times New Roman"
    style.element.rPr.rFonts.set(qn("w:eastAsia"), "Times New Roman")
    style.font.size = Pt(10)

    cap = doc.add_paragraph()
    cap.style = doc.styles["Caption"] if "Caption" in [s.name for s in doc.styles] else style
    r = cap.add_run(caption_prefix + " ")
    r.bold = True
    cap.add_run(spec.caption)
    for run in cap.runs:
        run.font.name = "Times New Roman"
        run.font.size = Pt(9)

    n_cols = len(spec.columns) + 1
    has_group = bool(spec.groups)
    n_rows = len(rows) + 1 + (1 if has_group else 0)
    table = doc.add_table(rows=n_rows, cols=n_cols)
    table.autofit = False
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    tbl_pr = table._tbl.tblPr
    layout = OxmlElement("w:tblLayout")
    layout.set(qn("w:type"), "fixed")
    tbl_pr.append(layout)
    tbl_w = OxmlElement("w:tblW")
    tbl_w.set(qn("w:w"), str(int(width * 1440)))
    tbl_w.set(qn("w:type"), "dxa")
    tbl_pr.append(tbl_w)
    borders = OxmlElement("w:tblBorders")
    for edge, sz in (("top", 12), ("bottom", 12), ("insideH", 0), ("insideV", 0), ("left", 0),
                     ("right", 0)):
        el = OxmlElement(f"w:{edge}")
        el.set(qn("w:val"), "single" if sz else "nil")
        if sz:
            el.set(qn("w:sz"), str(sz))
            el.set(qn("w:color"), "000000")
        borders.append(el)
    tbl_pr.append(borders)

    first_w = min(width * 0.34, max(1.0, width / n_cols * 1.4))
    other_w = (width - first_w) / max(1, n_cols - 1)
    widths = [first_w] + [other_w] * (n_cols - 1)
    grid = table._tbl.tblGrid
    for gc, w in zip(grid.findall(qn("w:gridCol")), widths):
        gc.set(qn("w:w"), str(int(w * 1440)))

    def set_cell(cell, text, bold=False, underline=False, align="center", shade=None,
                 bottom_rule=False):
        p = cell.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.LEFT if align == "left" else WD_ALIGN_PARAGRAPH.CENTER
        run = p.add_run(text)
        run.bold, run.underline = bold, underline
        run.font.name = "Times New Roman"
        run.font.size = Pt(9)
        tc_pr = cell._tc.get_or_add_tcPr()
        if shade:
            shd = OxmlElement("w:shd")
            shd.set(qn("w:val"), "clear")
            shd.set(qn("w:color"), "auto")
            shd.set(qn("w:fill"), shade)
            tc_pr.append(shd)
        if bottom_rule:
            tb = OxmlElement("w:tcBorders")
            b = OxmlElement("w:bottom")
            b.set(qn("w:val"), "single")
            b.set(qn("w:sz"), "6")
            b.set(qn("w:color"), "000000")
            tb.append(b)
            tc_pr.append(tb)

    r0 = 0
    if has_group:
        hdr = table.rows[0].cells
        set_cell(hdr[0], "", align="left")
        col_of = {k: i + 1 for i, k in enumerate(spec.columns)}
        done = set()
        for g in spec.groups:
            idx = [col_of[c] for c in g["columns"]]
            merged = hdr[min(idx)].merge(hdr[max(idx)])
            set_cell(merged, g["label"], bold=True, bottom_rule=True)
            done.update(idx)
        for i in range(1, n_cols):
            if i not in done:
                set_cell(hdr[i], "")
        r0 = 1
    head = table.rows[r0].cells
    set_cell(head[0], spec.labels.get(spec.method_key, "Method"), bold=True, align="left",
             bottom_rule=True)
    for i, k in enumerate(spec.columns, 1):
        arrow = {"up": " ↑", "down": " ↓"}.get(spec.directions.get(k, ""), "")
        set_cell(head[i], spec.labels.get(k, k.replace("_", " ")) + arrow, bold=True,
                 bottom_rule=True)
    ranks = {k: rank_positions([_num(r.get(k)) for r in rows], spec.directions.get(k))
             for k in spec.columns}
    decs = {k: _decimals(rows, k, [_num(r.get(k)) for r in rows]) for k in spec.columns}
    for ri, row in enumerate(rows):
        cells = table.rows[r0 + 1 + ri].cells
        shade = ROW_SHADE if spec.shade and ri % 2 == 1 else None
        set_cell(cells[0], str(row.get(spec.method_key, "")), align="left", shade=shade)
        for ci, k in enumerate(spec.columns, 1):
            v = _num(row.get(k))
            txt = "–" if v is None else f"{v:.{decs[k]}f}"
            std = _num(row.get(k + spec.std_suffix))
            if v is not None and std is not None:
                txt += f" ± {std:.{decs[k]}f}"
            rk = ranks[k][ri]
            set_cell(cells[ci], txt, bold=rk == 0, underline=rk == 1, shade=shade)
    for row in table.rows:
        for i, cell in enumerate(row.cells):
            cell.width = Inches(widths[min(i, len(widths) - 1)])
    if spec.notes or any(spec.directions.values()):
        note = doc.add_paragraph()
        txt = " ".join((["Best in bold, second underlined."] if any(spec.directions.values())
                        else []) + list(spec.notes))
        run = note.add_run(txt)
        run.font.size = Pt(8)
        run.font.name = "Times New Roman"
    out = Path(path)
    out.parent.mkdir(parents=True, exist_ok=True)
    doc.save(str(out))
    return out


def docx_table_width_in(table) -> float:
    from docx.oxml.ns import qn

    cols = table._tbl.tblGrid.findall(qn("w:gridCol"))
    return sum(int(c.get(qn("w:w"), "0")) for c in cols) / 1440.0


def style_file(data: str | Path, spec: Mapping, out_dir: str | Path | None = None,
               name: str = "table", docx: bool = True, verify: bool = False) -> StyledTable:
    rows = load_results(data)
    ts = TableSpec.from_dict(spec)
    if not ts.columns:
        from scholar_viz.table_engine import detect_metrics

        ts.columns = detect_metrics(rows, ts.method_key)
    res = to_latex(rows, ts)
    out = Path(out_dir) if out_dir else TABLES
    out.mkdir(parents=True, exist_ok=True)
    res.tex_path = out / f"{name}.tex"
    res.tex_path.write_text(res.latex, encoding="utf-8")
    if docx:
        res.docx_path = to_docx(rows, ts, out / f"{name}.docx")
    if verify:
        from diagram_critic import critique_table_tex

        g = critique_table_tex(res.latex, res.width_in, keep=out / f"{name}.pdf")
        res.gate.issues += g.issues
        res.gate.metrics.update(g.metrics)
    return res
