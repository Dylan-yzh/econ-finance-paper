# Copyright (c) 2026 Dylan-yzh
# SPDX-License-Identifier: MIT

"""Build a grouped, editable regression table in memory. Inputs are display strings."""

from __future__ import annotations

import argparse
import io
import json
import re
from pathlib import Path

_MISSING = {"", "—"}
_NUMBER = re.compile(r"[+−-]?(?:[0-9]+(?:\.[0-9]+)?|\.[0-9]+)(?:[Ee][+−-]?[0-9]+)?")
_BAD_TEXT = re.compile(r"[\x00-\x1f\x7f-\x9f\ud800-\udfff\ufffe\uffff\u202a-\u202e\u2066-\u2069]")


def _fields(obj, required, optional=()):
    if not isinstance(obj, dict) or not set(required) <= obj.keys() <= set(required) | set(optional):
        raise ValueError(f"Expected {required}, optional keys {optional}.")


def _text(s, limit=80, allow_blank=False):
    if (not isinstance(s, str) or (not s and not allow_blank)
            or s != s.strip() or len(s) > limit or _BAD_TEXT.search(s)):
        raise ValueError(f"Use single-line display strings of up to {limit} characters.")
    return s


def _items(values, least, most):
    if not isinstance(values, list) or not least <= len(values) <= most:
        raise ValueError(f"Expected a list of {least} to {most} entries.")
    return values


def _coefficient(value, stat, kind):
    if value in _MISSING or stat in _MISSING:
        if value != stat:
            raise ValueError("Match each omitted estimate and statistic with identical missing cells.")
        return value
    bare = value.rstrip("*")
    if not _NUMBER.fullmatch(bare) or len(value)-len(bare) > 3 or not _NUMBER.fullmatch(stat):
        raise ValueError("Supply decimal estimates and bare statistics. Only estimates may carry stars.")
    if kind == "se" and stat.startswith(("-", "−")):
        raise ValueError("Standard errors must be nonnegative.")
    return value + "\n(" + stat + ")"


def _prepare(spec, profile):
    _fields(spec, ("caption", "groups", "panels", "statistic", "cluster"),
            ("note", "note_position", "vertical_rules", "star_note"))
    if profile not in ("cn", "en") or spec["statistic"] not in ("se", "t"):
        raise ValueError("Use profile cn/en and statistic se/t.")
    if spec.get("note_position", "below") not in ("above", "below"):
        raise ValueError("Use note_position above or below.")
    if not isinstance(spec.get("vertical_rules", False), bool):
        raise ValueError("vertical_rules must be a boolean.")
    _text(spec["caption"], 180)
    cluster = _text(spec["cluster"], 60)
    cn = profile == "cn"
    if spec["statistic"] == "se":
        inference = (f"括号内为按{cluster}聚类的标准误。" if cn else
                     f"Parentheses report standard errors clustered by {cluster}.")
    else:
        inference = (f"括号内为 t 统计量，标准误按{cluster}聚类。" if cn else
                     f"Parentheses report t-statistics based on standard errors clustered by {cluster}.")
    notes = [inference]
    if "note" in spec:
        notes.append(_text(spec["note"], 600))

    groups = _items(spec["groups"], 1, 6)
    labels, models = [], []
    for group in groups:
        _fields(group, ("label", "columns"))
        columns = _items(group["columns"], 1, 6)
        labels.append((_text(group["label"], 60), len(columns)))
        for name in columns:
            models.append(f"({len(models)+1})\n{_text(name, 30)}")
    n = len(models)
    if not 2 <= n <= 6:
        raise ValueError("Use 2–6 model columns in total.")

    data = []
    starred = False
    for i, panel in enumerate(_items(spec["panels"], 1, 8)):
        _fields(panel, ("label", "rows"), ("summary",))
        letter = chr(65+i)
        heading = (f"分组 {letter} " if cn else f"Panel {letter}. ") + _text(panel["label"], 100)
        data.append(("panel", [heading]))
        for row in _items(panel["rows"], 1, 40):
            _fields(row, ("label", "values", "stats"))
            values = _items(row["values"], n, n)
            stats = _items(row["stats"], n, n)
            cells = [_coefficient(_text(v, 25, True), _text(s, 25, True), spec["statistic"])
                     for v, s in zip(values, stats)]
            if all(c in _MISSING for c in cells):
                raise ValueError("An estimate row must contain at least one estimate.")
            starred |= any(v.endswith("*") for v in values)
            data.append(("estimate", [_text(row["label"])] + cells))
        for j, row in enumerate(_items(panel.get("summary", []), 0, 15)):
            _fields(row, ("label", "values"))
            values = [_text(x, 30, True) for x in _items(row["values"], n, n)]
            data.append(("summary" if j else "summary_start", [_text(row["label"])] + values))
    if len(data) > 120:
        raise ValueError("Split tables with more than 120 rows including panel headings.")
    if starred != ("star_note" in spec):
        raise ValueError("Supply star_note exactly when input estimates have significance stars.")
    if starred:
        notes.append(_text(spec["star_note"], 200))
    note = ("注 " if cn else "Notes. ") + ("" if cn else " ").join(notes)
    return labels, models, data, note


def render(spec: dict, profile: str) -> bytes:
    """Return a complete .docx. No paths or external content are read from spec."""
    groups, models, data, note = _prepare(spec, profile)
    from docx import Document
    from docx.enum.table import WD_CELL_VERTICAL_ALIGNMENT, WD_TABLE_ALIGNMENT
    from docx.enum.text import WD_ALIGN_PARAGRAPH as Align
    from docx.oxml import OxmlElement
    from docx.oxml.ns import qn
    from docx.shared import Cm, Pt, RGBColor

    def xml(name, **attrs):
        result = OxmlElement("w:" + name)
        for k, v in attrs.items():
            result.set(qn("w:" + k), str(v))
        return result

    cn = profile == "cn"
    above = spec.get("note_position", "below") == "above"
    doc = Document()
    section = doc.sections[0]
    section.page_width, section.page_height = Cm(21), Cm(29.7)
    section.left_margin = section.right_margin = Cm(2.25)
    section.top_margin = section.bottom_margin = Cm(2.05)
    cp = doc.core_properties
    cp.author = cp.comments = cp.last_modified_by = ""
    cp.title, cp.language = spec["caption"], ("zh-CN" if cn else "en-US")
    size = 9.5 if cn or len(models) > 4 else 10

    def fill(p, text, pt, align=Align.LEFT, bold=False, keep=False, pad=1.5):
        fmt = p.paragraph_format
        fmt.keep_with_next = keep
        fmt.keep_together = True
        fmt.space_before = fmt.space_after = Pt(pad)
        fmt.line_spacing = Pt(pt + 4)
        p.alignment = align
        p._p.get_or_add_pPr().insert_element_before(xml("snapToGrid", val=0), "w:spacing", "w:jc")
        run = p.add_run(text)
        run.font.name, run.font.size = "Times New Roman", Pt(pt)
        run.bold = bold
        run.italic = False
        run.font.color.rgb = RGBColor(0, 0, 0)
        east = "黑体" if cn and bold else "宋体"
        run._element.get_or_add_rPr().rFonts.set(qn("w:eastAsia"), east)

    fill(doc.add_paragraph(style="Caption"), spec["caption"], 11,
         Align.CENTER if cn else Align.LEFT, bold=True, keep=True, pad=4)
    if above:
        fill(doc.add_paragraph(), note, 9, keep=True, pad=4)

    total = 1 + len(models)
    table = doc.add_table(rows=0, cols=total)
    table.autofit = False
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    stub = 4.1 if cn else 4.5
    widths = [stub] + [(16.5-stub)/len(models)] * len(models)
    for col, width in zip(table.columns, widths):
        col.width = Cm(width)
    borders = xml("tblBorders")
    for side in ("top", "left", "bottom", "right", "insideH", "insideV"):
        rule = side in ("top", "bottom")
        borders.append(xml(side, val="single" if rule else "nil", sz=9, color="000000"))
    table._tbl.tblPr.insert_element_before(borders, "w:tblLayout", "w:tblLook")

    def add_row(cells, kind, first=False, keep=False):
        row = table.add_row()
        pr = row._tr.get_or_add_trPr()
        pr.append(xml("cantSplit"))
        if kind in ("groups", "models"):
            pr.append(xml("tblHeader"))
        spans = ([1] + [n for _, n in groups] if kind == "groups"
                 else [total] if kind == "panel" else [1]*total)
        raw = row.cells
        start = 0
        for text, span in zip(cells, spans):
            stop = start + span
            cell = raw[start] if span == 1 else raw[start].merge(raw[stop-1])
            cell.width = Cm(sum(widths[start:stop]))
            cell.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER
            edges = xml("tcBorders")
            if kind == "summary_start" or (kind == "panel" and not first):
                edges.append(xml("top", val="single", sz=4, color="000000"))
            if spec.get("vertical_rules") and start:
                edges.append(xml("left", val="single", sz=4, color="000000"))
            if kind == "models" or (kind == "groups" and start and spec.get("vertical_rules")):
                edges.append(xml("bottom", val="single", sz=5 if kind == "models" else 3, color="000000"))
            if len(edges):
                cell._tc.get_or_add_tcPr().insert_element_before(edges, "w:vAlign")
            fill(cell.paragraphs[0], text, size, Align.CENTER if start else Align.LEFT,
                 bold=kind in ("groups", "panel"), keep=keep, pad=2.5 if kind == "panel" else 1.5)
            if kind == "groups" and start and not spec.get("vertical_rules"):
                # Paragraph rules end at the cell margins, separating adjacent groups.
                rule = xml("pBdr")
                rule.append(xml("bottom", val="single", sz=4, space=1, color="000000"))
                props = cell.paragraphs[0]._p.get_or_add_pPr()
                props.insert_element_before(rule, "w:snapToGrid", "w:spacing", "w:jc")
            start = stop

    add_row([""] + [label for label, _ in groups], "groups", keep=True)
    add_row(["变量" if cn else "Variable"] + models, "models", keep=True)
    for i, (kind, cells) in enumerate(data):
        keep = kind in ("panel", "summary_start") or (i == len(data)-1 and not above)
        add_row(cells, kind, first=i==0, keep=keep)
    if not above:
        fill(doc.add_paragraph(), note, 9, pad=4)
    buf = io.BytesIO()
    doc.save(buf)
    return buf.getvalue()


def _unique_keys(pairs):
    values = dict(pairs)
    if len(values) != len(pairs):
        raise ValueError("Duplicate JSON key in table specification.")
    return values


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("profile", choices=("cn", "en"))
    parser.add_argument("source", type=Path)
    parser.add_argument("-o", "--output", required=True, type=Path)
    args = parser.parse_args()
    try:
        if args.source.suffix.lower() != ".json" or args.source.stat().st_size > 1024*1024:
            raise ValueError("Use a JSON file up to 1 MiB.")
        if args.output.suffix.lower() != ".docx":
            raise ValueError("Use a new .docx path.")
        spec = json.loads(args.source.read_text(encoding="utf-8-sig"), object_pairs_hook=_unique_keys)
        raw = render(spec, args.profile)
        with args.output.open("xb") as dest:
            dest.write(raw)
        print(json.dumps({"profile": args.profile, "panels": len(spec["panels"]), "bytes": len(raw)}))
    except (OSError, ValueError, RecursionError) as exc:
        parser.error(str(exc))


if __name__ == "__main__":
    main()
