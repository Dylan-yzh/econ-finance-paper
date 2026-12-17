# Copyright (c) 2026 Dylan-yzh
# SPDX-License-Identifier: MIT

#!/usr/bin/env python3
"""Portable, data-only typesetting for event plots and economic diagrams."""
from __future__ import annotations

import argparse
import csv
import json
import math
from pathlib import Path
import re
import sys
from xml.etree import ElementTree as ET

FONT = "Times New Roman, SimSun, Songti SC, Noto Serif CJK SC, serif"
INK = "#111"
FS = 9.5


def check(ok, message):
    if not ok:
        raise ValueError(message)


def label(value, key, multiline=False):
    check(isinstance(value, str) and value.strip(), f"{key} must be non-empty text")
    check(not re.search(r"[\x00-\x09\x0b-\x1f\x7f\ud800-\udfff\ufffe\uffff]", value),
          f"{key} contains invalid characters")
    check(multiline or "\n" not in value, f"Unexpected newline in {key}")
    return value.strip()


def metric(s, size=FS):
    # Conservative advance estimates for common serif fonts. No machine-specific font file.
    def em(c):
        if c in ".,:;'!| ilI1()[]":
            return .56 if c == "1" else .4
        if c in "mwMW@%&":
            return 1.04
        if c in "−0123456789-+":
            return .61
        if c.isascii():
            return .79 if c.isupper() else .61
        return 1.04
    return sum(em(c) for c in s) * size


def wrap(text, width):
    result = []
    for raw in text.split("\n"):
        line = ""
        for token in re.findall(r"[A-Za-z0-9_./%+\-]+|.", raw):
            if metric(line + token) > width and line.strip():
                result.append(line.strip())
                line = ""
            for ch in token:
                if metric(line + ch) > width and line.strip():
                    result.append(line.strip())
                    line = ""
                if line or ch != " ":
                    line += ch
        if line.strip():
            result.append(line.strip())
    check(result and len(result) <= 6, "Shorten the label or use fewer branches/levels")
    return result


def num(v):
    check(math.isfinite(v), "Non-finite SVG coordinate")
    return f"{v:.3f}".rstrip("0").rstrip(".")


def element(parent, tag, **attrs):
    clean = {k.replace("_", "-"): (num(v) if isinstance(v, (int, float)) else v)
             for k, v in attrs.items() if v is not None}
    return ET.SubElement(parent, tag, clean)


def canvas(width, height, title):
    s = ET.Element("svg", xmlns="http://www.w3.org/2000/svg", version="1.1",
                   width=num(width * 25.4 / 72) + "mm", height=num(height * 25.4 / 72) + "mm",
                   viewBox=f"0 0 {num(width)} {num(height)}", role="img")
    element(s, "title").text = title
    element(s, "rect", x=0, y=0, width=width, height=height, fill="white")
    return s


def text(group, x, y, value, size=FS, anchor="middle", rotate=False):
    transform = f"rotate(-90 {num(x)} {num(y)})" if rotate else None
    element(group, "text", x=x, y=y, font_family=FONT, font_size=size,
            text_anchor=anchor, transform=transform, fill=INK).text = value


def line(g, x0, y0, x1, y1, stroke=.68, dashed=False):
    element(g, "line", x1=x0, y1=y0, x2=x1, y2=y1, stroke=INK,
            stroke_width=stroke, stroke_dasharray="3 2" if dashed else None)


def numeric(raw, key):
    value = float(raw)
    check(math.isfinite(value) and (value == 0 or 1e-100 <= abs(value) <= 1e100),
          f"{key} must be finite, between 1e-100 and 1e100 in magnitude, or zero")
    return value


def read_event(path, base):
    panels, periods, anchors = {}, {}, set()
    with path.open(encoding="utf-8-sig", newline="") as src:
        reader = csv.DictReader(src)
        fields = reader.fieldnames or []
        check(len(fields) == len(set(fields)) and set(fields) >= {"period", "estimate", "lo", "hi"},
              "Use unique headers including period,estimate,lo,hi")
        for r in reader:
            detail = f"{path.name}, line {reader.line_num}"
            check(None not in r and None not in r.values(), f"{detail}: inconsistent column count")
            r = {k: v.strip() for k, v in r.items()}
            panel = label(r["panel"], detail) if "panel" in r else ""
            t = label(r["period"], detail)
            periods[t] = None
            record = panels.setdefault(panel, {})
            check(t not in record, f"{detail}: duplicate period within panel")
            mean, low, high = r["estimate"], r["lo"], r["hi"]
            k = r.get("kind") or ("base" if t == base else "estimate" if mean else "missing")
            check(k in {"base", "estimate", "missing"}, f"{detail}: invalid kind")
            if base is not None:
                check((k == "base") == (t == base), f"{detail}: inconsistent --base and kind")
            if k == "base":
                check(not (low or high) and (not mean or numeric(mean, detail) == 0),
                      f"{detail}: normalized base must have zero or blank estimate and no interval")
                anchors.add(t)
                record[t] = ("base", 0, None, None)
            elif k == "missing":
                check(not any((mean, low, high)), f"{detail}: missing observation has values")
                record[t] = ("missing", None, None, None)
            else:
                check(mean and low and high, f"{detail}: estimate and both bounds required")
                mid, lo, hi = [numeric(v, detail) for v in (mean, low, high)]
                check(lo <= hi, f"{detail}: lo exceeds hi")
                record[t] = ("estimate", mid, lo, hi)
    check(panels, "No event data")
    check(len(anchors) <= 1 and (base is None or anchors == {base}), "Base absent or inconsistent")
    for name, series in panels.items():
        check(any(q[0] == "estimate" for q in series.values()), f"{name}: no estimates")
        for t in anchors:
            check(t in series and series[t][0] == "base", f"{name}: base missing or inconsistent")
    return panels, list(periods)


def scale(panels):
    data = [0.] + [v for items in panels.values() for q in items.values()
                   if q[0] == "estimate" for v in q[1:]]
    bottom, top = min(data), max(data)
    if bottom == top:
        return -1, 1, [-1, -.5, 0, .5, 1]
    approx = (top - bottom) / 5
    power = 10 ** math.floor(math.log10(approx))
    step = next(a * power for a in (1, 2, 2.5, 5, 10, 20) if a * power >= approx)
    start, end = math.floor(bottom / step), math.ceil(top / step)
    # Include all estimates and both ends of every interval, with a little padding.
    return (start-.24) * step, (end+.24) * step, [i * step for i in range(start, end+1)]


def event(args, width):
    panels, periods = read_event(args.input, args.base)
    numeric_time = all(re.fullmatch(r"[+-]?\d+(?:\.\d+)?", t) for t in periods)
    if not args.categorical:
        check(numeric_time, "Non-numeric periods require --categorical")
        periods.sort(key=float)
        positions = [numeric(t, "period") for t in periods]
        check(len(set(positions)) == len(periods), "Duplicate numeric periods under different labels")
    else:
        positions = list(range(len(periods)))
    ncols = min(len(panels), args.columns)
    nrows = math.ceil(len(panels) / ncols)
    pw, ph = width / ncols, (206 if ncols == 1 else 158)
    left, right, ylabs = scale(panels)
    yt = [format(v, ".7g").replace("-", "−") for v in ylabs]
    ylab, xlab = label(args.ylabel, "ylabel"), label(args.xlabel, "xlabel")
    check(metric(ylab, 9) < ph - 8, "Shorten --ylabel")
    check(metric(xlab, 9) < pw - 14, "Shorten --xlabel")
    svg = canvas(width, ph*nrows, args.title or "Event study")
    for i, (title, series) in enumerate(panels.items()):
        px, py = i % ncols * pw, i // ncols * ph
        panel = element(svg, "g", id=f"panel-{i+1}")
        check(metric(title, FS) < pw - 6, f"Panel heading too wide: {title}")
        if title:
            text(panel, px+pw/2, py+11, title)
        x0, x1 = px + 22 + max(metric(t, 8.5) for t in yt), px + pw-8
        y0, y1 = py+(23 if title else 9), py+ph-33
        check(x1 - x0 > 70, "Plot too narrow; use one column or increase width")
        def y(v):
            return y1 - (y1-y0) * (v-left) / (right-left)
        margin = max(10, max(metric(t, 8.5) for t in periods)/2 + 3)
        usable = x1 - x0 - 2*margin
        check(usable > 10, "Period labels are too wide")
        line(panel, x0, y0, x0, y1)
        line(panel, x0, y1, x1, y1)
        line(panel, x0, y(0), x1, y(0), .58, True)
        for v, tick in zip(ylabs, yt):
            line(panel, x0-2.4, y(v), x0, y(v))
            text(panel, x0-4, y(v)+2.9, tick, 8.5, "end")
        text(panel, px+10, (y1+y0)/2, ylab, 9, rotate=True)
        text(panel, (x0+x1)/2, y1+28, xlab, 9)
        last_end = -math.inf
        previous = None
        for t, pos in zip(periods, positions):
            frac = (pos-positions[0]) / (positions[-1]-positions[0]) if len(periods)>1 else .5
            x = x0 + margin + frac*usable
            tick = t.replace("-", "−") if numeric_time else t
            half = max(5, metric(tick, 8.5)/2)
            check(x - half > last_end + 1, "Period labels overlap; use a wider panel or shorter labels")
            last_end = x + half
            line(panel, x, y1, x, y1+2.5)
            text(panel, x, y1+13, tick, 8.5)
            if t not in series or series[t][0] == "missing":
                previous = None
                continue
            kind, mid, lo, hi = series[t]
            if args.connect and previous is not None:
                anchor, px0, py0 = previous
                if args.categorical or math.isclose(pos-anchor, 1):
                    segment = element(panel, "line", x1=px0, y1=py0, x2=x, y2=y(mid),
                                      stroke="#505050", stroke_width=.65, data_join="adjacent")
                    # Keep lines behind all markers, including the hollow reference point.
                    panel.remove(segment)
                    panel.insert(0, segment)
            previous = pos, x, y(mid)
            point = element(panel, "g", data_period=t, data_kind=kind)
            if kind == "estimate":
                line(point, x, y(lo), x, y(hi), .9)
                for val in (lo, hi):
                    line(point, x-3.4, y(val), x+3.4, y(val), .88)
            element(point, "circle", cx=x, cy=y(mid), r=2.28, stroke=INK,
                    stroke_width=.9, fill="white" if kind == "base" else INK)
    return svg

def connector(g, start, end, cfg, defaults, across, gap):
    # The last short segment enters the destination perpendicular to the box.
    def xy(a, b):
        return (a, b) if across else (b, a)
    pen = cfg.get("style", defaults.get("style", "solid"))
    arrow = cfg.get("arrow", defaults.get("arrow", True))
    check(pen in ("solid", "dashed") and type(arrow) is bool,
          "style must be solid or dashed; arrow must be boolean")
    a, b = start
    c, d = end
    bends = [(a, b), (c-gap, b), (c-7, d), (c-4 if arrow else c, d)]
    if defaults.get("routing") == "orthogonal":
        elbow = c - gap / 2
        bends = [(a, b), (elbow, b), (elbow, d), (c-4 if arrow else c, d)]
    if b == d:
        bends = [bends[0], bends[-1]]
    def coords(pts):
        return " ".join(num(x)+","+num(y) for x,y in [xy(*p) for p in pts])
    element(g, "polyline", points=coords(bends), fill="none", stroke=INK, stroke_width=.74,
            stroke_dasharray="3 2.3" if pen == "dashed" else None)
    if arrow:
        element(g, "polygon", points=coords([(c,d),(c-4.8,d-2.1),(c-4.8,d+2.1)]), fill=INK)


def diagram(args, width):
    config = json.loads(args.input.read_text(encoding="utf-8-sig"))
    check(isinstance(config, dict) and "root" in config and
          set(config) <= {"title","direction","root","outcome","arrow","style","routing"},
          "Diagram requires root; allowed options: title,direction,outcome,arrow,style,routing")
    check(config.get("routing", "direct") in ("direct","orthogonal"), "Invalid connector routing")
    direction = config.get("direction","LR")
    check(direction in ("LR","TB"), "direction must be LR or TB")
    across = direction == "LR"
    nodes, leaves = [], []
    gap = 25 if across else 24
    def visit(obj, depth, parent):
        allowed = {"label","children"} if parent is None else {"label","children","arrow","style"}
        check(isinstance(obj,dict) and set(obj) <= allowed, "Unexpected node property")
        label(obj.get("label"), "node label", True)
        kids = obj.get("children", [])
        check(isinstance(kids,list), "children must be a list")
        node = dict(data=obj, rank=depth, parent=parent, first=len(leaves), kids=[])
        nodes.append(node)
        if not kids:
            leaves.append(node)
        for child in kids:
            node["kids"].append(visit(child, depth+1, node))
        node["center"] = (node["first"] + len(leaves))/2
        return node
    visit(config["root"], 0, None)
    levels = max(n["rank"] for n in nodes)+1
    outcome = config.get("outcome")
    if "outcome" in config:
        check(isinstance(outcome,dict) and set(outcome) <= {"label","arrow","style"},
              "outcome must be a terminal node")
        label(outcome.get("label"), "outcome.label", True)
        final = dict(data=outcome, rank=levels, parent=None, kids=[], center=len(leaves)/2)
        nodes.append(final)
        levels += 1
    branches = len(leaves)
    if across:
        boxw = (width - 6 - gap*(levels-1))/levels
    else:
        span = (width - 6)/branches
        boxw = min(span-9, 178)
    check(boxw >= 49, "Too many nodes per row; increase --width-mm or split the diagram")
    heights = [0.]*levels
    for n in nodes:
        n["lines"] = wrap(n["data"]["label"], boxw-12)
        count = len(n["kids"]) or (branches if n["data"] is outcome else 1)
        h = max(28, 13*len(n["lines"])+10, 8*count if across else 0)
        if not across:
            check(boxw >= 7*count, "Too many arrows at one node; use another drawing")
        heights[n["rank"]] = max(heights[n["rank"]], h)
    if across:
        span = max(heights)+13
        height = branches*span
    else:
        height = sum(heights) + gap*(levels-1) + 6
    title = label(args.title or config.get("title", "Economic diagram"), "title")
    svg = canvas(width, height, title)
    for n in nodes:
        k = n["rank"]
        if across:
            n["x"] = 3 + k*(boxw+gap)
            n["y"] = span*n["center"] - heights[k]/2
        else:
            n["x"] = 3 + span*n["center"] - boxw/2
            n["y"] = 3 + sum(heights[:k]) + k*gap
        n["h"] = heights[k]
    def port(n, outgoing, index=0, total=1):
        # Distribute neighbouring arrows along the edge in leaf order.
        frac = (index+.5)/total
        if across:
            return (n["x"]+outgoing*boxw,n["y"]+frac*n["h"])
        return (n["y"]+outgoing*n["h"],n["x"]+frac*boxw)
    edges = element(svg, "g", id="paths")
    for n in nodes:
        for j,child in enumerate(n["kids"]):
            connector(edges, port(n,True,j,len(n["kids"])), port(child,False),
                      child["data"], config, across, gap)
    if outcome is not None:
        for j,leaf in enumerate(leaves):
            connector(edges, port(leaf,True), port(final,False,j,branches),
                      outcome, {**config, **leaf["data"]}, across, gap)
    for idx,n in enumerate(nodes):
        g = element(svg, "g", id=f"node-{idx+1}")
        x, y = n["x"], n["y"]
        element(g,"rect",x=x,y=y,width=boxw,height=n["h"],stroke=INK,stroke_width=.74,fill="white")
        lines = n["lines"]
        for j,s in enumerate(lines):
            text(g,x+boxw/2,y+n["h"]/2+3.25+13*(j-(len(lines)-1)/2),s)
    return svg


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="action", required=True)
    for kind in ("event", "diagram"):
        cli = sub.add_parser(kind)
        cli.add_argument("input", type=Path)
        cli.add_argument("-o", "--output", type=Path, required=True)
        cli.add_argument("--width-mm", type=float, default=160)
        cli.add_argument("--title", help="Accessible SVG title, not printed")
        if kind == "event":
            cli.add_argument("--base", help="Period already included in each panel")
            cli.add_argument("--categorical", action="store_true", help="Equally spaced in first-seen order")
            cli.add_argument("--connect", action="store_true", help="Join adjacent observed periods only")
            cli.add_argument("--columns", type=int, choices=(1,2), default=1)
            cli.add_argument("--xlabel", default="相对期")
            cli.add_argument("--ylabel", default="估计系数")
    args = parser.parse_args()
    try:
        check(args.output.suffix.lower() == ".svg", "Output must be an .svg file")
        check(90 <= args.width_mm <= 300, "Use --width-mm between 90 and 300")
        if args.title is not None:
            label(args.title, "title")
        width = args.width_mm * 72 / 25.4
        svg = (event if args.action == "event" else diagram)(args,width)
        ET.indent(svg)
        raw = ET.tostring(svg, encoding="utf-8", xml_declaration=True)
        ET.fromstring(raw)
        args.output.parent.mkdir(exist_ok=True, parents=True)
        with args.output.open("xb") as out:
            out.write(raw)
    except (ValueError, OSError, csv.Error, RecursionError, ET.ParseError) as exc:
        parser.error(str(exc))


if __name__ == "__main__":
    main()
