# Copyright (c) 2026 Dylan-yzh
# SPDX-License-Identifier: MIT
"""Econometric checks rendered with the shared SVG primitives supplied by the driver."""

from bisect import bisect_left, bisect_right
import math


_KEYS = {"title", "note", "kind", "width_mm", "palette", "xlabel"}


def _frame(s, w, profile, tx, lx, ty, ly, ylabel):
    xlabel = label(s.get("xlabel"), "xlabel")
    h = .52*w + 52
    left, right = 28 + max(map(measure, ly)), w - max(map(measure, lx))/2 - 9
    top, bottom = 34, h - 40
    require(measure(xlabel, 10) < right-left and measure(ylabel, 10) < bottom-top,
            "Shorten axis titles or increase width_mm")
    require((right-left)/(len(tx)-1) > max(map(measure, lx))+6 and
            (bottom-top)/(len(ty)-1) > 11, "Crowded scale. Increase figure width or rescale the data.")
    svg = canvas(s, w, h, profile)
    grid = node(svg, "g", id="grid")

    def px(x):
        return left + (x-tx[0])/(tx[-1]-tx[0])*(right-left)

    def py(y):
        return bottom - (y-ty[0])/(ty[-1]-ty[0])*(bottom-top)

    for val, name in zip(ty, ly):
        rule(grid, left, py(val), right, py(val), "#d7dadd", .45)
        text(grid, left-6, py(val)+3, name, "end")
    for val, name in zip(tx, lx):
        rule(grid, px(val), bottom, px(val), bottom+3)
        text(grid, px(val), bottom+14, name)
    rule(grid, left, top, left, bottom)
    rule(grid, left, bottom, right, bottom)
    text(svg, (left+right)/2, bottom+31, xlabel, size=10)
    text(svg, 11, (top+bottom)/2, ylabel, size=10, rotate=True)
    return svg, px, py


def _points(coords):
    return " ".join(f"{coord(x)},{coord(y)}" for x, y in coords)


def placebo_density(s, w, profile, color):
    """Smooth the supplied replications with a fixed-bandwidth Gaussian kernel."""
    fields(s, _KEYS | {"draws", "observed", "bandwidth"})
    cn = profile == "cn"
    h = number(s.get("bandwidth"), "bandwidth")
    require(h > 0, "A positive bandwidth in the units of the estimate is required")
    draws = sorted(number(v, "draw") for v in array(s.get("draws"), "draws", 20, 10000))
    observed = number(s.get("observed"), "observed")
    a, b = min(draws[0], observed)-4*h, max(draws[-1], observed)+4*h
    require(a < b and (b-a)/h <= 300, "The bandwidth is too narrow for this range")
    tx, lx = scale([a, b], False)
    # At least 8 samples per bandwidth, even for very narrow bumps. The
    # truncated summands are beyond 9 standard deviations from each draw.
    steps = max(360, math.ceil((b-a)/h*8))
    normalizer = 1 / (len(draws)*h*math.sqrt(2*math.pi))
    xs = [a + (b-a)*i/steps for i in range(steps+1)]

    def density(x):
        low, high = bisect_left(draws, x-9*h), bisect_right(draws, x+9*h)
        return normalizer * math.fsum(math.exp(-.5*((x-d)/h)**2) for d in draws[low:high])

    ys = [density(x) for x in xs]
    ty, ly = scale([0, max(ys)])
    svg, px, py = _frame(s, w, profile, tx, lx, ty, ly, "概率密度" if cn else "Density")
    path = [(px(x), py(y)) for x, y in zip(xs, ys)]
    shade = "#ececec" if color == INK else "#e1eef2"
    curve = node(svg, "g", id="kde", data_draws=len(draws), data_bandwidth=str(h))
    node(curve, "polygon", points=_points([(px(a), py(0)), *path, (px(b), py(0))]), fill=shade)
    node(curve, "polyline", points=_points(path), stroke=color, stroke_width=1.25,
         stroke_linejoin="round", fill="none")
    ref = node(svg, "g", id="observed", data_value=str(observed))
    rule(ref, px(observed), py(0), px(observed), py(ty[-1]), INK, 1.15, "5 2.5")
    first = (f"安慰剂估计（{len(draws)} 次，带宽 {tick(h)}）" if cn else
             f"Placebo draws (N = {len(draws)}, bandwidth = {tick(h)})")
    second = ("实际估计值" if cn else "Observed estimate") + " = " + tick(observed)
    _pair_key(svg, w, first, second, color)
    return svg


def _pair_key(svg, w, first, second, color, shade=None):
    total = measure(first) + measure(second) + 65
    require(total <= w-6, "Use a wider figure or shorter legend labels")
    x = (w-total)/2
    key = node(svg, "g", id="legend")
    rule(key, x, 15, x+19, 15, color, 1.25)
    text(key, x+24, 18, first, "start")
    x += 41+measure(first)
    if shade:
        node(key, "rect", x=x, y=11, width=19, height=8, fill=shade, stroke=color, stroke_width=.4)
    else:
        rule(key, x, 15, x+19, 15, INK, 1.15, "5 2.5")
    text(key, x+24, 18, second, "start")


def robustness_forest(s, w, profile, color):
    """Keep the supplied row order, exact interval endpoints and explicit baseline."""
    fields(s, _KEYS | {"rows", "interval", "digits"})
    rows, anchors = [], []
    for i, row in enumerate(array(s.get("rows"), "rows", 2, 18), 1):
        fields(row, {"label", "group", "baseline", "estimate", "lo", "hi"})
        require(type(row.get("baseline", False)) is bool, "baseline must be true or false")
        if row.get("baseline", False):
            anchors.append(i)
        rows.append({k: v for k, v in row.items() if k != "baseline"})
    require(len(anchors) == 1, "Identify exactly one baseline specification")
    svg = forest(dict(s, rows=rows), w, profile, color)
    group = svg.find(f"g[@id='row-{anchors[0]}']")
    group.set("data-baseline", "true")
    for item in group.findall("text"):
        item.set("font-weight", "bold")
    for edge in group.findall("line")[1:]:
        edge.set("stroke-width", "1.35")
    point = group.find("circle")
    x, y = float(point.get("cx")), float(point.get("cy"))
    group.remove(point)
    node(group, "rect", x=x-3, y=y-3, width=6, height=6, fill=color)
    return svg


def marginal_effects(s, w, profile, color):
    """Plot reported subgroup intervals or a conditional effect over observed support."""
    cn = profile == "cn"
    if s.get("mode") == "groups":
        fields(s, _KEYS | {"mode", "rows", "interval", "digits"})
        array(s.get("rows"), "rows", 2, 18)
        svg = forest({k: v for k, v in s.items() if k != "mode"}, w, profile, color)
        svg.find("g[@id='headers']/text").text = "分组" if cn else "Subgroup"
        return svg

    fields(s, _KEYS | {"mode", "points", "interval", "ylabel"})
    require(s.get("mode", "continuous") == "continuous", "Choose continuous or groups")
    interval = label(s.get("interval"), "interval")
    ylabel = label(s.get("ylabel"), "ylabel")
    xs, vals, segments = [], [], [[]]
    for row in array(s.get("points"), "points", 2, 500):
        keys = ("estimate", "lo", "hi")
        fields(row, {"x", *keys})
        x = number(row.get("x"), "x")
        require(not xs or x > xs[-1], "Use distinct increasing moderator values")
        xs.append(x)
        require(all(k in row for k in keys), "Supply estimate, lo and hi on every row")
        if all(row[k] is None for k in keys):
            if segments[-1]:
                segments.append([])
            continue
        point, lo, hi = (number(row[k], k) for k in keys)
        require(lo <= hi, "Reversed interval endpoints")
        vals.extend((lo, point, hi))
        segments[-1].append((x, point, lo, hi))
    require(len(vals) >= 6, "Provide at least two observed estimates")
    tx, lx = scale(xs, False)
    ty, ly = scale(vals)
    svg, px, py = _frame(s, w, profile, tx, lx, ty, ly, ylabel)
    shade = "#dedede" if color == INK else "#cde3ec"
    bands = node(svg, "g", id="bands")
    rule(node(svg, "g", id="zero"), px(tx[0]), py(0), px(tx[-1]), py(0), INK, .75, "4 2")
    curves = node(svg, "g", id="effects")
    for run in segments:
        if not run:
            continue
        if len(run) == 1:
            x, est, lo, hi = run[0]
            rule(bands, px(x), py(lo), px(x), py(hi), color, .9)
            node(curves, "circle", cx=px(x), cy=py(est), r=2.15, fill=color)
            continue
        edge = [(px(x), py(hi)) for x, _, _, hi in run]
        edge.extend((px(x), py(lo)) for x, _, lo, _ in reversed(run))
        node(bands, "polygon", points=_points(edge), fill=shade, fill_opacity=.82,
             stroke=color, stroke_width=.4)
        node(curves, "polyline", points=_points((px(x), py(y)) for x, y, _, _ in run),
             fill="none", stroke=color, stroke_width=1.5, stroke_linejoin="round")
    _pair_key(svg, w, "边际效应" if cn else "Marginal effect", interval, color, shade)
    return svg
