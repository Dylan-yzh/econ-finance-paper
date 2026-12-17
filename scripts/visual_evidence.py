# Copyright (c) 2026 Dylan-yzh
# SPDX-License-Identifier: MIT
"""Query visual observations by language, journal and evidence type. Offline only."""

import argparse
from collections import Counter
import csv
from functools import lru_cache
import json
from pathlib import Path
import runpy

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent / "references" / "visual"
layout = runpy.run_path(str(HERE / "layout.py"))
SHAPES = (
    "line",
    "interval",
    "bar",
    "scatter",
    "diagram",
    "map",
    "matrix",
    "mixed",
    "other",
    "unclear",
)
FEATURES = (
    "figure",
    "table",
    "event",
    "mechanism",
    "regression",
    "spot_figure",
    "spot_table",
)
NOTICE = {
    "cn": "分母是图表候选或定向抽查记录，不能推算全刊采用率。形态看缩略图，颜色和长线看程序测量，专题看原页。应回查原文。",
    "en": "Counts refer to candidates or targeted checks, not journal prevalence. Shapes use thumbnails, colour and long rules use pixel tests, targeted reviews use pages. Inspect the source.",
}


@lru_cache(maxsize=6)
def read(name, profile):
    if profile not in NOTICE or name not in ("objects", "forms", "audit"):
        raise ValueError("Choose cn or en and a valid dataset.")
    with (ROOT / f"{name}-{profile}.csv").open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def counts(rows, key):
    return dict(sorted(Counter(r[key] or "unknown" for r in rows).items()))


def describe(feature, rows):
    if feature not in ("figure", "table"):
        return {
            key: counts(rows, key)
            for key in (
                "kind",
                "color",
                "panels",
                "vertical",
                "stat",
                "structure",
                "interval_style",
                "connected",
                "group_header",
                "note_side",
                "stat_detail",
            )
            if any(r[key] not in ("", "na") for r in rows)
        }
    found = [r for r in rows if r["box"]]
    out = {
        "localized": len(found),
        "unlocalized": len(rows) - len(found),
        "different_boxes": len({(r["paper_id"], r["page"], r["box"]) for r in found}),
        "pixel_color": counts(found, "color"),
        "vector_dash": sum(r["dash"] == "1" for r in found),
        "large_image": sum(r["raster"] == "1" for r in found),
        "panel_text_cue": sum(r["panel_letters"] == "1" for r in found),
    }
    if feature == "table":
        out.update(
            long_vertical=sum(int(r["v_rules"]) > 0 for r in found),
            three_long_horizontal_no_long_vertical=sum(
                r["h_rules"] == "3" and r["v_rules"] == "0" for r in found
            ),
            numerical_stars=sum(r["star"] == "1" for r in found),
            note_cue=counts(found, "note_side"),
        )
    else:
        out.update(shape=counts(rows, "shape"), caption_position=counts(found, "side"))
    return out


def getrows(profile, feature, ids):
    if feature in ("figure", "table"):
        data = [
            r
            for r in read("objects", profile)
            if r["paper_id"] in ids and r["kind"] == feature
        ]
        if feature == "figure":
            forms = {
                (r["paper_id"], r["page"], r["number"]): r["shape"]
                for r in read("forms", profile)
            }
            return [
                dict(r, shape=forms[r["paper_id"], r["page"], r["number"]])
                for r in data
            ]
        return data
    tag = feature.removeprefix("spot_")
    return [
        r
        for r in read("audit", profile)
        if r["paper_id"] in ids and r["feature"] == tag
    ]


def targeted(feature, rows):
    select = {
        "event": lambda r: r["interval_style"] not in ("", "na"),
        "mechanism": lambda r: r["kind"] == "mechanism",
        "regression": lambda r: r["kind"] == "table",
    }
    return [r for r in rows if select[feature](r)]


def query(
    profile, feature="figure", journal="", group="all", shape="", limit=5, offset=0
):
    if feature not in FEATURES or not (1 <= limit <= 15 and offset >= 0):
        raise ValueError("Check feature, limit 1-15 and nonnegative offset.")
    if shape and (feature != "figure" or shape not in SHAPES):
        raise ValueError("Use shape with figure only. Choose " + ", ".join(SHAPES))
    idx = {r["paper_id"]: r for r in layout["select"](profile, journal, group)}
    data = getrows(profile, feature, idx)
    if shape:
        data = [r for r in data if r["shape"] == shape]
    statistics = describe(feature, data)
    if feature in ("event", "mechanism", "regression"):
        reviewed = targeted(feature, data)
        statistics["matched"] = dict(n=len(reviewed), **describe(feature, reviewed))
    result = []
    for r in data[offset : offset + limit]:
        entry = idx[r["paper_id"]]
        item = {
            k: entry[k]
            for k in ("journal", "title", "doi", "landing", "pdf_url", "year")
        }
        item.update({k: v for k, v in r.items() if v and k != "page"})
        item["pdf_page"] = int(r["page"])
        result.append(item)
    return dict(
        profile=profile,
        feature=feature,
        shape=shape,
        eligible_papers=len(idx),
        papers_with_records=len({r["paper_id"] for r in data}),
        records=len(data),
        statistics=statistics,
        items=result,
        offset=offset,
        notice=NOTICE[profile],
    )


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("profile", choices=NOTICE)
    cli.add_argument("feature", choices=FEATURES)
    cli.add_argument("--journal", default="")
    cli.add_argument("--group", choices=("all", "economics", "related"), default="all")
    cli.add_argument("--shape", choices=SHAPES, default="")
    cli.add_argument("--limit", type=int, default=5)
    cli.add_argument("--offset", type=int, default=0)
    try:
        print(json.dumps(query(**vars(cli.parse_args())), indent=2, ensure_ascii=False))
    except ValueError as e:
        cli.error(str(e))
