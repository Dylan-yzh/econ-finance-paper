# Copyright (c) 2026 Dylan-yzh
# SPDX-License-Identifier: MIT
"""Render local econometric exhibits from reported results. No model fitting."""
from __future__ import annotations

import argparse
import json
from pathlib import Path
import runpy
import xml.etree.ElementTree as ET

HERE = Path(__file__).resolve().parent
CHART = {k: v for k, v in runpy.run_path(str(HERE / "exhibits.py")).items() if not k.startswith("_")}
require, label, number, fields, array, distinct = (
    CHART[k] for k in ("require", "label", "number", "fields", "array", "distinct"))
canvas, measure, text, rule, scale, node, INK = (
    CHART[k] for k in ("canvas", "measure", "text", "rule", "scale", "node", "INK"))
MODULES = {
    "did_event": "econ_dynamic.py",
    "trend_sensitivity": "econ_dynamic.py",
    "synthetic_path": "econ_dynamic.py",
    "placebo_density": "econ_checks.py",
    "robustness_forest": "econ_checks.py",
    "marginal_effects": "econ_checks.py",
    "specification_curve": None,
}


def specification_curve(s, w, profile, color):
    """Keep each estimate, interval and design vector together under a stable sort."""
    fields(s, {"kind", "title", "note", "width_mm", "palette", "ylabel", "interval",
               "dimensions", "rows", "order"})
    cn = profile == "cn"
    ylabel = label(s.get("ylabel"), "ylabel")
    interval = label(s.get("interval"), "interval")
    order = s.get("order", "estimate")
    require(order in ("estimate", "input"), "Use estimate or input order")
    dimensions = []
    for group in array(s.get("dimensions"), "dimensions", 1, 8):
        fields(group, {"label", "levels"})
        levels = [label(v, "level") for v in array(group.get("levels"), "levels", 2, 8)]
        distinct(levels, "choice levels")
        dimensions.append((label(group.get("label"), "dimension"), levels))
    distinct([name for name, _ in dimensions], "dimensions")
    require(sum(len(v) for _, v in dimensions) <= 24, "Split long choice panels")
    rows = []
    for row in array(s.get("rows"), "rows", 2, 120):
        fields(row, {"id", "estimate", "lo", "hi", "choices"})
        key = label(row.get("id"), "specification ID", 48)
        value, low, high = (number(row.get(k), k) for k in ("estimate", "lo", "hi"))
        require(low <= value <= high, "Check the interval endpoints")
        choices = array(row.get("choices"), "choices", len(dimensions), len(dimensions))
        require(all(type(v) is int and 0 <= v < len(levels)
                    for v, (_, levels) in zip(choices, dimensions)), "Use one zero-based index per dimension")
        rows.append((key, value, low, high, choices))
    distinct([r[0] for r in rows], "specification IDs")
    if order == "estimate":
        rows.sort(key=lambda row: row[1])
    ticks, labels = scale([num for row in rows for num in row[2:4]])
    group_width = max(measure(name, 8.5) for name, _ in dimensions)
    level_width = max(measure(v, 8.5) for _, levels in dimensions for v in levels)
    left = max(34+max(map(measure, labels)), 20 + group_width + level_width)
    right = w-9
    spacing = (right-left)/len(rows)
    require(right-left > w*.53 and spacing >= 2.8, "Shorten names, widen the plot or split specifications")
    top, bottom = 27, 188
    require(measure(ylabel, 9) <= bottom-top, "Shorten ylabel")
    caption = ("估计值与区间" if cn else "Estimates and intervals")
    subtitle = ("模型设定" if cn else "Model choices")
    require(measure(caption, 10)+measure(interval)+48 < w, "Shorten interval label")
    rh = 11
    start = bottom+48
    h = start+sum(rh*len(v)+5 for _, v in dimensions)+6
    svg = canvas(s, w, h, profile)
    text(svg, 5, 12, "A   " + caption, "start", 10, True)
    text(svg, right, 12, interval, "end")
    text(svg, 11, (top+bottom)/2, ylabel, size=9, rotate=True)

    def y(value):
        return bottom-(value-ticks[0])/(ticks[-1]-ticks[0])*(bottom-top)

    for val, lab in zip(ticks, labels):
        rule(svg, left, y(val), right, y(val), "#cfd5d8" if val else INK,
             .4 if val else .7, None if val else "4 2")
        text(svg, left-6, y(val)+3, lab, "end")
    rule(svg, left, top, left, bottom)
    rule(svg, left, bottom, right, bottom)
    text(svg, 5, bottom+35, "B   " + subtitle, "start", 10, True)
    if order == "estimate":
        ordering = "按估计值升序排列" if cn else "Ordered by estimate"
    else:
        ordering = "按输入顺序排列" if cn else "Input order"
    text(svg, right, bottom+35, ordering, "end")
    offsets, y0 = [], start
    for name, levels in dimensions:
        offsets.append(y0+rh/2)
        rule(svg, 5, y0-2, right, y0-2, "#a9b0b4", .5)
        text(svg, 5, y0+rh*len(levels)/2+2.8, name, "start", 8.5, True)
        for j, name in enumerate(levels):
            text(svg, left-6, y0+rh*(j+.5)+2.8, name, "end", 8.5)
        y0 += rh*len(levels)+5
    rule(svg, 5, y0-2, right, y0-2, "#a9b0b4", .5)
    columns = node(svg, "g", id="specifications")
    stride = max(1, round(len(rows)/7))
    for i, (key, value, low, high, choices) in enumerate(rows):
        x = left + (i+.5)*spacing
        if i == 0 or i == len(rows)-1 or ((i+1) % stride == 0 and
                min(i, len(rows)-1-i)*spacing >= 18):
            text(svg, x, bottom+12, str(i+1), size=8.5)
        g = node(columns, "g", data_id=key, data_rank=i+1)
        desc = " · ".join(levels[c] for (_, levels), c in zip(dimensions, choices))
        node(g, "title").text = f"{key} · {value:g} [{low:g}, {high:g}] · {desc}"
        rule(g, x, y(low), x, y(high), "#687e8b" if color != INK else "#666666", .72)
        node(g, "circle", cx=x, cy=y(value), r=min(2.25, spacing*.37), fill=color)
        for j, (yy, c) in enumerate(zip(offsets, choices)):
            node(g, "circle", cx=x, cy=yy+rh*c, r=min(2, spacing*.35), fill=INK, data_dimension=j)
    return svg


def render(spec, profile, expected=None):
    require(profile in ("cn", "en"), "Use cn or en")
    require(isinstance(spec, dict), "Expected an exhibit object")
    kind = spec.get("kind")
    require(isinstance(kind, str) and kind in MODULES, "Unknown econometric exhibit")
    require(expected is None or expected == kind, "Expected kind " + str(expected))
    width = number(spec.get("width_mm", 180), "width_mm")
    require(140 <= width <= 210, "Use 140 to 210 mm for econometric exhibits")
    palette = spec.get("palette", "duo")
    require(palette in ("mono", "duo"), "Choose mono or duo")
    module = MODULES[kind]
    draw = (runpy.run_path(str(HERE/module), init_globals=CHART)[kind]
            if module else specification_curve)
    svg = draw(spec, width*72/25.4, profile, CHART["ACCENT"] if palette == "duo" else INK)
    ET.indent(svg)
    return ET.tostring(svg, encoding="utf-8", xml_declaration=True).decode("utf-8")+"\n"


def unique(items):
    obj = dict(items)
    require(len(items) == len(obj), "Duplicate JSON key")
    return obj


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("profile", choices=("cn", "en"))
    parser.add_argument("spec", type=Path)
    parser.add_argument("--expect-kind", choices=tuple(MODULES))
    parser.add_argument("-o", "--output", type=Path, required=True)
    args = parser.parse_args()
    try:
        require(args.output.suffix.lower() == ".svg", "Choose a new SVG file")
        require(args.spec.stat().st_size <= 1024**2, "Input exceeds 1 MiB")
        data = json.loads(args.spec.read_text("utf-8-sig"), object_pairs_hook=unique)
        svg = render(data, args.profile, args.expect_kind)
        args.output.parent.mkdir(exist_ok=True, parents=True)
        with args.output.open("xb") as out:
            out.write(svg.encode("utf-8"))
    except (ValueError, OSError, RecursionError, OverflowError) as exc:
        parser.error(str(exc))


if __name__ == "__main__":
    main()
