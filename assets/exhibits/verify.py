# Copyright (c) 2026 Dylan-yzh
# SPDX-License-Identifier: MIT
"""Rebuild both sets of simulated charts in memory and check the SVG geometry."""

import json
from pathlib import Path
import runpy
from xml.etree import ElementTree as ET


HERE = Path(__file__).resolve().parent
render = runpy.run_path(str(HERE.parents[1] / "scripts" / "exhibits.py"))["render"]


def require(ok, detail):
    if not ok:
        raise ValueError(detail)


def rejected(spec, language="en"):
    try:
        render(spec, language)
    except ValueError:
        return
    raise ValueError("Invalid input accepted")


def load(language, name):
    src = HERE / language / (name + ".json")
    expected = src.with_suffix(".svg").read_text("utf-8")
    spec = json.loads(src.read_text("utf-8"))
    result = render(spec, language)
    require(result == expected, f"Stale preview for {language}/{name}")
    svg = ET.fromstring(result)
    require(svg.find("{*}title").text == spec["title"], "Wrong title")
    require(svg.find("{*}desc").text == spec["note"], "Wrong description")
    for tag in ("script", "image", "foreignObject"):
        require(svg.find(".//{*}" + tag) is None, "Unexpected embedded resource")
    return spec, svg


def group(svg, name):
    item = svg.find(f".//{{*}}g[@id='{name}']")
    require(item is not None, "Missing " + name)
    return item


def numbers(spec):
    if spec["kind"] == "forest":
        return [(r["estimate"], r["lo"], r["hi"]) for r in spec["rows"]]
    return [row["values"] for p in spec.get("panels", [spec]) for row in p["series"]]


def main():
    for name in ("forest", "line", "bars", "panels"):
        first, _ = load("cn", name)
        second, _ = load("en", name)
        require(numbers(first) == numbers(second), "Editions disagree on values")
        if first["kind"] == "line":
            require(first["x"] == second["x"], "Editions disagree on numeric x")

    forest, svg = load("en", "forest")
    # Verify the zero line and both supplied, asymmetric interval endpoints.
    for n, row in enumerate(forest["rows"], start=1):
        g = group(svg, f"row-{n}")
        zero, ci = g.findall("{*}line")[:2]
        x0 = float(zero.get("x1"))
        cx = float(g.find("{*}circle").get("cx"))
        slope = (cx - x0) / row["estimate"]
        require(slope > 0, "Reversed scale")
        for attr, value in (("x1", row["lo"]), ("x2", row["hi"])):
            require(abs(float(ci.get(attr)) - x0 - slope * value) < .01,
                    "Interval endpoint changed")
    invalid = dict(forest["rows"][0], lo=2, hi=-1)
    rejected(dict(forest, rows=[invalid]))
    rejected(dict(forest, rows=[dict(invalid, lo=0, hi=1, estimate=float("inf"))]))
    rejected(dict(forest, rows=[dict(invalid, lo=0, hi=1, estimate=.001)]))
    rejected(dict(forest, rows=forest["rows"][0:1] * 2))
    rejected(dict(forest, title="<script>"))
    rejected(dict(forest, xlabel="a\nb"))
    rejected(dict(forest, palette="rainbow"))
    rejected(dict(forest, width_mm=40))
    rejected(forest, "all")

    line, _ = load("en", "line")
    rejected(dict(line, x=list(reversed(line["x"]))))
    rejected(dict(line, reference=9999))
    rejected(dict(line, include_zero="false"))
    rejected(dict(line, series=[dict(label="Gap", values=[None] * len(line["x"]))]))
    panels, svg = load("en", "panels")
    paths = group(svg, "panel-2-series-1").findall("{*}polyline")
    require([len(p.get("points").split()) for p in paths] == [2, 3],
            "Line bridged a missing observation")
    rejected(dict(panels, series=line["series"]))
    rejected(dict(panels, panels=panels["panels"][:1]))

    bars, svg = load("cn", "bars")
    rects = group(svg, "panel-1-series-1").findall("{*}rect")
    require(len(rects) == 5, "Missing bars")
    base = float(rects[0].get("y")) + float(rects[0].get("height"))
    require(abs(base - float(rects[1].get("y"))) < .005, "Positive/negative zero mismatch")
    rejected(dict(bars, series=[dict(label="Gap", values=[None] * len(bars["x"]))]))
    pos = dict(bars, x=["A", "B"], series=[dict(label="Series", values=[1, 2])])
    svg = ET.fromstring(render(pos, "cn"))
    axis = group(svg, "panel-1").findall("{*}line")[1]
    for rect in group(svg, "panel-1-series-1").findall("{*}rect"):
        bottom = float(rect.get("y")) + float(rect.get("height"))
        require(abs(bottom - float(axis.get("y1"))) < .005, "Bar detached from baseline")
    print("PASS: 8 bilingual SVGs, intervals, shared data, gaps, baselines and invalid inputs.")


if __name__ == "__main__":
    main()
