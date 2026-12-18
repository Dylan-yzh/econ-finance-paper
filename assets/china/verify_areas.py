# Copyright (c) 2026 Dylan-yzh
# SPDX-License-Identifier: MIT
"""Check the complete local reference pair without distributing derivative maps."""
from pathlib import Path
import argparse
import hashlib
import json
import runpy
import xml.etree.ElementTree as ET

HERE = Path(__file__).resolve().parent
lib = runpy.run_path(str(HERE.parents[1] / "scripts" / "china_area.py"))
render, require = lib["render"], lib["require"]


def rejected(spec, raw):
    try:
        render(spec, raw, "cn")
    except ValueError:
        return
    raise ValueError("Invalid data accepted")


def check(folder, level, filename, count):
    spec = json.loads((HERE.parent / "exhibits" / "cn" / filename).read_text("utf-8"))
    raw = (folder / (level + ".geojson")).read_bytes()
    data = json.loads(raw.decode("utf-8-sig"))
    features = data["features"]
    areas = [f for f in features if f["geometry"]["type"].endswith("Polygon")]
    lines = [f for f in features if f["geometry"]["type"].endswith("LineString")]
    expected_lines = sum(len(f["geometry"]["coordinates"]) if f["geometry"]["type"] == "MultiLineString"
                         else 1 for f in lines)
    for profile in ("cn", "en"):
        full = profile == "en"
        opts = (dict(spec, title="Synthetic rates", unit="Rate (%)", values=dict.fromkeys(spec["values"], 0),
                     breaks=[0, 10], palette="mono") if full else spec)
        root = ET.fromstring(render(opts, raw, profile))
        require(root.get("data-geojson-sha256") == hashlib.sha256(raw).hexdigest(), "GeoJSON mismatch")
        groups = root.find(".//{*}g[@id='areas']")
        require(len(groups) == len(areas), "Lost polygons")
        bins = [g.get("data-bin") for g in groups]
        require(bins.count("excluded") == len(areas) - count, "Ineligible areas entered sample")
        require(bins.count("missing") == (0 if full else 1), "Missing marker")
        if full:
            require(bins.count("1") == count, "A zero did not enter the upper bin")
        boundaries = root.find(".//{*}g[@id='boundaries']")
        require(len(boundaries) == expected_lines, "Dropped a line part")
        require(len(root.findall(".//{*}path[@data-type='maritime']")) >= 10, "Maritime layer incomplete")
        require(not root.findall(".//{*}image") and not root.findall(".//{*}script"), "Unsafe embedding")
    rejected(dict(spec, breaks=[2, 2]), raw)
    rejected(dict(spec, values={"000000": 1}), raw)
    rejected(spec, json.dumps(dict(data, features=areas)).encode())
    rejected(spec, json.dumps(dict(data, features=[*features, areas[0]])).encode())
    rejected(spec, json.dumps(dict(data, features=[f for f in features
             if not str(f["properties"]["gb"]).endswith("710000")])).encode())
    print(level, count, "statistical units,", len(areas), "geographic features,", expected_lines, "line parts")


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("folder", type=Path)
    args = cli.parse_args()
    check(args.folder, "province", "map.json", 34)
    check(args.folder, "city", "map-city.json", 293)
