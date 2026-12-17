# Copyright (c) 2026 Dylan-yzh
# SPDX-License-Identifier: MIT
"""Render reported estimates and observed values as editable, offline SVG exhibits."""

from __future__ import annotations

import argparse
import json
import math
from pathlib import Path
import unicodedata
import xml.etree.ElementTree as ET

FONT = "Times New Roman, SimSun, Songti SC, Noto Serif CJK SC, serif"
INK = "#161616"
ACCENT = "#1b5c7d"
SIZE = 9
COMMON = {"kind", "width_mm", "title", "note", "palette", "xlabel"}
DASH = (None, "5 2.5", "1.5 2", "5 2 1 2")


def require(ok, message):
    if not ok:
        raise ValueError(message)


def fields(obj, allowed):
    require(isinstance(obj, dict), "Expected a JSON object")
    require(all(k in allowed for k in obj), "Unexpected field. Check the exhibit schema.")


def array(data, name, low, high):
    require(isinstance(data, list) and low <= len(data) <= high,
            f"{name} needs {low} to {high} entries")
    return data


def number(x, name):
    require(type(x) in (int, float) and (x == 0 or 1e-9 <= abs(x) <= 1e9),
            f"Use finite numbers for {name}. Rescale to 1e-9 through 1e9 in magnitude or zero.")
    return float(x)


def label(s, name, limit=90):
    require(isinstance(s, str) and 0 < len(s) <= limit and s.strip(),
            f"{name} must be non-empty text of at most {limit} characters")
    require(not any(c in "<>" or unicodedata.category(c)[0] == "C" or
                    c in "\u2028\u2029" for c in s),
            f"Remove markup, line breaks and control characters from {name}")
    return " ".join(s.split())


def measure(s, size=SIZE):
    """Conservative widths in points. Complex scripts need a final visual check."""
    def em(c):
        if c in "ilIft .:,;'!|()[]":
            return .41
        if c in "mwMW%&@" or not c.isascii() and c != "−":
            return 1.05
        if c in "0123456789−-+":
            return .61
        return .82 if c.isupper() else .64
    return sum(em(c) for c in s) * size


def coord(v):
    require(math.isfinite(v), "Invalid coordinate")
    return f"{v:.3f}".rstrip("0").rstrip(".") or "0"


def node(parent, tag, **attrs):
    props = {k.replace("_", "-"): coord(v) if isinstance(v, (float, int)) else v
             for k, v in attrs.items() if v is not None}
    return ET.SubElement(parent, tag, props)


def canvas(s, w, h, profile):
    svg = ET.Element("svg", xmlns="http://www.w3.org/2000/svg", version="1.1", role="img",
                     lang="zh-CN" if profile == "cn" else "en",
                     width=coord(w * 25.4 / 72) + "mm", height=coord(h * 25.4 / 72) + "mm",
                     viewBox=f"0 0 {coord(w)} {coord(h)}")
    node(svg, "title").text = label(s.get("title"), "title", 180)
    if "note" in s:
        node(svg, "desc").text = label(s["note"], "note", 600)
    node(svg, "rect", x=0, y=0, width=w, height=h, fill="white")
    return svg


def text(g, x, y, s, anchor="middle", size=SIZE, bold=False, rotate=False):
    turn = f"rotate(-90 {coord(x)} {coord(y)})" if rotate else None
    node(g, "text", x=x, y=y, text_anchor=anchor, font_family=FONT, font_size=size,
         fill=INK, font_weight="bold" if bold else None, transform=turn).text = s


def rule(g, x1, y1, x2, y2, color=INK, weight=.65, dash=None):
    node(g, "line", x1=x1, y1=y1, x2=x2, y2=y2, stroke=color,
         stroke_width=weight, stroke_dasharray=dash)


def scale(values, include_zero=True):
    lo, hi = min(values), max(values)
    if include_zero:
        lo, hi = min(lo, 0), max(hi, 0)
    if hi == lo:
        pad = abs(lo) * .1 or 1
        lo, hi = lo - pad, hi + pad
    target = (hi - lo) / 5
    unit = 10 ** math.floor(math.log10(target))
    step = next(k * unit for k in (1, 2, 2.5, 5, 10, 20) if k * unit >= target)
    start, end = math.floor(lo / step), math.ceil(hi / step)
    require(1 <= end - start <= 8, "Rescale the values or use changes from the base year")
    ticks = [i * step for i in range(start, end + 1)]
    labels = [tick(v) for v in ticks]
    require(len(set(labels)) == len(labels), "Rescale to distinguish consecutive tick labels")
    return ticks, labels


def tick(v):
    return ("0" if not v else f"{v:.9g}").replace("-", "−")


def distinct(labels, name):
    require(len(set(s.casefold() for s in labels)) == len(labels), f"Duplicate {name}")


def forest(s, w, profile, color):
    fields(s, COMMON | {"rows", "interval", "digits"})
    xlabel = label(s.get("xlabel"), "xlabel")
    interval = label(s.get("interval"), "interval")
    digits = s.get("digits", 2)
    require(type(digits) is int and 0 <= digits <= 6, "Use 0 to 6 decimal places")

    def fmt(x):
        result = f"{x or 0:.{digits}f}"
        require(not x or float(result) != 0, "Increase digits or rescale to avoid rounding to zero")
        return result.replace("-", "−")

    rows, values, groups, names = [], [0], [], set()
    for row in array(s.get("rows"), "rows", 1, 18):
        fields(row, {"label", "group", "estimate", "lo", "hi"})
        group = label(row["group"], "group") if "group" in row else ""
        title = label(row.get("label"), "row label")
        require((group, title) not in names, "Duplicate row within a group")
        names.add((group, title))
        if not groups or group != groups[-1]:
            groups.append(group)
        est, lo, hi = (number(row.get(k), k) for k in ("estimate", "lo", "hi"))
        require(lo <= hi, "Interval lower bound exceeds upper bound")
        require(lo == hi or fmt(lo) != fmt(hi), "Increase digits to show distinct bounds")
        rows.append((group, title, est, lo, hi, fmt(est), f"[{fmt(lo)}, {fmt(hi)}]"))
        values.extend((est, lo, hi))
    distinct(groups, "or non-contiguous group")
    require(len(groups) == 1 or "" not in groups, "Supply group labels on every row or none")
    grouped = bool(groups[0])
    stub, point = ("规格", "估计值") if profile == "cn" else ("Specification", "Estimate")
    offset = 15 if grouped else 6
    left = max(measure(stub) + 6, max(measure(r[1]) for r in rows) + offset) + 8
    ci_width = max(measure(interval), max(measure(r[6]) for r in rows))
    est_width = max(measure(point), max(measure(r[5]) for r in rows))
    ci_x, est_x = w - 6 - ci_width / 2, w - 15 - ci_width - est_width / 2
    right = est_x - est_width / 2 - 10
    require(right - left >= 125 and measure(xlabel) < w - 18,
            "Shorten row names, interval or axis title, or increase width_mm")
    require(all(measure(g) < w - 18 for g in groups), "Shorten the group headings")
    ticks, labels = scale(values)
    require((right - left) / (len(ticks) - 1) >= max(map(measure, labels)) + 3,
            "Crowded horizontal scale. Increase width_mm or rescale the values.")

    def x(v):
        return left + (v - ticks[0]) * (right - left) / (ticks[-1] - ticks[0])

    y_end = 24 + len(rows) * 18 + (len(groups) * 16 if grouped else 0)
    svg = canvas(s, w, y_end + 34, profile)
    hdr = node(svg, "g", id="headers")
    rule(hdr, 4, 3, w - 4, 3, weight=.9)
    text(hdr, 6, 15, stub, "start")
    text(hdr, est_x, 15, point)
    text(hdr, ci_x, 15, interval)
    rule(hdr, 4, 20, w - 4, 20, weight=.55)
    y = 22
    last = None
    for i, (group, title, est, lo, hi, value, bounds) in enumerate(rows, 1):
        if grouped and group != last:
            text(svg, 6, y + 11, group, "start", bold=True)
            y += 16
        last = group
        g = node(svg, "g", id=f"row-{i}")
        mid = y + 9
        rule(g, x(0), y, x(0), y + 18, "#585858", .7, "3 2")
        text(g, offset, mid + 3, title, "start")
        text(g, est_x, mid + 3, value)
        text(g, ci_x, mid + 3, bounds)
        rule(g, x(lo), mid, x(hi), mid, color, .9)
        for v in (lo, hi):
            rule(g, x(v), mid - 2.6, x(v), mid + 2.6, color, .85)
        node(g, "circle", cx=x(est), cy=mid, r=2.35, fill=color)
        y += 18
    axis = node(svg, "g", id="axis")
    rule(axis, left, y_end, right, y_end)
    for v, lab in zip(ticks, labels):
        rule(axis, x(v), y_end, x(v), y_end + 3)
        text(axis, x(v), y_end + 13, lab, size=8.5)
    text(axis, w / 2, y_end + 28, xlabel, size=9.5)
    return svg


def read_series(series, count, bars):
    result = []
    for row in array(series, "series", 1, 4):
        fields(row, {"label", "values"})
        name = label(row.get("label"), "series label")
        values = [None if v is None and not bars else number(v, "values")
                  for v in array(row.get("values"), "values", count, count)]
        require(any(v is not None for v in values), "A line cannot be entirely missing")
        result.append((name, values))
    distinct([name for name, _ in result], "series label")
    return result


def panels(s, count, bars):
    if "panels" not in s:
        return [("", read_series(s.get("series"), count, bars))]
    require("series" not in s, "Choose either series or panels")
    data = array(s["panels"], "panels", 2, 4)
    require(len(data) in (2, 4), "Use two or four panels for a shared axis")
    result = []
    for p in data:
        fields(p, {"label", "series"})
        name = label(p.get("label"), "panel label")
        series = read_series(p.get("series"), count, bars)
        result.append((name, series))
    distinct([name for name, _ in result], "panel label")
    names = [name for name, _ in result[0][1]]
    require(all([n for n, _ in series] == names for _, series in result),
            "Use the same ordered series labels in each panel")
    return result


def marker(g, j, x, y, stroke):
    opts = dict(fill="white" if j % 2 else stroke, stroke=stroke, stroke_width=.8)
    if j == 0:
        node(g, "circle", cx=x, cy=y, r=2, **opts)
    elif j == 1:
        node(g, "rect", x=x - 2, y=y - 2, width=4, height=4, **opts)
    else:
        points = [(0, -2.65), (2.5, 2), (-2.5, 2)] if j == 2 else [
            (0, -2.8), (2.8, 0), (0, 2.8), (-2.8, 0)]
        node(g, "polygon", points=" ".join(f"{coord(x+a)},{coord(y+b)}" for a, b in points),
             **opts)


def plot_line(g, j, x, y, stroke):
    start, last = None, None
    for i, value in enumerate(y):
        if value is None:
            start, last = None, None
            continue
        if start is None:
            start = i
        end = i == len(y) - 1 or y[i + 1] is None
        if end:
            if i > start:
                points = " ".join(f"{coord(x[k])},{coord(y[k])}" for k in range(start, i+1))
                node(g, "polyline", points=points, fill="none", stroke=stroke,
                     stroke_width=1, stroke_dasharray=DASH[j], stroke_linejoin="round")
            for k in range(start, i+1):
                if last is None or (x[k] - last >= 9 and (k == i or x[i] - x[k] >= 9)):
                    marker(g, j, x[k], y[k], stroke)
                    last = x[k]


def plot_bars(g, j, x, y, zero, width, n, fill):
    for cx, cy in zip(x, y):
        left = cx + (j - n / 2) * width
        node(g, "rect", x=left + .45, y=min(zero, cy), height=abs(cy - zero),
             width=width - .9, stroke=INK, stroke_width=.55, fill=fill)


def numeric_labels(xs, labs):
    # Keep endpoints and a readable subset of the supplied numeric positions.
    def gap(i, j):
        return xs[j] - xs[i] >= (measure(labs[i]) + measure(labs[j])) / 2 + 5
    require(gap(0, -1), "Insufficient room for x-axis labels")
    for stride in range(1, len(xs) + 1):
        ids = list(range(0, len(xs) - 1, stride)) + [len(xs) - 1]
        if len(ids) <= 13 and all(gap(a, b) for a, b in zip(ids, ids[1:])):
            return ids


def comparison(s, w, profile, color):
    bars = s["kind"] == "bars"
    fields(s, COMMON | {"ylabel", "x", "series", "panels"} |
           (set() if bars else {"include_zero", "reference"}))
    xlab, ylab = (label(s.get(k), k) for k in ("xlabel", "ylabel"))
    x = array(s.get("x"), "x", 1 if bars else 2, 16 if bars else 250)
    if bars:
        xl = [label(c, "category") for c in x]
        distinct(xl, "category")
    else:
        x = [number(c, "x") for c in x]
        require(all(a < b for a, b in zip(x, x[1:])), "Line x values must strictly increase")
        xl = [tick(v) for v in x]
        distinct(xl, "formatted x label. Rescale your x values")
    data = panels(s, len(x), bars)
    names = [name for name, _ in data[0][1]]
    include_zero = s.get("include_zero", True)
    require(type(include_zero) is bool, "include_zero must be a boolean")
    ticks, yl = scale([v for _, series in data for _, vs in series
                       for v in vs if v is not None], include_zero)
    ref = None
    if "reference" in s:
        ref = number(s["reference"], "reference")
        require(x[0] <= ref <= x[-1], "Reference is outside the x-axis range")
    multi = len(data) > 1
    cols = 2 if multi else 1
    ph = 123 if multi else 146
    margin = max(map(measure, yl)) + 7
    extent = 5 if bars else max(measure(xl[0]), measure(xl[-1])) / 2 + 4
    pw = (w - 17) / cols - max(margin, extent) - extent
    require(pw >= 110, "Increase width_mm or rescale the axis labels")
    require(all(measure(name, 9.5) <= pw for name, _ in data), "Shorten panel titles")
    pitch = ph + 43
    h = pitch * (len(data) // cols) + (37 if multi else 20)
    require(measure(xlab, 9.5) <= w - 18 and measure(ylab, 9.5) <= h - 45,
            "Shorten the axis titles")
    keys = [measure(n) + 29 for n in names]
    require(sum(keys) <= w - 5, "Shorten the legend or use fewer series")
    svg = canvas(s, w, h, profile)
    colors = (color, INK, "#555555", "#383838")
    fills = (color, "#bdbdbd", "white", "#696969")
    if bars:
        step = pw / len(x)
        bw = step * .74 / len(names)
        require(bw >= 4 and max(map(measure, xl)) <= step - 3,
                "Crowded bars. Shorten labels, widen plot or split categories.")
        xs = [(i + .5) * step for i in range(len(x))]
        ids = range(len(xs))
    else:
        def xpos(xv):
            return 4 + (pw - 8) * (xv - x[0]) / (x[-1] - x[0])

        xs = [xpos(v) for v in x]
        require(min(v - u for u, v in zip(xs, xs[1:])) >= .45,
                "X values are too close. Use fewer observations or a wider plot.")
        ids = numeric_labels(xs, xl)

    def ypos(v):
        # A positive-only bar series starts on its axis, without a second baseline.
        bottom_pad = 0 if bars and ticks[0] == 0 else 4
        return 4 + (ph - 4 - bottom_pad) * (ticks[-1] - v) / (ticks[-1] - ticks[0])

    for i, (label_text, series) in enumerate(data):
        left = 17 + (i % cols) * (w - 17) / cols + max(margin, extent)
        top = (22 if multi else 6) + (i // cols) * pitch
        g = node(svg, "g", id=f"panel-{i+1}",
                 transform=f"translate({coord(left)} {coord(top)})")
        if multi:
            text(g, pw / 2, -7, label_text, size=9.5, bold=True)
        # All panels have the same axes, legend and scale.
        rule(g, 0, 0, 0, ph)
        rule(g, 0, ph, pw, ph)
        for v, lab in zip(ticks, yl):
            y = ypos(v)
            if v == 0 and not (bars and ticks[0] == 0):
                rule(g, 0, y, pw, y, "#575757", .7, None if bars else "3 2")
            rule(g, -3, y, 0, y)
            text(g, -5, y + 2.75, lab, "end", 8.5)
        for k in ids:
            rule(g, xs[k], ph, xs[k], ph + 3)
            text(g, xs[k], ph + 13, xl[k], size=8.5)
        if ref is not None:
            rule(g, xpos(ref), 0, xpos(ref), ph, "#626262", .65, "1.5 2")
        for j, (_, values) in enumerate(series):
            group = node(g, "g", id=f"panel-{i+1}-series-{j+1}")
            ys = [None if v is None else ypos(v) for v in values]
            if bars:
                plot_bars(group, j, xs, ys, ypos(0), bw, len(names), fills[j])
            else:
                plot_line(group, j, xs, ys, colors[j])

    text(svg, 11, (h - 40) / 2, ylab, size=9.5, rotate=True)
    text(svg, w / 2, h - 26, xlab, size=9.5)
    legend = node(svg, "g", id="legend")
    x0, y0 = (w - sum(keys)) / 2 + 4, h - 10
    for j, name in enumerate(names):
        if bars:
            node(legend, "rect", x=x0 + 5, y=y0 - 3.5, width=10, height=7,
                 fill=fills[j], stroke=INK, stroke_width=.55)
        else:
            rule(legend, x0, y0, x0 + 18, y0, colors[j], 1, DASH[j])
            marker(legend, j, x0 + 9, y0, colors[j])
        text(legend, x0 + 22, y0 + 3, name, "start")
        x0 += keys[j]
    return svg


def render(spec: dict, profile: str) -> str:
    """Return an editable stand-alone SVG without accessing the file system."""
    require(profile in ("cn", "en"), "Use cn or en")
    require(isinstance(spec, dict), "Supply an exhibit object")
    require(spec.get("kind") in ("forest", "line", "bars"), "Use forest, line or bars")
    width = number(spec.get("width_mm", 160), "width_mm")
    require(100 <= width <= 210, "width_mm must be between 100 and 210")
    palette = spec.get("palette", "mono")
    require(palette in ("mono", "duo"), "Use a mono or duo palette")
    draw = forest if spec["kind"] == "forest" else comparison
    svg = draw(spec, width * 72 / 25.4, profile, INK if palette == "mono" else ACCENT)
    ET.indent(svg)
    return ET.tostring(svg, encoding="utf-8", xml_declaration=True).decode("utf-8") + "\n"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("profile", choices=("cn", "en"))
    parser.add_argument("spec", type=Path)
    parser.add_argument("-o", "--output", type=Path, required=True)
    args = parser.parse_args()

    def unique(items):
        obj = dict(items)
        require(len(obj) == len(items), "Duplicate JSON key")
        return obj
    try:
        require(args.output.suffix.lower() == ".svg", "Choose a new .svg path")
        spec = json.loads(args.spec.read_text("utf-8-sig"), object_pairs_hook=unique)
        svg = render(spec, args.profile)
        args.output.parent.mkdir(parents=True, exist_ok=True)
        with args.output.open("xb") as out:
            out.write(svg.encode("utf-8"))
    except (OSError, ValueError, RecursionError) as exc:
        parser.error(str(exc))


if __name__ == "__main__":
    main()
