# Copyright (c) 2026 Dylan-yzh
# SPDX-License-Identifier: MIT
"""Check input parity, rendering, and the statistical semantics of the exhibits."""

from copy import deepcopy
import json
from pathlib import Path
import runpy
import xml.etree.ElementTree as ET

HERE = Path(__file__).resolve().parent
lib = runpy.run_path(str(HERE.parents[1] / "scripts" / "econometrics.py"))
render, require = lib["render"], lib["require"]


def element(root, name):
    result = root.find(f".//*[@id='{name}']")
    require(result is not None, "Missing " + name)
    return result


def reject(spec):
    try:
        render(spec, "cn")
    except ValueError:
        return
    raise AssertionError("Bad data accepted: "+spec["kind"])


def numeric(data):
    if isinstance(data, dict):
        return {k: numeric(v) for k, v in data.items()}
    if isinstance(data, list):
        return [numeric(v) for v in data]
    return data if not isinstance(data, str) else None


def check():
    samples = {}
    for stem in [*lib["MODULES"], "heterogeneity"]:
        for lang in ("cn", "en"):
            filename = HERE / lang / (stem+".json")
            spec = json.loads(filename.read_text("utf-8"), object_pairs_hook=lib["unique"])
            if lang == "cn":
                samples[stem] = spec
            else:
                require(numeric(spec) == numeric(samples[stem]), "Different numeric inputs: "+stem)
            expected = "marginal_effects" if stem == "heterogeneity" else stem
            result = render(spec, lang, expected)
            require(result == filename.with_suffix(".svg").read_text("utf-8"), "Stale preview: "+stem)
            tree = ET.fromstring(result)
            require(tree.get("lang") == ("en" if lang == "en" else "zh-CN"), "Incorrect edition")
            require(tree.find("{*}title").text == spec["title"], "Lost title")
            for tag in ("script", "foreignObject", "image"):
                require(tree.find(".//{*}"+tag) is None, "Unexpected SVG resource")
            for palette in ("mono", "duo"):
                render(dict(spec, palette=palette), lang)
            reject(dict(spec, title="<script>"))
            reject(dict(spec, unknown_field=1))

    did = deepcopy(samples["did_event"])
    tree = ET.fromstring(render(did, "cn"))
    require(element(tree, "base").tag.endswith("circle"), "Artificial interval at reference")
    require(len(element(tree, "effects").findall("{*}g")) == len(did["rows"])-1, "Lost effect")
    base = next(row for row in did["rows"] if row["period"] == did["base"])
    base["estimate"] = 0
    reject(did)
    del base["estimate"]
    did["rows"] = [r for r in did["rows"] if r["period"] != 1]
    did["connect"] = True
    periods = {r["period"] for r in did["rows"] if r != base}
    links = element(ET.fromstring(render(did, "cn")), "connections")
    require(len(links) == sum(t-1 in periods for t in periods), "DID gap bridged")

    trend = deepcopy(samples["trend_sensitivity"])
    tree = ET.fromstring(render(trend, "en"))
    require(len(element(tree, "original")) == 3 and len(element(tree, "robust")) == len(trend["rows"]),
            "M=0 merged with original")
    require(element(tree, "robust").find(".//{*}circle") is None, "Invented midpoint")
    render(dict(trend, restriction="smoothness", xlabel="Smoothness bound"), "en")
    trend["rows"][1]["m"] = 0
    reject(trend)

    path = deepcopy(samples["synthetic_path"])
    path["synthetic"][3] = None
    tree = ET.fromstring(render(path, "cn"))
    require(len(element(tree, "synthetic").findall("{*}polyline")) == 2, "Missing year connected")
    require(len(element(tree, "observed").findall("{*}polyline")) == 1, "Treated series changed")
    reject(dict(path, observed=path["observed"][:-1]))

    placebo = samples["placebo_density"]
    reject(dict(placebo, bandwidth=0))
    reject(dict(placebo, draws=[None]*30))
    tree = ET.fromstring(render(dict(placebo, draws=[0]*30, observed=0, bandwidth=1), "en"))
    pts = element(tree, "kde").find("{*}polyline").get("points").split()
    peak = min((float(p.split(",")[1]), float(p.split(",")[0])) for p in pts)
    marker = element(tree, "observed")[0]
    require(abs(peak[1]-float(marker.get("x1"))) < .01, "KDE peak misplaced")

    checks = deepcopy(samples["robustness_forest"])
    tree = ET.fromstring(render(checks, "en"))
    require(element(tree, "row-1").find("{*}rect") is not None, "Lost baseline")
    checks["rows"][1]["baseline"] = True
    reject(checks)
    cont = deepcopy(samples["marginal_effects"])
    cont["points"][3].update(estimate=None, lo=None, hi=None)
    tree = ET.fromstring(render(cont, "cn"))
    require(len(element(tree, "bands").findall("{*}polygon")) == 2, "Band bridged a gap")
    cont["points"][3]["hi"] = 1
    reject(cont)

    spec = deepcopy(samples["specification_curve"])
    spec["rows"][1]["estimate"] = spec["rows"][0]["estimate"]
    spec["rows"][1]["lo"], spec["rows"][1]["hi"] = -12, 2
    for order in ("input", "estimate"):
        tree = ET.fromstring(render(dict(spec, order=order), "en"))
        rows = spec["rows"] if order == "input" else sorted(spec["rows"], key=lambda r: r["estimate"])
        cols = element(tree, "specifications")
        require([g.get("data-id") for g in cols] == [r["id"] for r in rows], "Unstable rank")
        for g, row in zip(cols, rows):
            circles = g.findall("{*}circle")
            require(len({p.get("cx") for p in circles}) == 1, "Columns out of alignment")
            require(len(circles) == len(row["choices"])+1, "Lost model choice")
            start = 188+48+5.5
            for p, j, dim in zip(circles[1:], row["choices"], spec["dimensions"]):
                require(float(p.get("cy")) == start + 11*j, "Sorting detached model choices")
                start += 11*len(dim["levels"])+5
    spec["rows"][0]["choices"][0] = -1
    reject(spec)
    print("PASS: 16 previews, two palettes, bilingual values, gaps, KDE, bounds and stable ranks.")


if __name__ == "__main__":
    check()
