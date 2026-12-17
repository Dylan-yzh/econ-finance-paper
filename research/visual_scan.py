# Copyright (c) 2026 Dylan-yzh
# SPDX-License-Identifier: MIT
"""Second pass over the exact edition of each local PDF. No article text exported."""

from __future__ import annotations
import argparse
from collections import defaultdict
from concurrent.futures import ProcessPoolExecutor
import csv
import hashlib
import io
from pathlib import Path
import re
import runpy

import cv2
import numpy as np
import pymupdf as pdf

cv2.setNumThreads(1)
HERE = Path(__file__).resolve().parent
DATA = HERE.parent / "references"
base = runpy.run_path(str(HERE / "layout_pdf.py"))
NOTE = re.compile(
    r"^(?:notes?\s*[.:]|注\s*[:：]|资料来源|数据来源|sources?\s*[:.])", re.I
)
PANEL = re.compile(r"\b(?:panel|graph)\s*[\(\[]?([a-f])\b|[\(（]([a-f])[）)]\s*", re.I)
TYPES = [
    ("mechanism", base["MECH"]),
    ("event", base["EVENT"]),
    (
        "distribution",
        re.compile(
            r"核密度|分布图|直方图|histogram|densit(?:y|ies)|distribution of", re.I
        ),
    ),
    ("scatter", re.compile(r"散点|scatter|binned", re.I)),
    ("map", re.compile(r"空间分布|区位图|地理分布|\bmap of|choropleth", re.I)),
    (
        "trend",
        re.compile(r"趋势|演变|走势|变化趋势|\btrend|evolution|time series", re.I),
    ),
]
ZOOM = 1.5


def boundaries(row, captions, width, height):
    _, x, y, x1, y1, *_ = row
    left, right = width * 0.04, width * 0.96
    # A narrow centred label near a column midpoint is only a location clue.
    center = (x + x1) / 2
    if x1 < 0.525 * width and center < width * 0.36:
        right = width * 0.515
    elif x > 0.475 * width and center > width * 0.64:
        left = width * 0.485
    low, high = height * 0.04, height * 0.955
    for _, _, other, _ in captions:
        if other is row or other[3] < left or other[1] > right:
            continue
        if other[4] < y - 2:
            low = max(low, other[4])
        if other[2] > y1 + 2:
            high = min(high, other[2])
    return left, low, right, high


def table_box(c, bounds, rules, rows):
    x, y, r, b = bounds
    start = c[4] - 3
    for row in rows:
        if x < row[1] < r and row[2] > start + 36 and NOTE.search(row[0]):
            b = min(b, row[2])
    bands = [
        (pos, a, z)
        for pos, a, z in rules
        if start <= pos <= b and a < r - 20 and z > x + 20 and z - a > 0.22 * (r - x)
    ]
    best = None
    for top, a, z in bands:
        if top > start + 175:
            continue
        aligned = [
            j
            for j, i, k in bands
            if j >= top + 23 and abs(a - i) < 8 and abs(z - k) < 8
        ]
        if not aligned:
            continue
        last = max(aligned)
        score = (last - top) * (z - a) / (1 + max(0, top - start) / 88)
        if not best or score > best[0]:
            best = score, (a - 2, top - 2, z + 2, last + 2)
    return best[1] if best else None


def figure_box(c, bounds, objects, lang):
    left, top, r, bot = bounds
    # Cluster adjacent vertical projections of actual vector paths and image blocks.
    # Compare the nearest cluster on each side, including publications with titles above.
    choices = []
    for side in ("above", "below"):
        low, high = (top, c[2] + 2) if side == "above" else (c[4] - 2, bot)
        parts = []
        for x, y, x1, y1 in objects:
            if (
                y1 < low - 1
                or y > high + 1
                or x1 < left
                or x > r
                or y < low - 15
                or y1 > high + 15
            ):
                continue
            parts.append((max(low, y), min(high, y1), max(x, left), min(x1, r)))
        merged = []
        for y, y1, x, x1 in sorted(parts):
            if merged and y <= merged[-1][1] + 25:
                q = merged[-1]
                q[1], q[2], q[3] = max(q[1], y1), min(q[2], x), max(q[3], x1)
            else:
                merged.append([y, y1, x, x1])
        for a, b, x, x1 in merged:
            gap = (high - b) if side == "above" else (a - low)
            if gap > 100 or b - a < 24 or x1 - x < 50:
                continue
            bonus = 1.35 if side == "above" and lang == "zh" else 1
            choices.append(
                (
                    bonus * min(200, b - a) * min(245, x1 - x) / (12 + gap),
                    (x - 2, a - 2, x1 + 2, b + 2),
                )
            )
    return max(choices)[1] if choices else None


def long_lines(ink, vertical):
    if vertical:
        ink = ink.T.copy()
    n = ink.shape[1]
    k = max(22, round(n * (0.46 if vertical else 0.65)))
    kept = cv2.morphologyEx(ink, cv2.MORPH_OPEN, np.ones((1, k), np.uint8))
    indices = np.flatnonzero(kept.any(axis=1))
    return int(1 + np.sum(np.diff(indices) > 4)) if indices.size else 0


def describe(pg, caps, lang):
    rows = list(base["lines"](pg))
    W, H = pg.rect.width, pg.rect.height
    draws = pg.get_cdrawings()
    paths = []
    for d in draws:
        if "rect" not in d:
            continue
        a, b, c, e = d["rect"]
        if (c - a < 0.4 and e - b < 0.4) or (c - a > 0.93 * W and e - b > 0.90 * H):
            continue
        paths.append((a, b, c, e))
    rasters = [
        tuple(z["bbox"])
        for z in pg.get_image_info()
        if z["width"] > 10
        and z["height"] > 10
        and pdf.Rect(z["bbox"]).get_area() < W * H * 0.9
    ]
    rules = base["rule_segments"](pg)[0] if any(q[0] == "table" for q in caps) else []
    # All pages with candidates are rasterised, even when no box can be isolated.
    pix = pg.get_pixmap(
        matrix=pdf.Matrix(ZOOM, ZOOM), alpha=False, annots=False, colorspace=pdf.csRGB
    )
    arr = np.frombuffer(pix.samples_mv, np.uint8).reshape(pix.height, pix.width, 3)
    for kind, num, c, near in caps:
        bounds = boundaries(c, caps, W, H)
        box = None
        if not pg.rotation:
            box = (
                table_box(c, bounds, rules, rows)
                if kind == "table"
                else figure_box(c, bounds, paths + rasters, lang)
            )
        topic = (
            ("regression" if base["REG"].search(near) else "")
            if kind == "table"
            else next((k for k, m in TYPES if m.search(near)), "")
        )
        out = dict(
            page=pg.number + 1,
            kind=kind,
            number=num,
            caption_y=round(c[2], 1),
            cue=topic,
            event_cue=int(kind == "figure" and bool(base["EVENT"].search(near))),
            mechanism_cue=int(kind == "figure" and bool(base["MECH"].search(near))),
            box="",
            side="",
            color="",
            h_rules="",
            v_rules="",
            raster="",
            dash="",
            panel_letters="",
            star="",
            se_cue="",
            t_cue="",
            ci_cue="",
            note_side="",
        )
        if box:
            a, b, x, y = box
            a, b, x, y = max(0, a), max(0, b), min(W, x), min(H, y)
            cut = arr[int(b * ZOOM) : int(y * ZOOM), int(a * ZOOM) : int(x * ZOOM)]
            gray = cv2.cvtColor(cut, cv2.COLOR_RGB2GRAY)
            ink = (gray < 205).astype(np.uint8)
            if ink.sum() >= 100 and np.mean(ink) < 0.7:
                dif = cv2.subtract(
                    cv2.max(cv2.max(cut[:, :, 0], cut[:, :, 1]), cut[:, :, 2]),
                    cv2.min(cv2.min(cut[:, :, 0], cut[:, :, 1]), cut[:, :, 2]),
                )
                chrom = int(np.count_nonzero((dif >= 32) & (gray < 243)))
                focus = [
                    z for z in rows if a - 12 <= z[1] < x and b - 8 <= z[2] <= y + 4
                ]
                text = " ".join(z[0] for z in focus)
                panels = {
                    m[0].lower()
                    for m in re.finditer(r"(?i)\b(?:panel|graph)\s*[a-f]\b", text)
                }
                letters = {v.lower() for pair in PANEL.findall(text) for v in pair if v}
                note_lines = [
                    q
                    for q in rows
                    if a - 14 <= q[1] < x
                    and min(c[2], b) <= q[2] < min(bounds[3], max(c[4], y) + 70)
                ]
                nearby = " ".join(q[0] for q in note_lines)
                marked = [z for z in note_lines if NOTE.search(z[0])]
                places = {
                    "above" if z[2] < b else "below" if z[2] > y - 4 else "inside"
                    for z in marked
                }
                rect = pdf.Rect(a, b, x, y)
                image = any(
                    (pdf.Rect(u) & rect).get_area() > 0.12 * rect.get_area()
                    for u in rasters
                )
                dash = any(
                    re.search(r"\[\s*[\d.]", d.get("dashes") or "")
                    and "rect" in d
                    and d["rect"][2] >= a
                    and d["rect"][0] <= x
                    and d["rect"][1] <= y
                    and d["rect"][3] >= b
                    for d in draws
                )
                out.update(
                    box=" ".join(str(round(v, 1)) for v in (a, b, x, y)),
                    side="above" if c[2] < (b + y) / 2 else "below",
                    color="color"
                    if chrom >= max(35, 0.012 * int(ink.sum()))
                    else "mono",
                    h_rules=long_lines(ink, False),
                    v_rules=long_lines(ink, True),
                    raster=int(image),
                    dash=int(dash),
                    panel_letters=int(len(letters) >= 2 or len(panels) >= 2),
                    star=int(bool(re.search(r"\d\s*\*{1,3}", text))),
                    se_cue=int(bool(base["SE"].search(nearby))),
                    t_cue=int(bool(base["TSTAT"].search(nearby))),
                    ci_cue=int(bool(base["CI"].search(nearby))),
                    note_side="+".join(sorted(places)) or "none",
                )
        yield out


def process(task):
    path, r = task
    lang = "zh" if r["profile"] == "cn" else "en"
    captions = defaultdict(list)

    def add(i, *info):
        captions[i].append(info)

    results = []
    with pdf.open(path) as doc:
        summary = base["_scan"](
            doc, path, lang, int(r["cover_pages"]), None, on_caption=add
        )
        for k in ("sha256", "tables", "figures", "mechanism", "event", "pages"):
            if str(summary[k]) != r[k]:
                raise ValueError(f"Source or first pass changed: {r['paper_id']}, {k}")
        for i, caps in sorted(captions.items()):
            for obj in describe(doc[i], caps, lang):
                results.append(dict(paper_id=r["paper_id"], **obj))
    return results


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("corpus", type=Path)
    p.add_argument("--jobs", type=int, choices=range(1, 13), default=4)
    p.add_argument(
        "--output",
        type=Path,
        help="New directory. By default verify against the published CSVs.",
    )
    opts = p.parse_args()
    index = {}
    for lang in ["cn", "en"]:
        with (DATA / "layout" / f"papers-{lang}.csv").open(encoding="utf-8-sig") as f:
            for r in csv.DictReader(f):
                index[r["sha256"]] = r
    tasks = []
    for path in sorted(opts.corpus.rglob("*")):
        if path.is_file() and not path.is_symlink() and path.suffix.lower() == ".pdf":
            h = hashlib.sha256(path.read_bytes()).hexdigest()
            if h in index:
                tasks.append((path, index.pop(h)))
    if index:
        raise ValueError(f"Missing exact editions: {len(index)}")
    if opts.output:
        opts.output.mkdir(parents=True, exist_ok=False)
    by_lang = defaultdict(list)
    tasks.sort(key=lambda pair: pair[1]["paper_id"])
    with ProcessPoolExecutor(max_workers=opts.jobs) as pool:
        for n, out in enumerate(pool.map(process, tasks, chunksize=2), 1):
            if out:
                by_lang[out[0]["paper_id"][:2].lower()].extend(out)
            if n % 50 == 0:
                print(n, "PDFs remeasured", flush=True)
    for lang in ("cn", "en"):
        buf = io.StringIO()
        results = by_lang[lang]
        w = csv.DictWriter(buf, list(results[0]), lineterminator="\n")
        w.writeheader()
        w.writerows(results)
        name = f"objects-{lang}.csv"
        if opts.output:
            (opts.output / name).write_bytes(buf.getvalue().encode("utf8"))
        elif (DATA / "visual" / name).read_text(encoding="utf8") != buf.getvalue():
            raise ValueError("Measurements differ: " + name)
        print(
            lang,
            len(results),
            "candidate objects",
            sum(bool(r["box"]) for r in results),
            "boxes",
        )


if __name__ == "__main__":
    main()
