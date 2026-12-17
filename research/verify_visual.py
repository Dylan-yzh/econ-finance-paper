# Copyright (c) 2026 Dylan-yzh
# SPDX-License-Identifier: MIT
"""Validate the second-pass index and regenerate journal rollups from annotation files."""

import argparse
from collections import Counter
import csv
import io
import json
import math
from pathlib import Path
import runpy

lib = runpy.run_path(
    str(Path(__file__).resolve().parents[1] / "scripts" / "visual_evidence.py")
)
folder = lib["ROOT"]


def require(test, why):
    if not test:
        raise ValueError(why)


def pinned_sample(idx, fields):
    best = {}
    for pid, r in idx.items():
        if all(r["first_" + k] for k in fields):
            j = r["journal"]
            if j not in best or r["sha256"] < idx[best[j]]["sha256"]:
                best[j] = pid
    return set(best.values())


def validate(profile, idx):
    read = lib["read"]
    objs = read("objects", profile)
    forms = read("forms", profile)
    checks = read("audit", profile)

    def key(r):
        return r["paper_id"], r["page"], r["number"]

    require(
        [key(r) for r in forms] == [key(r) for r in objs if r["kind"] == "figure"],
        "Incomplete shape crosswalk",
    )
    require(
        len({(r["paper_id"], r["kind"], r["number"]) for r in objs}) == len(objs),
        "Duplicate label",
    )
    require(all(r["shape"] in lib["SHAPES"] for r in forms), "Unknown visual class")
    counts = Counter()
    first = {}
    for obj in objs:
        pid = obj["paper_id"]
        r = idx[pid]
        require(
            int(r["cover_pages"])
            < int(obj["page"])
            <= int(r["pages"]) + int(r["cover_pages"]),
            pid,
        )
        require(obj["kind"] in ("table", "figure"), "Unknown object")
        if obj["box"]:
            a, b, x, y = map(float, obj["box"].split())
            require(
                all(math.isfinite(v) for v in (a, b, x, y))
                and 0 <= a < x
                and 0 <= b < y
                and obj["color"] in ("mono", "color"),
                pid,
            )
        else:
            require(
                not any(obj[k] for k in ("color", "v_rules", "h_rules", "side")), pid
            )
        for tag in [obj["kind"]] + [
            k for k in ("event", "mechanism") if obj[k + "_cue"] == "1"
        ]:
            counts[pid, tag] += 1
            first.setdefault((pid, tag), obj["page"])
    for pid, r in idx.items():
        for tag, k in (
            ("figure", "figures"),
            ("table", "tables"),
            ("mechanism", "mechanism"),
            ("event", "event"),
        ):
            require(
                counts[pid, tag] == int(r[k])
                and first.get((pid, tag), "") == r["first_" + tag],
                pid + " " + tag,
            )
    expected = {("mechanism", pid) for pid, r in idx.items() if r["first_mechanism"]}
    expected.update(("event", pid) for pid, r in idx.items() if r["first_event"])
    expected.update(("regression", pid) for pid in pinned_sample(idx, ["regression"]))
    expected.update(
        (tag, pid)
        for pid in pinned_sample(idx, ["figure", "table"])
        for tag in ["table", "figure"]
    )
    require(
        len(checks) == len(expected)
        and {(r["feature"], r["paper_id"]) for r in checks} == expected,
        "Targeted sample mismatch",
    )
    for r in checks:
        require(
            r["page"] == idx[r["paper_id"]]["first_" + r["feature"]],
            "Target page mismatch",
        )
    return objs, checks


def comparison(rows, checks, kind):
    # Check first labelled objects only, never silently match another object on that page.
    first = {}
    for r in rows:
        if r["kind"] == kind:
            first.setdefault(r["paper_id"], r)
    counts = Counter()
    for a in checks:
        if a["feature"] != kind:
            continue
        r = first[a["paper_id"]]
        target = a["color"] if kind == "figure" else a["vertical"]
        if (
            a["kind"] in ("absent", "unclear")
            or target in ("na", "unclear", "")
            or not r["box"]
        ):
            counts["unpaired"] += 1
            continue
        pred = (
            r["color"] if kind == "figure" else ("yes" if int(r["v_rules"]) else "no")
        )
        counts["agree" if pred == target else "disagree"] += 1
    return dict(counts)


def aggregate(profile, idx):
    objs, checks = validate(profile, idx)
    groups = []
    for j in sorted({r["journal"] for r in idx.values()}):
        ids = {k for k, v in idx.items() if v["journal"] == j}
        figs = lib["getrows"](profile, "figure", ids)
        tabs = lib["getrows"](profile, "table", ids)
        a = lib["describe"]("figure", figs)
        b = lib["describe"]("table", tabs)
        item = dict(
            journal=j,
            group=idx[sorted(ids)[0]]["group"],
            papers=len(ids),
            figures=len(figs),
            figure_boxes=a["localized"],
            color_boxes=a["pixel_color"].get("color", 0),
            tables=len(tabs),
            table_boxes=b["localized"],
            long_vertical=b["long_vertical"],
            three_rule_signal=b["three_long_horizontal_no_long_vertical"],
        )
        item.update({t: a["shape"].get(t, 0) for t in lib["SHAPES"]})
        groups.append(item)
    summary = {}
    for g in ("all", "economics", "related"):
        ids = {pid for pid, r in idx.items() if g == "all" or r["group"] == g}
        metrics = {"papers": len(ids)}
        for key in lib["FEATURES"]:
            rows = lib["getrows"](profile, key, ids)
            metrics[key] = dict(n=len(rows), **lib["describe"](key, rows))
            if key in ("event", "mechanism", "regression"):
                matched = [
                    r
                    for r in rows
                    if (key == "mechanism" and r["kind"] == "mechanism")
                    or (key == "event" and r["interval_style"] not in ("", "na"))
                    or (key == "regression" and r["kind"] == "table")
                ]
                metrics[key]["matched"] = dict(
                    n=len(matched), **lib["describe"](key, matched)
                )
        summary[g] = metrics
    summary["coverage"] = {
        "candidate_pages": len({(x["paper_id"], x["page"]) for x in objs}),
        "checks": len(checks),
        "checked_pages": len({(x["paper_id"], x["page"]) for x in checks}),
        "checked_papers": len({x["paper_id"] for x in checks}),
        "color_check": comparison(objs, checks, "figure"),
        "vertical_check": comparison(objs, checks, "table"),
    }
    buf = io.StringIO()
    out = csv.DictWriter(buf, list(groups[0]), lineterminator="\n")
    out.writeheader()
    out.writerows(groups)
    return {
        "journals-" + profile + ".csv": buf.getvalue(),
        "summary-" + profile + ".json": json.dumps(
            summary, indent=2, ensure_ascii=False
        )
        + "\n",
    }


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument(
        "--write",
        action="store_true",
        help="Replace only the two journal and two summary files.",
    )
    args = cli.parse_args()
    for profile in ("cn", "en"):
        idx = {r["paper_id"]: r for r in lib["layout"]["read"](profile)}
        for name, data in aggregate(profile, idx).items():
            path = folder / name
            if args.write:
                path.write_bytes(data.encode("utf8"))
            require(
                path.read_text(encoding="utf8") == data, "Aggregate mismatch " + name
            )
            if name.endswith("json"):
                print(profile, json.loads(data)["coverage"])
