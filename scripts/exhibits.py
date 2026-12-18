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


def swatches(svg):
    pattern = node(node(svg, "defs"), "pattern", id="missing", width=5, height=5,
                   patternUnits="userSpaceOnUse")
    node(pattern, "rect", width=5, height=5, fill="#f4f4f4")
    rule(pattern, 0, 5, 5, 0, "#aaaaaa", .7)
    return "url(#missing)"


def geometry(data, projection):
    """Validate inline 2-D geometry and project to a Cartesian plane, y up."""
    require(isinstance(data, dict) and data.get("type") == "FeatureCollection",
            "Supply an inline FeatureCollection")
    require(projection in ("planar", "albers48", "equirectangular"), "Specify a projection")
    regions, xs, ys = {}, [], []
    rad = math.radians
    p1, p2 = map(rad, (29.5, 45.5))
    n = (math.sin(p1) + math.sin(p2)) / 2
    c = math.cos(p1)**2 + 2 * n * math.sin(p1)

    def project(point):
        x, y = (number(v, "coordinate") for v in array(point, "position", 2, 2))
        if projection == "albers48":
            require(-126 <= x <= -65 and 23 <= y <= 51, "Expected contiguous US lon/lat")
            rho = math.sqrt(c - 2 * n * math.sin(rad(y))) / n
            theta = n * rad(x + 96)
            x, y = rho * math.sin(theta), -rho * math.cos(theta)
        elif projection == "equirectangular":
            require(abs(x) <= 180 and abs(y) <= 90, "Expected longitude, latitude")
        xs.append(x)
        ys.append(y)
        require(len(xs) <= 50000, "Simplify boundaries to at most 50000 positions")
        return x, y

    for f in array(data.get("features"), "features", 1, 500):
        require(isinstance(f, dict) and f.get("type") == "Feature", "Expected a Feature")
        key = label(f.get("id"), "feature id", 60)
        require(key == f["id"] and key not in regions, "Duplicate or noncanonical feature id")
        obj = f.get("geometry")
        require(isinstance(obj, dict) and obj.get("type") in ("Polygon", "MultiPolygon"),
                "Use Polygon or MultiPolygon")
        coords = obj.get("coordinates")
        polys = [coords] if obj["type"] == "Polygon" else coords
        regions[key] = []
        for poly in array(polys, "polygons", 1, 2000):
            rings = []
            for ring in array(poly, "rings", 1, 1000):
                pts = [project(v) for v in array(ring, "ring", 4, 50000)]
                require(pts[0] == pts[-1], "Close all polygon rings")
                if projection == "equirectangular":
                    require(all(abs(a[0]-b[0]) <= 180 for a, b in zip(pts, pts[1:])),
                            "Split polygons at the antimeridian")
                x0, y0 = pts[0]
                area = math.fsum((a-x0)*(d-y0) - (b-y0)*(c1-x0)
                                 for (a, b), (c1, d) in zip(pts, pts[1:]))
                require(area != 0, "Degenerate polygon ring")
                rings.append(pts[:-1])
            regions[key].append(rings)
    return regions, min(xs), max(xs), min(ys), max(ys)


CHINA_BASE = "bddee5487ab15591f9f3b4c83dd35bc6fde077390dcb9b6ca8aeec7807c1ef74"
CHINA_INDEX = "165b6847dec094cb8c47d3a011f187bacb5939f65b6e25d78398771708cbf8ea"


def china_layer(s, w, profile, color):
    """Paste the complete, digest-pinned official sheet under a local symbol layer."""
    import base64
    import hashlib
    from bisect import bisect_right

    fields(s, (COMMON - {"xlabel"}) | {"basemap", "level", "unit", "breaks", "values"})
    level = s.get("level")
    require(level in ("province", "city"), "Use province or city")
    province = level == "province"
    cn = profile == "cn"
    folder = Path(__file__).resolve().parents[1] / "assets" / "china"
    data = (folder / "anchors.json").read_bytes().replace(b"\r\n", b"\n")
    require(hashlib.sha256(data).hexdigest() == CHINA_INDEX, "Unexpected China map index")
    locations = json.loads(data)[level]
    raw = s.get("values")
    require(isinstance(raw, dict) and raw.keys() <= locations.keys(),
            "Use six-digit strings from the selected China level in anchors.json")
    values = {k: number(v, "observation") for k, v in raw.items() if v is not None}
    require(values, "Supply observed regional values")
    breaks = [number(v, "break") for v in array(s.get("breaks"), "breaks", 1, 4)]
    require(all(a < b for a, b in zip(breaks, breaks[1:])), "Sort distinct breaks")
    distinct([tick(v) for v in breaks], "break labels")
    unit = label(s.get("unit"), "unit")
    title = label(s.get("title"), "title")
    require(measure(title, 12) <= w-10, "Shorten the map title")
    keys = ["< " + tick(breaks[0])]
    keys.extend(f"[{tick(a)}, {tick(b)})" for a, b in zip(breaks, breaks[1:]))
    keys.append("≥ " + tick(breaks[-1]))
    colors = (["#ffffff", "#c8c8c8", "#929292", "#565656", "#151515"] if color == INK
              else ["#fff7ca", "#ffbb54", "#e46c36", "#8e2d59", "#34164e"])
    fills = [colors[round(i*4/len(breaks))] for i in range(len(keys))]
    widths = [measure(name, 8.5)+21 for name in keys]
    legend_width = sum(widths)+measure(unit, 9)+14
    require(legend_width < w-6, "Reduce classes or shorten units")
    base = (folder / "GS-2021-5448.jpg").read_bytes()
    require(hashlib.sha256(base).hexdigest() == CHINA_BASE, "Official basemap checksum mismatch")
    hmap = w*7257/10336
    h = hmap+84
    svg = canvas(s, w, h, profile)
    text(svg, w/2, 14, title, size=12, bold=True)
    text(svg, w/2, 27, "内部专题草图 · 公开使用前须另行送审" if cn else
         "Working layer · Separate map review required before publication", size=8)
    sheet = node(svg, "g", id="official-sheet")
    node(sheet, "image", x=0, y=34, width=w, height=hmap, preserveAspectRatio="xMidYMid meet",
         href="data:image/jpeg;base64," + base64.b64encode(base).decode("ascii"))
    # Positions are measured on this sheet, including Sansha in its inset.
    # Do not geocode, redraw, clip, stretch or simplify the geographic image.
    layer = node(svg, "g", id="observations", data_level=level, style="mix-blend-mode:multiply",
                 transform=f"translate(0 34) scale({w/10336:.12g})")
    for code, (name, x, y) in locations.items():
        if code not in values:
            continue
        value = values[code]
        i = bisect_right(breaks, value)
        separation = min(math.hypot(x-a, y-b) for _, a, b in locations.values() if (x, y) != (a, b))
        # Restrict symbols near frontier lines and in the South China Sea inset.
        maximum = 72 if province else 37
        if code in ("210600", "231100", "450600", "460300", "440300", "440400",
                    "810000", "820000"):
            maximum = 8 if code in ("210600", "231100") else 18
        r = min(maximum, separation*.44)
        mark = node(layer, "g", data_id=code, data_bin=i)
        node(mark, "title").text = f"{name} · {code} · {tick(value)}"
        node(mark, "circle", cx=x, cy=y, r=r, fill=fills[i], fill_opacity=.82,
             stroke="#241931", stroke_width=min(r*.15, 4))
    x = (w-legend_width)/2
    legend = node(svg, "g", id="legend")
    text(legend, x, h-35, unit, "start", bold=True)
    x += measure(unit)+14
    for name, fill, width in zip(keys, fills, widths):
        node(legend, "circle", cx=x+4, cy=h-38, r=3.5, fill=fill, stroke=INK, stroke_width=.5)
        text(legend, x+12, h-35, name, "start", size=8.5)
        x += width
    total = f"{len(values)}/{len(locations)}"
    if cn:
        line = ("省级行政区" if province else "地级市") + f" · {total} 有值 · 标记位于行政中心，缺失不绘点"
        source = "底图 GS(2021)5448号 · 自然资源部监制 · 审图号仅适用于原图"
    else:
        line = ("Provincial units" if province else "Prefecture-level cities") + f" · {total} observed · Missing omitted"
        source = "Base only · GS(2021)5448 · Ministry of Natural Resources, China"
    text(svg, w/2, h-20, line, size=8)
    text(svg, w/2, h-7, source, size=8)
    return svg


def choropleth(s, w, profile, color):
    if s.get("basemap") == "china":
        return china_layer(s, w, profile, color)
    from bisect import bisect_right
    fields(s, (COMMON - {"xlabel"}) | {"geography", "projection", "values", "breaks", "unit"})
    regions, xmin, xmax, ymin, ymax = geometry(s.get("geography"), s.get("projection"))
    unit = label(s.get("unit"), "unit")
    require(measure(unit, 10) <= w - 16, "Shorten unit")
    cuts = [number(v, "break") for v in array(s.get("breaks"), "breaks", 1, 5)]
    require(all(a < b for a, b in zip(cuts, cuts[1:])), "Use strictly increasing breaks")
    distinct([tick(v) for v in cuts], "break labels")
    values = s.get("values")
    require(isinstance(values, dict) and values.keys() <= regions.keys(), "Unknown map id")
    values = {k: number(v, "regional value") for k, v in values.items() if v is not None}
    require(values, "No observed regional values")
    palette = (["#f2f2f2", "#d0d0d0", "#aaaaaa", "#818181", "#585858", "#242424"]
               if color == INK else
               ["#edf5f8", "#c4e1e6", "#87c2cc", "#4998ae", "#236581", "#103952"])
    fills = [palette[round(i*5/len(cuts))] for i in range(len(cuts)+1)]
    keys = ["< " + tick(cuts[0])] + [f"[{tick(a)}, {tick(b)})" for a, b in zip(cuts, cuts[1:])]
    keys.append("≥ " + tick(cuts[-1]))
    ratio = min((w-16)/(xmax-xmin), .63*w/(ymax-ymin))
    h = (ymax-ymin)*ratio + 56
    svg = canvas(s, w, h, profile)
    if len(values) < len(regions):
        keys.append("缺失" if profile == "cn" else "No data")
        fills.append(swatches(svg))
    text(svg, w/2, 13, unit, size=10, bold=True)
    layer = node(svg, "g", id="regions", fill_rule="evenodd", stroke="#566675",
                 stroke_width=.32, stroke_linejoin="round")
    for key, polygons in regions.items():
        value = values.get(key)
        fill = fills[-1] if value is None else fills[bisect_right(cuts, value)]
        region = node(layer, "g", data_id=key, fill=fill)
        node(region, "title").text = key + " · " + (keys[-1] if value is None else tick(value))
        for rings in polygons:
            path = []
            for ring in rings:
                points = [coord(w/2 + (x-(xmax+xmin)/2)*ratio) + "," +
                          coord(22 + (ymax-y)*ratio) for x, y in ring]
                path.append("M" + " ".join(points) + "Z")
            node(region, "path", d="".join(path))
    widths = [measure(key) + 30 for key in keys]
    require(sum(widths) <= w, "Reduce breaks or shorten labels")
    x = (w - sum(widths))/2 + 6
    legend = node(svg, "g", id="legend")
    for name, fill, width in zip(keys, fills, widths):
        node(legend, "rect", x=x, y=h-17, width=14, height=9, fill=fill,
             stroke="#566675", stroke_width=.4)
        text(legend, x+18, h-9.5, name, "start")
        x += width
    return svg


def scatter(s, w, profile, color):
    fields(s, COMMON | {"ylabel", "series", "fit"})
    xlabel, ylabel = (label(s.get(k), k) for k in ("xlabel", "ylabel"))
    fit = s.get("fit", "none")
    require(fit in ("none", "ols"), "Choose none or ols")
    names, series = [], []
    for row in array(s.get("series"), "series", 1, 3):
        fields(row, {"label", "points"})
        names.append(label(row.get("label"), "series"))
        series.append([tuple(number(v, "point") for v in array(pair, "point", 2, 2))
                       for pair in array(row.get("points"), "points", 1, 2000)])
    distinct(names, "series")
    xs, ys = zip(*(pt for group in series for pt in group))
    line = []
    if fit == "ols":
        require(min(xs) < max(xs) and len(xs) >= 3, "OLS requires varying x and at least 3 points")
        mx, my = math.fsum(xs)/len(xs), math.fsum(ys)/len(ys)
        beta = math.fsum((x-mx)*(y-my) for x, y in zip(xs, ys))/math.fsum((x-mx)**2 for x in xs)
        line = [(x, my + beta*(x-mx)) for x in (min(xs), max(xs))]
        names.append("全样本线性拟合" if profile == "cn" else "Pooled OLS")
    tx, lx = scale(xs, False)
    ty, ly = scale([*ys, *(y for _, y in line)], False)
    h = .64*w + 38
    left, right, top, bottom = 32 + max(map(measure, ly)), w-9-max(map(measure, lx))/2, 12, h-60
    require((right-left)/(len(tx)-1) >= max(map(measure, lx))+5 and
            measure(xlabel, 10) <= right-left and measure(ylabel, 10) <= bottom-top,
            "Shorten axis labels or rescale the data")
    widths = [measure(name) + 32 for name in names]
    require(sum(widths) <= w-4, "Shorten legend labels")
    svg = canvas(s, w, h, profile)

    def px(x):
        return left + 5 + (x-tx[0])/(tx[-1]-tx[0])*(right-left-10)

    def py(y):
        return bottom - 5 - (y-ty[0])/(ty[-1]-ty[0])*(bottom-top-10)

    for y, name in zip(ty, ly):
        rule(svg, left, py(y), right, py(y), "#d1d5d7", .45)
        text(svg, left-6, py(y)+3, name, "end")
    for x, name in zip(tx, lx):
        rule(svg, px(x), bottom, px(x), bottom+3)
        text(svg, px(x), bottom+14, name)
    rule(svg, left, top, left, bottom)
    rule(svg, left, bottom, right, bottom)
    text(svg, 12, (bottom+top)/2, ylabel, size=10, rotate=True)
    text(svg, (left+right)/2, bottom+31, xlabel, size=10)

    def symbol(g, i, x, y):
        if i == 0:
            node(g, "circle", cx=x, cy=y, r=2.7, fill=color, fill_opacity=.76)
        elif i == 1:
            node(g, "path", d=f"M{coord(x)},{coord(y-3.6)}l3.6,3.6 -3.6,3.6 -3.6,-3.6Z",
                 fill="none", stroke=INK if color == INK else "#a44a20", stroke_width=1)
        else:
            rule(g, x-3, y, x+3, y, weight=1.1)
            rule(g, x, y-3, x, y+3, weight=1.1)

    for i, points in enumerate(series):
        layer = node(svg, "g", id=f"series-{i+1}")
        for x, y in points:
            symbol(layer, i, px(x), py(y))
    if line:
        (x1, y1), (x2, y2) = line
        rule(node(svg, "g", id="fit"), px(x1), py(y1), px(x2), py(y2), weight=1.15, dash="6 2")
    legend = node(svg, "g", id="legend")
    x = (w - sum(widths))/2 + 5
    for i, (name, width) in enumerate(zip(names, widths)):
        if i < len(series):
            symbol(legend, i, x+8, h-11)
        else:
            rule(legend, x, h-11, x+17, h-11, weight=1.15, dash="6 2")
        text(legend, x+21, h-8, name, "start")
        x += width
    return svg


def heatmap(s, w, profile, color):
    fields(s, (COMMON - {"xlabel"}) | {"rows", "columns", "values", "mode", "limit", "digits", "unit"})
    mode = s.get("mode", "correlation")
    require(mode in ("correlation", "signed"), "Choose correlation or signed")
    unit = label(s.get("unit"), "unit")
    rows, cols = ([label(v, k) for v in array(s.get(k), k, 1, 12)] for k in ("rows", "columns"))
    distinct(rows, "rows")
    distinct(cols, "columns")
    limit = number(s.get("limit", 1), "limit")
    require(limit > 0 and (mode == "correlation" or "limit" in s), "Set a positive scale limit")
    digits = s.get("digits", 2)
    require(type(digits) == int and 0 <= digits <= 4, "Use 0 to 4 decimals")
    data = [[None if v is None else number(v, "cell")
             for v in array(row, "cells", len(cols), len(cols))]
            for row in array(s.get("values"), "rows", len(rows), len(rows))]
    observed = [v for row in data for v in row if v is not None]
    require(observed and max(map(abs, observed)) <= limit, "Check scale limit and observed cells")
    if mode == "correlation":
        require(limit == 1 and rows == cols and all(data[i][i] == 1 for i in range(len(rows))),
                "Correlation requires matching labels, unit diagonal and unit limit")
        require(all(list(col) == row for col, row in zip(zip(*data), data)), "Asymmetric correlation")

    def fmt(v):
        if v is None:
            return "—"
        value = f"{v or 0:.{digits}f}"
        require(not v or float(value) != 0, "Increase precision or rescale near-zero cells")
        return value.replace("-", "−")

    def shade(t):
        end = ((38, 38, 38) if color == INK else
               (161, 67, 26) if t < 0 else (23, 80, 114))
        rgb = [round(249 + abs(t)*(x-249)) for x in end]
        return "#" + "".join(f"{v:02x}" for v in rgb)

    left = max(map(measure, rows)) + 14
    right = max(measure(tick(limit * i / 2)) for i in range(-2, 3)) + 39
    dx = (w-left-right)/len(cols)
    dy = min(39, max(21, dx*.75))
    h = 55 + dy*len(rows)
    require(max([measure(fmt(v)) for v in observed] + list(map(measure, cols))) + 4 <= dx
            and measure(unit, 10) <= w-14, "Shorten labels, split the matrix or use a wider figure")
    svg = canvas(s, w, h, profile)
    missing = swatches(svg)
    text(svg, w/2, 14, unit, size=10, bold=True)
    top = 42
    for j, col in enumerate(cols):
        text(svg, left+(j+.5)*dx, top-7, col)
    grid = node(svg, "g", id="matrix")
    for i, row in enumerate(data):
        y = top + i*dy
        text(svg, left-7, y+dy/2+3, rows[i], "end")
        for j, v in enumerate(row):
            x = left + j*dx
            fill = missing if v is None else shade(v/limit)
            node(grid, "rect", x=x, y=y, width=dx, height=dy, fill=fill, stroke="white", stroke_width=1)
            text(grid, x+dx/2, y+dy/2+3, fmt(v))
            if v is not None:
                rgb = [int(fill[k:k+2], 16)/255 for k in (1, 3, 5)]
                lum = sum(a*((b+.055)/1.055)**2.4 for a, b in zip((.2126, .7152, .0722), rgb))
                grid[-1].set("fill", "#ffffff" if lum < .18 else "#000000")
    legend = node(svg, "g", id="legend")
    x, height = w-right+15, dy*len(rows)
    ramp = node(svg.find("defs"), "linearGradient", id="scale", x1="0%", y1="0%", x2="0%", y2="100%")
    for val in (1, 0, -1):
        node(ramp, "stop", offset=f"{(1-val)*50}%", stop_color=shade(val))
    node(legend, "rect", x=x, y=top, width=9, height=height, fill="url(#scale)")
    steps = 4 if height >= 62 else 2 if height >= 30 else 1
    for i in range(steps+1):
        text(legend, x+13, top+height*i/steps+3, tick(limit*(1-2*i/steps)), "start")
    return svg


def render(spec: dict, profile: str) -> str:
    """Return an editable stand-alone SVG using only the data supplied and fixed bundled assets."""
    require(profile in ("cn", "en"), "Use cn or en")
    require(isinstance(spec, dict), "Supply an exhibit object")
    renderers = {"forest": forest, "line": comparison, "bars": comparison,
                 "map": choropleth, "scatter": scatter, "heatmap": heatmap}
    require(isinstance(spec.get("kind"), str) and spec["kind"] in renderers,
            "Use forest, line, bars, map, scatter or heatmap")
    width = number(spec.get("width_mm", 160), "width_mm")
    require(100 <= width <= 210, "width_mm must be between 100 and 210")
    palette = spec.get("palette", "duo" if spec.get("basemap") == "china" else "mono")
    require(palette in ("mono", "duo"), "Use a mono or duo palette")
    draw = renderers[spec["kind"]]
    svg = draw(spec, width * 72 / 25.4, profile, INK if palette == "mono" else ACCENT)
    ET.indent(svg)
    return ET.tostring(svg, encoding="utf-8", xml_declaration=True).decode("utf-8") + "\n"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("profile", choices=("cn", "en"))
    parser.add_argument("spec", type=Path)
    parser.add_argument("-o", "--output", type=Path, required=True)
    parser.add_argument("--expect-kind", choices=("map", "scatter", "heatmap"))
    args = parser.parse_args()

    def unique(items):
        obj = dict(items)
        require(len(obj) == len(items), "Duplicate JSON key")
        return obj
    try:
        require(args.output.suffix.lower() == ".svg", "Choose a new .svg path")
        spec = json.loads(args.spec.read_text("utf-8-sig"), object_pairs_hook=unique)
        if args.expect_kind:
            require(isinstance(spec, dict) and spec.get("kind") == args.expect_kind,
                    "Expected kind " + args.expect_kind)
        svg = render(spec, args.profile)
        args.output.parent.mkdir(parents=True, exist_ok=True)
        with args.output.open("xb") as out:
            out.write(svg.encode("utf-8"))
    except (OSError, ValueError, RecursionError) as exc:
        parser.error(str(exc))


if __name__ == "__main__":
    main()
