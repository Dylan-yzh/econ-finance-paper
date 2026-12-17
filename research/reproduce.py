# Copyright (c) 2026 Dylan-yzh
# SPDX-License-Identifier: MIT
"""Reproduce summaries from the article-level index. Optionally verify locally held PDFs."""

import argparse
import csv
from hashlib import sha256
import io
import json
from pathlib import Path
import runpy
from urllib.parse import urlsplit

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "references" / "layout"
lib = runpy.run_path(str(ROOT / "scripts" / "layout.py"))


def table(parts):
    s = io.StringIO()
    writer = csv.DictWriter(s, fieldnames=list(parts[0]), lineterminator="\n")
    writer.writeheader()
    writer.writerows(parts)
    return s.getvalue()


def calculate(profile, rows):
    groups = ["all", "economics", "related"]
    langs = {
        g: lib["describe"]([r for r in rows if g == "all" or r["group"] == g])
        for g in groups
    }
    parts = []
    for j in sorted({r["journal"] for r in rows}):
        subset = [r for r in rows if r["journal"] == j]
        first = subset[0]
        d = lib["describe"](subset)
        part = {
            k: first[k] for k in ("profile", "journal", "group", "index", "index_entry")
        }
        part.update(
            papers=d["papers"],
            pages=d["pages"],
            year_min=d["metadata_years"][0],
            year_max=d["metadata_years"][1],
        )
        part.update(d["columns"])
        for name, values in d["distributions"].items():
            for key in ("n", "median", "q1", "q3"):
                part[name + "_" + key] = values[key]
        part["font_tag_n"] = d["font_tag_n"]
        if d["font_tags_top5"]:
            part["most_common_font_tag"], part["tag_count"] = next(
                iter(d["font_tags_top5"].items())
            )
        else:
            part.update(most_common_font_tag="", tag_count=0)
        for key, val in d["papers_with_candidate"].items():
            part["papers_" + key] = val
        part["table_candidates"] = d["table_candidates"]
        part["figure_candidates"] = d["figure_candidates"]
        parts.append(part)
    return {
        "journals-" + profile + ".csv": table(parts),
        "summary-" + profile + ".json": json.dumps(langs, indent=2, ensure_ascii=False)
        + "\n",
    }


def validate(rows):
    for field in ("sha256", "paper_id", "doi", "title"):
        values = [r[field].casefold() for r in rows if r[field]]
        if len(values) != len(set(values)):
            raise ValueError("Duplicate " + field)
    for r in rows:
        if not r["pdf_url"] or not r["title"] or not r["journal"]:
            raise ValueError("Incomplete source")
        for k in ("landing", "pdf_url"):
            url = urlsplit(r[k])
            if (
                url.scheme not in ("http", "https")
                or not url.hostname
                or url.username
                or url.password
            ):
                raise ValueError("Invalid source URL")
        for t in lib["TAGS"]:
            k = "first_" + t
            if r[k] and not 1 <= int(r[k]) - int(r["cover_pages"]) <= int(r["pages"]):
                raise ValueError("Invalid page " + r["paper_id"])
        if int(r["three_rule"]) > int(r["rule_candidates"]) or int(
            r["rule_candidates"]
        ) > int(r["tables"]):
            raise ValueError("Table candidate counts")
        for k in (
            "tables",
            "figures",
            "regression",
            "three_rule",
            "event",
            "mechanism",
            "note_pages",
            "ci_pages",
            "tstat_pages",
            "se_pages",
        ):
            tag = {"tables": "table", "figures": "figure"}.get(
                k, k.removesuffix("_pages")
            )
            if bool(int(r[k])) != bool(r["first_" + tag]):
                raise ValueError("Missing or unexpected locator " + r["paper_id"])
        if r["paper_id"] != r["profile"].upper() + "-" + r["sha256"][:12]:
            raise ValueError("Unstable paper ID")


def verify_corpus(rows, folder, jobs):
    from concurrent.futures import ProcessPoolExecutor

    remaining = {r["sha256"]: r for r in rows}
    todo = []
    for f in sorted(folder.rglob("*")):
        if f.suffix.lower() != ".pdf" or not f.is_file() or f.is_symlink():
            continue
        with f.open("rb") as stream:
            digest = sha256()
            for chunk in iter(lambda: stream.read(1 << 20), b""):
                digest.update(chunk)
        entry = remaining.pop(digest.hexdigest(), None)
        if entry:
            todo.append((f, entry))
    if remaining:
        raise ValueError(f"Missing exact PDF versions for {len(remaining)} papers")
    with ProcessPoolExecutor(max_workers=jobs) as pool:
        for index, ident in enumerate(pool.map(compare, todo, chunksize=2), 1):
            if index % 100 == 0:
                print(index, "PDFs checked", flush=True)


def compare(pair):
    file, row = pair
    mod = runpy.run_path(str(ROOT / "research" / "layout_pdf.py"))
    calc = mod["measure"](
        file, "zh" if row["profile"] == "cn" else "en", int(row["cover_pages"])
    )
    for key, value in calc.items():
        if key in row and ("" if value is None else str(value)) != row[key]:
            raise ValueError(f"Mismatch in {row['paper_id']} {key}")
    return row["paper_id"]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--write",
        action="store_true",
        help="Refresh the two summary JSONs and journal CSVs.",
    )
    parser.add_argument(
        "--corpus",
        type=Path,
        help="Optional local directory containing the exact published PDF files.",
    )
    parser.add_argument("--jobs", type=int, default=1, choices=range(1, 9))
    args = parser.parse_args()
    data = {p: list(lib["read"](p)) for p in ("cn", "en")}
    combined = data["cn"] + data["en"]
    validate(combined)
    for p, rows in data.items():
        for name, s in calculate(p, rows).items():
            path = DATA / name
            if args.write:
                path.write_bytes(s.encode("utf-8"))
            elif path.read_text(encoding="utf-8") != s:
                raise ValueError("Summary mismatch " + name)
        print(
            p,
            len(rows),
            "papers,",
            len(set(r["journal"] for r in rows)),
            "journals,",
            sum(int(r["pages"]) for r in rows),
            "pages",
        )
    if args.corpus:
        verify_corpus(combined, args.corpus, args.jobs)


if __name__ == "__main__":
    main()
