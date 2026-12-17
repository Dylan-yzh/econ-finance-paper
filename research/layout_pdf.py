# Copyright (c) 2026 Dylan-yzh
# SPDX-License-Identifier: MIT
"""Read-only measurement of one text-based, published PDF, without exporting article text.

Optional research dependency: PyMuPDF 1.28.2. The MCP server never imports it.
Use only with files you are entitled to process. All reported page numbers are
one-based PDF indices, including any excluded repository cover in the numbering.
"""

from __future__ import annotations
import argparse
from collections import Counter
import hashlib
import json
from pathlib import Path
import re
from statistics import median
import unicodedata

import pymupdf as fitz

REF = re.compile(
    r"^(?:\d+[\s.]*)?(?:references(?: and notes)?|bibliography|"
    r"(?:主要)?参\s*考\s*文\s*献(?:\s*[/(:：]?\s*references\s*\)?)?|參考文獻)[:：]?$",
    re.I,
)


SPACED = re.compile(r"^(T\s+A\s+B\s+L\s+E|F\s+I\s+G\s+U\s+R\s+E)(?=\s*\d)", re.I)

CAP = re.compile(
    r"^(表|图|圖|table|fig(?:ure)?\.?)\s*([1-9]\d{0,2}|[IVX]{1,6}|[一二三四五六七八九十]+)(?=[\s.:、\-—：．]|$|[\u3400-\u9fff])",
    re.I,
)
PROSE = re.compile(
    r"^(?:shows?|reports?|presents?|lists?|depicts?|displays?|illustrates?|summari[sz]es?|plots?|provides?|gives?|includes?|contains?|describes?|compares?|indicates?|documents?|also|and|in|is|was|represents?|suggests?|has|have|had|does|do|was|will|as seen|for now|for the|by the|in the|which|below|illustrated|further|illustrate|discusses|demonstrate|present|offer|shows|portrays|presents|above|below|we|can|demonstrates?|reveals?)\b|^(?:中(?:所|的|列|可|显|有|给|第|展示|报告)|列\s*[(（\d]|(?:指标|数据|结果|数值|模型)(?:反映|显示|表明|说明|揭示|给出|可知)|描绘了|描画了|展示了|反映了|绘出了|刻画了|说明了|结果显示|进一步|绘制了|第\s*[(（\d]|给出了|总结了|描述了|的|所示|报告|汇报|列出|显示|可见|给出|表明|可以|说明|反映|分别|为|展示|和|、|与|结果表明|见|是)",
    re.I,
)
SUBSET = re.compile(r"^[A-Z]{6}\+")
CJK = re.compile(r"[\u3400-\u9fff]")
LAT = re.compile(r"[a-zA-Z]")
REG = re.compile(
    r"回归|估计结果|實證結果|基准结果|regression|estimat(?:ion|es|or)|baseline results|least squares|fixed effects",
    re.I,
)
EVENT = re.compile(
    r"动态效应|动态影响|平行趋势|事前趋势|事件研究|事件分析|event[\s-]stud|dynamic effects?|parallel trends?|pre[\s-]?trends?",
    re.I,
)
MECH = re.compile(
    r"机制|机理|作用路径|影响路径|分析框架|理论框架|概念框架|mechanism|(?:conceptual|theoretical|analytical) (?:framework|model)|causal (?:path|diagram)",
    re.I,
)
SE = re.compile(r"标准误|標準誤|standard errors?|\bs\.e\.", re.I)
TSTAT = re.compile(r"\b[tz][\s-]*(?:statistics?|values?)|[tz]\s*(?:值|统计量)", re.I)
CI = re.compile(
    r"置信区间|置信区間|信賴區間|confidence (?:intervals?|bands?)|\b95\s*%?\s*(?:CI|C\.I\.)\b",
    re.I,
)


def norm(s):
    return " ".join(unicodedata.normalize("NFKC", s).split())


def dominant(counter):
    return counter.most_common(1)[0][0] if counter else None


def font_label(tag):
    if not tag or not tag.isascii() or not tag.isprintable():
        return None
    return tag


def lines(page):
    # Exclude image bytes and use horizontal text lines.
    flags = fitz.TEXTFLAGS_DICT & ~fitz.TEXT_PRESERVE_IMAGES
    for b in page.get_text("dict", flags=flags)["blocks"]:
        if b["type"] != 0:
            continue
        prior = None
        for line in b["lines"]:
            spans = line["spans"]
            if not spans or line["dir"][0] < 0.96:
                continue
            s = norm("".join(v["text"] for v in spans))
            s = SPACED.sub(lambda m: m.group().replace(" ", ""), s)
            if not s:
                continue
            m = max(spans, key=lambda v: len(v["text"].strip()))
            x, y, x1, y1 = line["bbox"]
            size = round(m["size"], 1)
            lead = None
            if prior and abs(x - prior[0]) < 16 and size == prior[2]:
                delta = m["origin"][1] - prior[1]
                if size * 0.95 <= delta <= size * 2.25:
                    lead = round(delta, 1)
            prior = (x, m["origin"][1], size)
            yield s, x, y, x1, y1, size, SUBSET.sub("", m["font"]), lead


def merge_segments(segments, threshold):
    # A single visual rule may be emitted as many per-cell strokes.
    groups = {}
    for pos, start, end in sorted(segments):
        if pos not in groups:
            for delta in (-1, 1):
                if pos + delta in groups:
                    pos += delta
                    break
        groups.setdefault(pos, []).append((start, end))
    for pos, spans in groups.items():
        spans.sort()
        lo, hi = spans[0]
        for a, b in spans[1:]:
            if a <= hi + 1.5:
                hi = max(hi, b)
            else:
                if hi - lo >= threshold:
                    yield pos, lo, hi
                lo, hi = a, b
        if hi - lo >= threshold:
            yield pos, lo, hi


def rule_segments(page):
    """Collect vector rules. No line is inferred from bitmap pixels."""
    h, v = set(), set()
    for d in page.get_cdrawings():
        for item in d["items"]:
            if item[0] == "l":
                (x, y), (x1, y1) = item[1:3]
            elif item[0] == "re":
                x, y, x1, y1 = item[1]
            else:
                continue
            if abs(y1 - y) <= 1.5 and abs(x1 - x) >= 3:
                h.add((round(y), min(x, x1), max(x, x1)))
            if abs(x1 - x) <= 1.5 and abs(y1 - y) >= 3:
                v.add((round(x), min(y, y1), max(y, y1)))
    return list(merge_segments(h, page.rect.width * 0.25)), list(merge_segments(v, 18))


def ruled(caption, geom, rows, height):
    """Find a simple three-rule candidate. Return None for missing geometry."""
    horizontal, vertical = geom
    _, x, y, x1, y1, *_ = caption
    for top, a, b in horizontal:
        if not (-1 <= top - y1 <= 65 and a - 12 <= (x + x1) / 2 <= b + 12):
            continue
        stop = min(
            (
                r[2]
                for r in rows
                if r[2] > top + 15
                and a - 10 <= r[1] <= b
                and (
                    CAP.match(r[0])
                    or re.match(r"^(?:[Nn]otes?[.:]|注[:：]|资料来源)", r[0])
                )
            ),
            default=height * 0.965,
        )
        group = [
            yy
            for yy, xx, zz in horizontal
            if top <= yy < stop and abs(a - xx) < 5 and abs(b - zz) < 5
        ]
        unique = []
        for z in group:
            if not unique or z - unique[-1] > 3:
                unique.append(z)
        if len(unique) < 2:
            continue
        if len(unique) != 3 or unique[1] - top > 72 or unique[-1] - unique[1] < 15:
            return False
        return not any(
            a - 2 <= xx <= b + 2 and min(yy1, unique[-1]) - max(yy, top) >= 17
            for xx, yy, yy1 in vertical
        )
    return None


def measure(path, lang, skip=0, audit=None):
    if lang not in ("zh", "en"):
        raise ValueError("lang must be zh or en")
    with fitz.open(path) as doc:
        return _scan(doc, path, lang, skip, audit)


def _scan(doc, path, lang, skip, audit, on_caption=None):
    if not doc.is_pdf or doc.needs_pass or not 0 <= skip < len(doc):
        raise ValueError("Unreadable document or invalid cover count")
    sizes, fonts, leads, columns, counts = (Counter() for _ in range(5))
    widths, heights = [], []
    examples = {}
    caps = {"table": set(), "figure": set()}
    cap_size = {"table": [], "figure": []}
    refs = False
    char_count = han = letters = readable = 0
    for i in range(skip, len(doc)):
        pg = doc[i]
        w, h = pg.rect.width, pg.rect.height
        widths.append(w)
        heights.append(h)
        rows = list(lines(pg))
        text = "\n".join(r[0] for r in rows)
        if audit is not None:
            audit(i, text)
        nc = len(CJK.findall(text))
        ne = len(LAT.findall(text))
        han += nc
        letters += ne
        char_count += len(text)
        readable += int(nc + ne >= 100)
        if refs:
            continue
        if (i - skip) >= (len(doc) - skip) * 0.4:
            for pos, row in enumerate(rows):
                if REF.fullmatch(row[0]):
                    refs = True
                    rows = rows[:pos]
                    text = "\n".join(r[0] for r in rows)
                    break
        left = right = wide = 0
        geometry = None
        for row in rows:
            s, x, y, x1, y1, size, font, lead = row
            if not (h * 0.015 < y < h * 0.985):
                continue
            match = CAP.match(s)
            if match and len(s) < 230:
                label = match[1].lower()
                kind = "table" if label in ("表", "table") else "figure"
                rest = s[match.end() :].strip(" .:：．—-")
                num = match[2].upper()
                if (
                    num in caps[kind]
                    or PROSE.search(rest)
                    or re.match(
                        r"^(?:I |We |This |The (?:data|results?|coefficients?) (?:show|are|has|have)|In (?:the|this) |It |These |As |For now,|For example,|However,|Hence,|Thus,)",
                        rest,
                    )
                    or (
                        label in ("table", "figure", "fig.", "fig")
                        and s[match.end() :] == "."
                        and s[0].islower()
                    )
                    or (label in ("表", "图", "圖") and "。" in rest and len(rest) > 18)
                    or (
                        match[0].lower().startswith(("table", "fig"))
                        and s[match.end() :].startswith(". ")
                        and re.search(r"[.!?] [A-Z]", rest)
                        and len(rest) > 45
                        and not re.search(r"Notes?:", rest)
                    )
                    or (
                        re.search(r"[。.]", rest)
                        and len(rest) > 95
                        and label in ("图", "表", "圖")
                    )
                    or re.match(r"^(?:[(（][a-h0-9]|[:,，。;；)）])", rest)
                ):
                    continue
                if lang == "zh" and label not in ("图", "表", "圖"):
                    # Avoid counting translated labels twice in a bilingual caption.
                    continue
                if lang == "en" and label in ("图", "表", "圖"):
                    continue
                if re.match(r"^\s*[,，。;；)）]", rest):
                    continue
                caps[kind].add(num)
                cap_size[kind].append(size)
                examples.setdefault(kind, i + 1)
                near = " ".join(
                    z[0]
                    for z in rows
                    if y - 9 <= z[2] < y + 42 and z[3] >= x - 30 and z[1] <= x1 + 30
                )
                if on_caption is not None:
                    on_caption(i, kind, num, row, near)
                if kind == "figure":
                    if EVENT.search(near):
                        counts["event"] += 1
                        examples.setdefault("event", i + 1)
                    if MECH.search(near):
                        counts["mechanism"] += 1
                        examples.setdefault("mechanism", i + 1)
                else:
                    if geometry is None:
                        geometry = rule_segments(pg)
                    style = ruled(row, geometry, rows, h)
                    if style is not None:
                        counts["rule_candidates"] += 1
                        if style:
                            counts["three_rule"] += 1
                            examples.setdefault("three_rule", i + 1)
                    if REG.search(near):
                        counts["regression"] += 1
                        examples.setdefault("regression", i + 1)
                continue
            if (
                not h * 0.055 < y < h * 0.94
                or i == skip
                or not 7 <= size <= 16
                or not w * 0.245 < x1 - x <= w * 0.93
            ):
                continue
            n = len((CJK if lang == "zh" else LAT).findall(s))
            if n < (12 if lang == "zh" else 21):
                continue
            if x1 - x > w * 0.535:
                wide += 1
            elif x1 <= w * 0.54:
                left += 1
            elif x >= w * 0.46:
                right += 1
            sizes[size] += n
            fonts[font] += n
            if lead is not None:
                leads[lead] += 1
        if wide >= 6 and wide >= left + right:
            columns["one"] += 1
        elif min(left, right) >= 4 and left + right > wide:
            columns["two"] += 1
        for metric, pattern in (("se", SE), ("tstat", TSTAT), ("ci", CI)):
            if pattern.search(text):
                counts[metric + "_pages"] += 1
                examples.setdefault(metric, i + 1)
        if re.search(
            r"(?i)(?:notes?|注[:：]|说明[:：]).{0,350}(?:标准误|standard errors?|t[\s-]*statistic|显著|\*\*|置信区间|significan)",
            text.replace("\n", " "),
        ):
            counts["note_pages"] += 1
            examples.setdefault("note", i + 1)
    n = len(doc) - skip
    one, two = columns["one"], columns["two"]
    layout = (
        "unknown"
        if one + two < 2
        else ("one" if one >= 2 * two else "two" if two >= 2 * one else "mixed")
    )
    result = dict(
        sha256=hashlib.sha256(Path(path).read_bytes()).hexdigest(),
        pages=n,
        cover_pages=skip,
        readable_pages=readable,
        han=han,
        letters=letters,
        characters=char_count,
        references_detected=int(refs),
        page_width_mm=round(median(widths) * 25.4 / 72, 1),
        page_height_mm=round(median(heights) * 25.4 / 72, 1),
        body_pt=dominant(sizes),
        body_font=font_label(dominant(fonts)),
        line_pitch_pt=dominant(leads),
        layout=layout,
        one_col_pages=one,
        two_col_pages=two,
        tables=len(caps["table"]),
        figures=len(caps["figure"]),
        table_label_pt=median(cap_size["table"]) if cap_size["table"] else None,
        figure_label_pt=median(cap_size["figure"]) if cap_size["figure"] else None,
    )
    for key in (
        "rule_candidates",
        "three_rule",
        "regression",
        "event",
        "mechanism",
        "se_pages",
        "tstat_pages",
        "ci_pages",
        "note_pages",
    ):
        result[key] = counts[key]
    for key in (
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
    ):
        result["first_" + key] = examples.get(key)
    return result


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("pdf", type=Path)
    p.add_argument("--lang", required=True, choices=["en", "zh"])
    p.add_argument("--skip", type=int, default=0, help="Repository cover pages to omit")
    args = p.parse_args()
    print(
        json.dumps(
            measure(args.pdf, args.lang, args.skip), ensure_ascii=False, indent=2
        )
    )
