# Copyright (c) 2026 Dylan-yzh
# SPDX-License-Identifier: MIT
"""Offline, article-weighted layout summaries and example lookup. No PDF parser required."""

from __future__ import annotations
import argparse
import csv
import json
import re
import unicodedata
from collections import Counter
from functools import lru_cache
from pathlib import Path
from statistics import median
from typing import Iterable

ROOT = Path(__file__).resolve().parent.parent / "references" / "layout"
SIZES = (
    "body_pt",
    "line_pitch_pt",
    "table_label_pt",
    "figure_label_pt",
    "page_width_mm",
    "page_height_mm",
    "pages",
    "tables",
    "figures",
)
TAGS = (
    "table",
    "figure",
    "three_rule",
    "regression",
    "event",
    "mechanism",
    "se",
    "tstat",
    "ci",
    "note",
)
ALIASES = {
    "jfqa": "Journal of Financial and Quantitative Analysis",
    "ijcb": "International Journal of Central Banking",
    "qe": "Quantitative Economics",
    "jpef": "Journal of Pension Economics & Finance",
    "jwe": "Journal of Wine Economics",
    "jbe": "Journal of Business Ethics",
    "ere": "Environmental and Resource Economics",
}
CAUTION = {
    "cn": "这是按论文等权的刊印观察。候选页须看原文，版式频数不是投稿规定。年份含在线首发年。",
    "en": "Article-weighted observations, not submission rules. Inspect candidate pages in the source. Years may reflect online publication.",
}


def key(text: str) -> str:
    return re.sub(
        r"[^\w]+",
        "",
        unicodedata.normalize("NFKC", text).casefold().replace("&", "and"),
    )


@lru_cache(maxsize=2)
def read(profile: str) -> tuple[dict, ...]:
    if profile not in CAUTION:
        raise ValueError("Use cn or en. Do not pool languages.")
    with (ROOT / ("papers-" + profile + ".csv")).open(
        encoding="utf-8-sig", newline=""
    ) as f:
        rows = tuple(csv.DictReader(f))
    if not rows or not all(
        r["profile"] == profile and r["journal"] and r["sha256"] for r in rows
    ):
        raise ValueError("Invalid or incomplete layout index.")
    return rows


def select(
    profile: str,
    journal: str = "",
    group: str = "all",
    year_from: int = 0,
    year_to: int = 0,
) -> list[dict]:
    rows = read(profile)
    if group not in ("all", "economics", "related"):
        raise ValueError("group must be all, economics or related.")
    if not (0 <= year_from <= 9999 and 0 <= year_to <= 9999) or (
        year_to and year_from > year_to
    ):
        raise ValueError(
            "Check the inclusive metadata year range. Zero means unbounded."
        )
    term = key(journal)
    if len(journal) > 150 or (journal.strip() and not term):
        raise ValueError("Supply a journal title, not a path or punctuation.")
    titles = sorted({r["journal"] for r in rows})
    if term:
        term = key(ALIASES.get(term, term))
        exact = [j for j in titles if key(j) == term]
        if len(exact) > 1:
            raise ValueError("Ambiguous journal. Check the index for " + ", ".join(exact))
        if not exact:
            similar = [j for j in titles if term in key(j)]
            if similar:
                raise ValueError(
                    "No exact match. Do not substitute a different journal. "
                    "Similar titles in this index: " + ", ".join(similar)
                )
            return []
        titles = exact
    return [
        r
        for r in rows
        if r["journal"] in titles
        and (group == "all" or r["group"] == group)
        and year_from <= int(r["year"]) <= (year_to or 9999)
    ]


def distribution(values: Iterable[str]) -> dict:
    vals = sorted(float(v) for v in values if v != "")
    if not vals:
        return {"n": 0, "median": None, "q1": None, "q3": None}

    def pct(frac):
        k = (len(vals) - 1) * frac
        left = int(k)
        return round(
            vals[left] + (vals[min(left + 1, len(vals) - 1)] - vals[left]) * (k - left),
            3,
        )

    return {
        "n": len(vals),
        "median": round(median(vals), 3),
        "q1": pct(0.25),
        "q3": pct(0.75),
    }


def describe(rows: list[dict]) -> dict:
    if not rows:
        return {"papers": 0, "journals": 0}
    titles = Counter(r["journal"] for r in rows)
    years = [int(r["year"]) for r in rows]
    counts = Counter(r["layout"] for r in rows)
    fonts = Counter(r["body_font"] for r in rows if r["body_font"])
    return {
        "papers": len(rows),
        "journals": len(titles),
        "papers_by_journal": dict(sorted(titles.items())),
        "pages": sum(int(r["pages"]) for r in rows),
        "metadata_years": [min(years), max(years)],
        "columns": {name: counts[name] for name in ("one", "two", "mixed", "unknown")},
        "distributions": {k: distribution(r[k] for r in rows) for k in SIZES},
        "font_tags_top5": dict(fonts.most_common(5)),
        "font_tag_n": sum(fonts.values()),
        "papers_with_candidate": {
            t: sum(bool(r["first_" + t]) for r in rows) for t in TAGS
        },
        "table_candidates": sum(int(r["tables"]) for r in rows),
        "figure_candidates": sum(int(r["figures"]) for r in rows),
    }


def summary(
    profile: str,
    journal: str = "",
    group: str = "all",
    year_from: int = 0,
    year_to: int = 0,
) -> dict:
    rows = select(profile, journal, group, year_from, year_to)
    result = describe(rows)
    result.update(profile=profile, group=group, notice=CAUTION[profile])
    if len(rows) < 10:
        result["small_sample"] = True
    if result["journals"] == 1:
        result["screening"] = rows[0]["index"]
    return result


def examples(
    profile: str,
    feature: str = "table",
    journal: str = "",
    group: str = "all",
    year_from: int = 0,
    year_to: int = 0,
    limit: int = 5,
    offset: int = 0,
    query: str = "",
) -> dict:
    if feature not in TAGS + ("body",):
        raise ValueError("Use body, " + ", ".join(TAGS))
    if not 1 <= limit <= 15 or offset < 0 or len(query) > 180:
        raise ValueError("Limit 1-15, nonnegative offset, query length <= 180.")
    found = []
    for row in select(profile, journal, group, year_from, year_to):
        if query.strip() and not any(
            query.strip().casefold() in row[k].casefold()
            for k in ("paper_id", "title", "doi", "sha256")
        ):
            continue
        page = row.get("first_" + feature)
        if feature != "body" and not page:
            continue
        obj = {
            k: row[k]
            for k in (
                "paper_id",
                "journal",
                "title",
                "year",
                "doi",
                "landing",
                "pdf_url",
                "sha256",
                "layout",
                "body_font",
            )
        }
        obj.update(
            pdf_page=int(page) if page else None,
            body_pt=float(row["body_pt"]) if row["body_pt"] else None,
            article_pages=int(row["pages"]),
            skip_cover=int(row["cover_pages"]),
        )
        found.append(obj)
    return {
        "count": len(found),
        "items": found[offset : offset + limit],
        "feature": feature,
        "offset": offset,
        "notice": CAUTION[profile] + (
            {"cn": " 正文为整篇指标，无指定页码。",
             "en": " Body metrics describe the article and have no page locator."}[profile]
            if feature == "body" else ""
        ),
    }


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("profile", choices=tuple(CAUTION))
    p.add_argument("--journal", default="", help="Full journal title or an explicit alias such as JFQA")
    p.add_argument("--group", default="all", choices=("all", "economics", "related"))
    p.add_argument("--year-from", type=int, default=0)
    p.add_argument("--year-to", type=int, default=0)
    p.add_argument("--feature", choices=TAGS + ("body",))
    p.add_argument("--limit", type=int, default=5)
    p.add_argument("--offset", type=int, default=0)
    p.add_argument("--query", default="")
    args = vars(p.parse_args())
    try:
        if args["feature"]:
            result = examples(**args)
        else:
            if args["query"] or args["offset"] or args["limit"] != 5:
                p.error("Set --feature to filter or page examples.")
            result = summary(
                **{
                    k: args[k]
                    for k in ("profile", "journal", "group", "year_from", "year_to")
                }
            )
    except ValueError as e:
        p.error(str(e))
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
