# Copyright (c) 2026 Dylan-yzh
# SPDX-License-Identifier: MIT
"""Local-only, full-extent choropleths from a separate national GeoJSON file."""
from __future__ import annotations

import argparse
from bisect import bisect_right
from hashlib import sha256
import json
import math
from pathlib import Path
import runpy
import xml.etree.ElementTree as ET

HERE = Path(__file__).resolve().parent
chart = runpy.run_path(str(HERE / "exhibits.py"))
require, number, label, node, text, tick = (
    chart[k] for k in ("require", "number", "label", "node", "text", "tick"))
MAX_BYTES = 16 * 1024 * 1024


def decode(data):
    def unique(items):
        result = dict(items)
        require(len(result) == len(items), "Duplicate JSON key")
        return result
    return json.loads(data.decode("utf-8-sig"), object_pairs_hook=unique)


def sequence(items, minimum=1):
    require(isinstance(items, list) and len(items) >= minimum, "Incomplete coordinate sequence")
    return items


def project(lon, lat):
    """Spherical Albers equal-area conic, 25 and 47 degrees, 105 E."""
    angle = N * math.radians(lon-105)
    rho = math.sqrt(C - 2*N*math.sin(math.radians(lat)))/N
    return rho * math.sin(angle), rho * math.cos(angle)


P1, P2 = math.radians(25), math.radians(47)
N = (math.sin(P1)+math.sin(P2))/2
C = math.cos(P1)**2 + 2*N*math.sin(P1)


def geography(data, level, index):
    require(isinstance(data, dict) and data.get("type") == "FeatureCollection",
            "Use a national GeoJSON FeatureCollection")
    if "crs" in data:
        crs = data["crs"]
        require(isinstance(crs, dict) and isinstance(crs.get("properties"), dict) and
                crs["properties"].get("name") in ("urn:ogc:def:crs:EPSG::4490", "EPSG:4490"),
                "Expected CGCS2000 longitude/latitude")
    areas, lines, coords = {}, [], []
    islands = set()
    # Presence checks for this data family only. These are not replacement geometries.
    windows = {"Diaoyu": (123.4, 123.55, 25.65, 25.85),
               "Chiwei": (124.47, 124.7, 25.8, 26.1),
               "Yongxing": (112.25, 112.42, 16.75, 16.92),
               "southern islands": (109, 119, 3.5, 5.0)}

    def trace(points, closed):
        path = []
        for pair in sequence(points, 4 if closed else 2):
            require(isinstance(pair, list) and len(pair) == 2 and
                    all(type(v) in (int, float) for v in pair), "Use numeric lon/lat pairs")
            x, y = pair
            require(70 <= x <= 137 and 2 <= y <= 55, "Unexpected coordinate extent")
            if closed and len(islands) < len(windows):
                for name, (a, b, c, d) in windows.items():
                    if a <= x <= b and c <= y <= d:
                        islands.add(name)
            xy = project(x, y)
            coords.append(xy)
            require(len(coords) <= 600000, "Too many coordinates")
            path.append(xy)
        if closed:
            require(points[0] == points[-1], "Open polygon ring")
            require(math.fsum(a*d-b*c for (a, b), (c, d) in zip(path, path[1:])) != 0,
                    "Degenerate polygon ring")
            path.pop()
        return path

    sea = []
    for feature in sequence(data.get("features")):
        require(isinstance(feature, dict) and feature.get("type") == "Feature", "Expected a Feature")
        p, g = feature.get("properties"), feature.get("geometry")
        require(isinstance(p, dict) and isinstance(g, dict), "Missing properties or geometry")
        kind, raw = g.get("type"), sequence(g.get("coordinates"))
        if kind in ("MultiLineString", "LineString"):
            require(p.get("name") == "境界线", "Unrecognized boundary line")
            for line in raw if kind == "MultiLineString" else [raw]:
                path = trace(line, False)
                offshore = min(y for x, y in line) < 25 and min(x for x, y in line) >= 108 and (
                    min(y for x, y in line) < 20 or
                    (min(x for x, y in line) > 120 and max(y for x, y in line) < 25))
                if offshore:
                    sea.append(line)
                lines.append((offshore, path))
            continue
        require(kind in ("MultiPolygon", "Polygon"), "Use polygons and boundary lines")
        code = str(p.get("gb", "")).removeprefix("156")
        require(len(code) == 6 and code.isascii() and code.isdecimal() and code not in areas,
                "Invalid or duplicate region code")
        name = label(p.get("name"), "area name", 50)
        if code in index:
            require(name == index[code][0], "Region name/code mismatch: " + code)
        polygons = raw if kind == "MultiPolygon" else [raw]
        areas[code] = (name, [[trace(r, True) for r in sequence(poly)] for poly in polygons])
    require(index.keys() <= areas.keys(), "Missing required administrative units")
    if level == "province":
        require(areas.keys() == index.keys(), "Expected the provincial sheet")
    else:
        require(len(areas) >= 375, "Check geographic coverage outside the city sample")
        require({"110000", "120000", "310000", "500000", "710000", "810000", "820000"}
                <= areas.keys(), "Keep areas outside the city sample in the geographic frame")
    require(islands == windows.keys(), "Check missing island areas: " + ", ".join(sorted(windows.keys()-islands)))
    require(len({tuple(map(tuple, line)) for line in sea}) >= 10 and
            any(min(y for x, y in line) < 3.6 for line in sea) and
            any(min(x for x, y in line) > 122.4 and max(y for x, y in line) > 24 for line in sea),
            "Missing maritime lines. Supply the complete national file.")
    require(any(min(x for x, _ in path) < -0.36 for offshore, path in lines if not offshore),
            "Check the western boundary layer")
    return areas, lines, coords


def render(spec, raw, profile):
    require(profile in ("cn", "en"), "Choose cn or en")
    chart["fields"](spec, {"kind", "basemap", "level", "unit", "title", "note",
                           "values", "breaks", "width_mm", "palette"})
    require(spec.get("kind") == "map" and spec.get("basemap") == "china", "Expected a China map")
    level, cn = spec.get("level"), profile == "cn"
    require(level in ("province", "city"), "Choose province or city")
    idx = (HERE.parent / "assets" / "china" / "anchors.json").read_bytes().replace(b"\r\n", b"\n")
    require(sha256(idx).hexdigest() == chart["CHINA_INDEX"], "Code index mismatch")
    index = decode(idx)[level]
    observed = spec.get("values")
    require(isinstance(observed, dict) and observed.keys() <= index.keys(), "Unknown statistical code")
    values = {k: number(v, "value") for k, v in observed.items() if v is not None}
    require(values, "Provide observations")
    cuts = [number(v, "break") for v in chart["array"](spec.get("breaks"), "breaks", 1, 5)]
    require(all(i < j for i, j in zip(cuts, cuts[1:])), "Use increasing breaks")
    chart["distinct"]([tick(x) for x in cuts], "break labels")
    width = number(spec.get("width_mm", 180), "width_mm")
    require(150 <= width <= 210, "Use 150 to 210 mm for the national sheet")
    unit, title = label(spec.get("unit"), "unit"), label(spec.get("title"), "title")
    palette = spec.get("palette", "duo")
    require(palette in ("mono", "duo"), "Use mono or duo")
    shades = (["#e5f2f4", "#b7dce3", "#80bdca", "#4995a9", "#246783", "#123b57"]
              if palette == "duo" else ["#f5f5f5", "#d4d4d4", "#aaa", "#858585", "#555", "#222"])
    fills = [shades[round(i*5/len(cuts))] for i in range(len(cuts)+1)]
    labels = ["< " + tick(cuts[0])] + [f"[{tick(a)}, {tick(b)})" for a, b in zip(cuts, cuts[1:])]
    labels.append("≥ " + tick(cuts[-1]))
    require(len(raw) <= MAX_BYTES, "GeoJSON exceeds 16 MiB")
    areas, lines, coords = geography(decode(raw), level, index)
    xs, ys = zip(*coords)
    x0, x1, y0, y1 = min(xs), max(xs), min(ys), max(ys)
    w = width * 72/25.4
    require(chart["measure"](title, 13) < w-16, "Shorten title")
    ratio = (w-22)/(x1-x0)
    bottom = 43+(y1-y0)*ratio
    h = bottom+48
    svg = chart["canvas"](spec, w, h, profile)
    svg.set("data-geojson-sha256", sha256(raw).hexdigest())
    svg.set("data-level", level)
    text(svg, w/2, 16, title, size=13, bold=True)
    count = f"{len(values)} / {len(index)}"
    if cn:
        head = "省级行政区" if level == "province" else "地级市"
        subtitle = f"{head}  ·  {count} 有值  ·  阿尔伯斯等积投影"
    else:
        head = "Provincial units" if level == "province" else "Prefecture-level cities"
        subtitle = f"{head}  ·  {count} observed  ·  Albers equal-area"
    text(svg, w/2, 30, subtitle, size=8.8)
    hatch = chart["swatches"](svg)
    if len(values) < len(index):
        labels.append("缺失" if cn else "Missing")
        fills.append(hatch)
    neutral = "#e0dfda" if palette == "duo" else "#fff"
    if level == "city":
        labels.append("样本外" if cn else "Excluded")
        fills.append(neutral)

    def path_string(path):
        return "M" + " ".join(f"{11+(x-x0)*ratio:.5f},{43+(y-y0)*ratio:.5f}" for x, y in path)

    layer = node(svg, "g", id="areas", fill_rule="evenodd", stroke_linejoin="round")
    for code, (name, polys) in areas.items():
        value = values.get(code)
        if code not in index:
            key, fill, desc = "excluded", neutral, labels[-1]
        elif value is None:
            key, fill, desc = "missing", hatch, "缺失" if cn else "Missing"
        else:
            key = str(bisect_right(cuts, value))
            fill, desc = fills[int(key)], tick(value)
        group = node(layer, "g", data_id=code, data_bin=key, fill=fill)
        node(group, "title").text = f"{name} · {code} · {desc}"
        for poly in polys:
            node(group, "path", d="".join(path_string(ring)+"Z" for ring in poly),
                 stroke="#385364", stroke_width=.32 if level == "province" else .19)
    outline = node(svg, "g", id="boundaries", fill="none", stroke="#17344a", stroke_linecap="round")
    for offshore, line in lines:
        node(outline, "path", d=path_string(line), stroke_width=.85 if offshore else .36,
             data_type="maritime" if offshore else "boundary")
    # Use a separate key below the complete national extent, never over the islands.
    widths = [chart["measure"](s, 8.5)+22 for s in labels]
    total = sum(widths)+chart["measure"](unit)+12
    require(total < w-6, "Shorten the legend or reduce classes")
    x = (w-total)/2
    text(svg, x, bottom+19, unit, "start", bold=True)
    x += chart["measure"](unit)+12
    legend = node(svg, "g", id="legend")
    for label_text, fill, dx in zip(labels, fills, widths):
        node(legend, "rect", x=x, y=bottom+11, width=12, height=8, fill=fill,
             stroke="#385364", stroke_width=.4)
        text(legend, x+15, bottom+18, label_text, "start", size=8.5)
        x += dx
    notice = ("内部专题草图 · 公开使用前须另行送审" if cn else
              "Working map · Separate review required before publication")
    text(svg, w/2, bottom+37, notice, size=8)
    ET.indent(svg)
    return ET.tostring(svg, encoding="utf-8", xml_declaration=True).decode("utf-8")+"\n"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("profile", choices=("cn", "en"))
    parser.add_argument("spec", type=Path)
    parser.add_argument("--boundaries", required=True, type=Path)
    parser.add_argument("-o", "--output", type=Path, required=True)
    args = parser.parse_args()
    try:
        require(args.output.suffix.lower() == ".svg", "Choose a new SVG file")
        require(args.spec.stat().st_size <= 1024**2, "Input exceeds 1 MiB")
        require(args.boundaries.stat().st_size <= MAX_BYTES, "GeoJSON exceeds 16 MiB")
        svg = render(decode(args.spec.read_bytes()), args.boundaries.read_bytes(), args.profile)
        args.output.parent.mkdir(exist_ok=True, parents=True)
        with args.output.open("xb") as out:
            out.write(svg.encode("utf-8"))
    except (ValueError, OSError, RecursionError, OverflowError) as exc:
        parser.error(str(exc))


if __name__ == "__main__":
    main()
