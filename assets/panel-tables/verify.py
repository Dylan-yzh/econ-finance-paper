# Copyright (c) 2026 Dylan-yzh
# SPDX-License-Identifier: MIT
"""Check native Word table structure, cell strings and validation with synthetic data."""

from copy import deepcopy
from io import BytesIO
import json
from pathlib import Path
import runpy
from zipfile import ZipFile
from xml.etree import ElementTree as ET

HERE = Path(__file__).resolve().parent
LIB = runpy.run_path(str(HERE.parents[1] / "scripts" / "panel_table.py"))
NS = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"


def require(ok):
    if not ok:
        raise ValueError("Unexpected panel table output")


def cells(row):
    return ["".join(n.text or "" for n in cell.iter(NS + "t")) for cell in row.findall(NS + "tc")]


def verify(profile):
    data = json.loads((HERE / f"{profile}.json").read_text(encoding="utf8"))
    original = deepcopy(data)
    with ZipFile(BytesIO(LIB["render"](data, profile))) as doc:
        require(doc.testzip() is None)
        body = ET.fromstring(doc.read("word/document.xml")).find(NS + "body")
    require(data == original)
    table = body.find(NS + "tbl")
    require(len(body.findall(NS + "tbl")) == 1)
    require(body[2 if data["note_position"] == "above" else 1] is table)
    rows = table.findall(NS + "tr")
    require(len(list(table.iter(NS + "tblHeader"))) == 2)
    require(len(list(table.iter(NS + "cantSplit"))) == len(rows))
    require(cells(rows[0]) == [""] + [g["label"] for g in data["groups"]])
    spans = [int(n.get(NS + "val")) for n in rows[0].iter(NS + "gridSpan")]
    require(spans == [len(g["columns"]) for g in data["groups"]])
    require(any(n.get(NS + "val") == "single" for n in table.iter(NS + "left"))
            == data["vertical_rules"])
    text = "".join(n.text or "" for n in body.iter(NS + "t"))
    require(("聚类的标准误" if profile == "cn" else "t-statistics") in text)
    i = 2
    for panel in data["panels"]:
        require(panel["label"] in cells(rows[i])[0])
        i += 1
        for row in panel["rows"]:
            values = [v if v in ("", "—") else f"{v}({s})" for v, s in zip(row["values"], row["stats"])]
            require(cells(rows[i]) == [row["label"]] + values)
            i += 1
        for row in panel["summary"]:
            require(cells(rows[i]) == [row["label"]] + row["values"])
            i += 1
    require(i == len(rows))
    for key, value in [
        ("statistic", "z"), ("vertical_rules", 1), ("unknown", "x"), ("cluster", ""),
        ("caption", "two\nlines"), ("note_position", "left"), ("panels", []),
        ("stats", ["—"] * 4), ("values", ["0.010"]), ("values", [1, 2, 3, 4]),
        ("values", ["NaN"] * 4), ("stats", ["(1.0)"] * 4), ("star_note", ""),
        ("stats", ["−1.5"] * 4 if profile == "cn" else ["1.2*"] * 4)
    ]:
        bad = deepcopy(data)
        target = bad["panels"][0]["rows"][0] if key in ("stats", "values") else bad
        target[key] = value
        try:
            LIB["render"](bad, profile)
        except ValueError:
            continue
        raise ValueError(f"Invalid {key} accepted")
    print(profile, len(rows), "rows, all checks passed")


if __name__ == "__main__":
    for lang in ("cn", "en"):
        verify(lang)
