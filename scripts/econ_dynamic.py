# Copyright (c) 2026 Dylan-yzh
# SPDX-License-Identifier: MIT
"""Dynamic exhibits. Drawing and validation primitives are supplied by the shared renderer."""

_DYNAMIC = {"kind", "title", "note", "width_mm", "palette", "xlabel", "ylabel"}


def _period(value):
    require(type(value) is int, "Use integer periods")
    number(value, "period")
    return value


def _bounds(row):
    lo, hi = (number(row.get(key), key) for key in ("lo", "hi"))
    require(lo <= hi, "Reversed interval")
    return lo, hi


def _frame(s, w, profile, values, include_zero=True):
    xlabel = label(s.get("xlabel"), "xlabel")
    ylabel = label(s.get("ylabel"), "ylabel")
    h = max(235, w * .615)
    top, bottom = 10, h - 61
    ticks, labels = scale(values, include_zero)
    left, right = 31 + max(map(measure, labels)), w - 11
    require(right-left >= 150 and measure(xlabel, 10) <= right-left and
            measure(ylabel, 10) <= bottom-top, "Shorten axis titles or widen the exhibit")
    svg = canvas(s, w, h, profile)
    axes = node(svg, "g", id="axes")

    def y(v):
        return bottom - 5 - (v-ticks[0]) * (bottom-top-10) / (ticks[-1]-ticks[0])

    for value, name in zip(ticks, labels):
        rule(axes, left-3, y(value), left, y(value))
        text(axes, left-6, y(value)+3, name, "end")
        if value == 0 and include_zero:
            rule(axes, left, y(0), right, y(0), "#565656", .75)
        else:
            rule(axes, left, y(value), right, y(value), "#d9dcde", .4)
    rule(axes, left, top, left, bottom)
    rule(axes, left, bottom, right, bottom)
    text(axes, 11, (top+bottom)/2, ylabel, size=10, rotate=True)
    text(axes, (left+right)/2, bottom+31, xlabel, size=10)
    return svg, left, right, top, bottom, y


def _ticks(svg, bottom, w, ticks):
    last = 1
    layer = node(svg, "g", id="x-ticks")
    for x, name in ticks:
        half = measure(name)/2
        require(x-half >= last and x+half <= w-1, "Crowded tick labels. Widen the chart or use shorter units.")
        rule(layer, x, bottom, x, bottom+3)
        text(layer, x, bottom+14, name)
        last = x+half+4


def _whisker(g, x, low, high, color, cap=3.2, weight=1):
    rule(g, x, low, x, high, color, weight)
    for cy in (low, high):
        rule(g, x-cap, cy, x+cap, cy, color, weight)


def _legend(svg, w, bottom, keys):
    widths = [measure(name)+33 for _, name, _ in keys]
    require(sum(widths) <= w, "Shorten legend text or increase width_mm")
    x, y = (w-sum(widths))/2+6, bottom+49
    layer = node(svg, "g", id="legend")
    for (kind, name, color), dx in zip(keys, widths):
        if kind in ("original", "robust", "ci"):
            _whisker(layer, x+8, y+5, y-5, color, 3.5, 1.4 if kind == "robust" else 1)
            if kind == "ci":
                node(layer, "circle", cx=x+8, cy=y, r=2.4, fill=color)
        elif kind == "base":
            node(layer, "circle", cx=x+8, cy=y, r=2.9, fill="white", stroke=color, stroke_width=1)
        elif kind == "cut":
            rule(layer, x+8, y-6, x+8, y+6, color, .85, "3 2")
        else:
            rule(layer, x, y, x+18, y, color, 1.4, "5 2" if kind == "synthetic" else None)
        text(layer, x+22, y+3, name, "start")
        x += dx


def did_event(s, w, profile, color):
    """Render supplied dynamic effects at integer event times relative to a reference period."""
    fields(s, _DYNAMIC | {"rows", "base", "interval", "connect"})
    base, connect = _period(s.get("base")), s.get("connect", False)
    require(base < 0 and type(connect) is bool, "Choose a negative reference and a boolean connect")
    interval = label(s.get("interval"), "interval")
    rows, values = {}, []
    for row in array(s.get("rows"), "rows", 3, 41):
        fields(row, {"period", "estimate", "lo", "hi"})
        t = _period(row.get("period"))
        require(t not in rows, "Duplicate event time")
        if t == base:
            require(set(row) == {"period"}, "Reference period has no estimate or bounds")
            rows[t] = None
        else:
            point = number(row.get("estimate"), "estimate")
            lo, hi = _bounds(row)
            rows[t] = (point, lo, hi)
            values.extend(rows[t])
    require(base in rows and max(rows) >= 0, "Include a reference row and post-treatment data")
    first, last = min(rows), max(rows)
    require(last-first <= 40, "Split long event windows")
    svg, left, right, top, bottom, y = _frame(s, w, profile, values)
    dx = (right-left)/(last-first+1)
    require(dx >= 10, "Widen the event window plot or split it")
    x = lambda t: left + dx*(t-first+.5)
    _ticks(svg, bottom, w, [(x(t), tick(t)) for t in range(first, last+1)])
    # Separate the last pre-period from the first exposed period.
    rule(node(svg, "g", id="intervention"), x(-.5), top, x(-.5), bottom, "#555555", .85, "3 2")
    if connect:
        links = node(svg, "g", id="connections")
        for t in sorted(rows):
            if rows[t] is not None and rows.get(t-1) is not None:
                rule(links, x(t-1), y(rows[t-1][0]), x(t), y(rows[t][0]), color, .7)
    points = node(svg, "g", id="effects")
    for t in sorted(rows):
        if t == base:
            node(points, "circle", id="base", data_period=t, cx=x(t), cy=y(0), r=3.2,
                 fill="white", stroke=INK, stroke_width=1.1)
            continue
        point, lo, hi = rows[t]
        mark = node(points, "g", data_period=t)
        _whisker(mark, x(t), y(lo), y(hi), color)
        node(mark, "circle", cx=x(t), cy=y(point), r=2.85, fill=color)
    cn = profile == "cn"
    _legend(svg, w, bottom, [("ci", interval, color),
                             ("base", ("基期 " if cn else "Reference ") + tick(base), INK),
                             ("cut", "处理开始" if cn else "Treatment onset", "#555555")])
    return svg


def trend_sensitivity(s, w, profile, color):
    """Keep the conventional interval separate from every supplied robust confidence interval."""
    fields(s, _DYNAMIC | {"rows", "original", "interval", "restriction"})
    interval = label(s.get("interval"), "interval")
    require(s.get("restriction") in ("relative", "smoothness"), "Specify relative or smoothness")
    fields(s.get("original"), {"lo", "hi"})
    original = _bounds(s["original"])
    vals, params, intervals = list(original), [], []
    for row in array(s.get("rows"), "rows", 2, 20):
        fields(row, {"m", "lo", "hi"})
        m = number(row.get("m"), "sensitivity parameter")
        require(m >= 0 and (not params or m > params[-1]), "Use increasing nonnegative sensitivity parameters")
        params.append(m)
        intervals.append(_bounds(row))
        vals.extend(intervals[-1])
    svg, left, right, top, bottom, y = _frame(s, w, profile, vals)
    names = [tick(m) for m in params]
    distinct(names, "sensitivity labels")
    cn = profile == "cn"
    orig_name = "原始" if cn else "Original"
    slot = max(measure(orig_name)+12, (right-left)/(len(params)+1))
    baseline = left+slot/2
    divider = left+slot
    margin = max(12, (right-divider)/len(params)/2, max(map(measure, names))/2+3)
    start, end = divider+margin, right-margin
    xv = [start + (end-start)*(m-params[0])/(params[-1]-params[0]) for m in params]
    _ticks(svg, bottom, w, [(baseline, orig_name), *zip(xv, names)])
    require(all(b-a >= 13 for a, b in zip(xv, xv[1:])), "Increase width or separate close parameters")
    rule(svg, divider, top, divider, bottom, "#8a8a8a", .65, "3 2")
    _whisker(node(svg, "g", id="original"), baseline, y(original[0]), y(original[1]), INK, 5, 1.15)
    robust = node(svg, "g", id="robust", data_restriction=s["restriction"])
    for m, x, (lo, hi) in zip(params, xv, intervals):
        _whisker(node(robust, "g", data_m=str(m)), x, y(lo), y(hi), color, 5, 1.5)
    regular = "原始区间" if cn else "Original interval"
    _legend(svg, w, bottom, [("original", regular, INK), ("robust", interval, color)])
    return svg


def synthetic_path(s, w, profile, color):
    """Compare realized and synthetic trajectories while preserving all missing periods."""
    fields(s, _DYNAMIC | {"periods", "intervention", "observed", "synthetic", "step",
                           "observed_label", "synthetic_label"})
    times = [_period(t) for t in array(s.get("periods"), "periods", 3, 250)]
    step = _period(s.get("step", 1))
    require(step > 0 and all(b > a and (b-a) % step == 0 for a, b in zip(times, times[1:])),
            "Use an increasing integer time grid consistent with step")
    onset = _period(s.get("intervention"))
    require(times[0] < onset <= times[-1] and (onset-times[0]) % step == 0,
            "First treatment period must be on the grid, with earlier data")
    labels = [label(s.get(k), k) for k in ("observed_label", "synthetic_label")]
    distinct(labels, "path labels")
    samples = [[None if v is None else number(v, k)
                for v in array(s.get(k), k, len(times), len(times))] for k in ("observed", "synthetic")]
    common = [t for t, a, b in zip(times, *samples) if a is not None and b is not None]
    require(any(t < onset for t in common) and any(t >= onset for t in common),
            "Supply paired observations on both sides of the intervention")
    values = [v for sample in samples for v in sample if v is not None]
    svg, left, right, top, bottom, y = _frame(s, w, profile, values, False)
    pad = max(5, max(measure(tick(t)) for t in times)/2)
    slope = (right-left-2*pad)/(times[-1]-times[0])
    x = lambda t: left + pad + slope*(t-times[0])
    require(min((b-a)*slope for a, b in zip(times, times[1:])) >= .6,
            "Periods are too dense to display")
    # Select sparse labels without changing any observation's x coordinate.
    ticks = [times[0], onset, times[-1]] if onset != times[-1] else [times[0], onset]
    spacing = 2*pad+7
    if any((b-a)*slope < spacing for a, b in zip(ticks, ticks[1:])):
        ticks = [times[0], times[-1]]
    for t in times:
        if all(abs(t-p)*slope >= spacing for p in ticks):
            ticks.append(t)
    _ticks(svg, bottom, w, [(x(t), tick(t)) for t in sorted(ticks)])
    rule(node(svg, "g", id="intervention"), x(onset), top, x(onset), bottom, "#555555", .85, "3 2")

    for key, sample, ink, dash in zip(("observed", "synthetic"), samples, (INK, color), (None, "5 2.6")):
        layer = node(svg, "g", id=key)
        runs = []
        for t, value in zip(times, sample):
            if value is None:
                continue
            if not runs or t - runs[-1][-1][0] != step:
                runs.append([])
            runs[-1].append((t, value))
        for run in runs:
            if len(run) == 1:
                t, v = run[0]
                node(layer, "circle", cx=x(t), cy=y(v), r=2, stroke=ink, stroke_width=.95,
                     fill="white" if dash else ink)
            else:
                node(layer, "polyline", fill="none", stroke=ink, stroke_width=1.45,
                     stroke_dasharray=dash, stroke_linejoin="round",
                     points=" ".join(coord(x(t))+","+coord(y(v)) for t, v in run))
    onset_label = ("干预始于 " if profile == "cn" else "Intervention in ") + tick(onset)
    _legend(svg, w, bottom, [("observed", labels[0], INK), ("synthetic", labels[1], color),
                             ("cut", onset_label, "#555555")])
    return svg
