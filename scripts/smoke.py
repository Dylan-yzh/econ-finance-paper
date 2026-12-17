# Copyright (c) 2026 Dylan-yzh
# SPDX-License-Identifier: MIT

"""Exercise all local tools through a real MCP stdio session using synthetic inputs."""
from __future__ import annotations

import asyncio
import hashlib
import json
import os
from pathlib import Path
import shutil
import sys
import tempfile
from xml.etree import ElementTree
from zipfile import ZipFile

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

HERE = Path(__file__).resolve().parent
ASSETS = HERE.parent / "assets"


def require(condition, msg):
    if not condition:
        raise AssertionError(msg)


async def test(work: Path):
    for name in ("mechanism.json", "mindmap.json", "flow.json", "event.csv", "paper.json"):
        shutil.copyfile(ASSETS / name, work / name)
    bad = {"blocks": [{"type": "figure", "path": "../outside.png"}]}
    (work / "bad.json").write_text(json.dumps(bad), encoding="utf-8")
    original = (work / "paper.json").read_bytes()
    changed = json.loads(original)
    table = next(b for b in changed["blocks"] if b["type"] == "table")
    table["header"][0] = "changed cell"
    (work / "changed.json").write_text(json.dumps(changed), encoding="utf-8")
    (work / "existing.svg").write_bytes(b"existing")
    (work / "outputs").mkdir()
    params = StdioServerParameters(command=sys.executable,
                                  args=["-I", "-B", "-X", "utf8", str(HERE / "server.py"),
                                        "--workspace", str(work)],
                                  env={k: os.environ[k] for k in ("ECON_DOCUMENT_PYTHON",) if k in os.environ})
    async with stdio_client(params) as (reader, writer):
        async with ClientSession(reader, writer) as c:
            await c.initialize()
            names = {item.name for item in (await c.list_tools()).tools}
            require({"find_evidence", "build_paper", "check_paper", "draw_event",
                     "draw_diagram"}.issubset(names), "Missing tool")
            print("Connected:", sorted(names))

            async def call(name, *, reject=False, **kwargs):
                res = await c.call_tool(name, kwargs)
                err = res.is_error if hasattr(res, "is_error") else res.isError
                require(bool(err) == reject, f"{name} rejected={err}: {res.content!r}")
                if reject:
                    return {}
                obj = (res.structured_content if hasattr(res, "structured_content")
                       else getattr(res, "structuredContent", None))
                return obj if obj else json.loads(res.content[0].text)

            require({"journal_layout", "find_layout_examples"}.issubset(names), "Missing corpus tools")
            await call("journal_layout", profile="all", reject=True)
            await call("journal_layout", profile="en", journal="Economics", reject=True)
            await call("journal_layout", profile="en", journal="Journal of Labor Economics", reject=True)
            iza = await call("journal_layout", profile="en", journal="IZA Journal of Labor Economics")
            require(iza["papers"] == 20, "Exact journal selection failed")
            await call("find_layout_examples", profile="cn", feature="not_a_feature", reject=True)
            await call("find_layout_examples", profile="en", limit=16, reject=True)
            await call("journal_layout", profile="cn", year_from=2025, year_to=2024, reject=True)
            for code, papers, journals, title, topic in [
                ("cn", 400, 16, "财经研究", "event"),
                ("en", 600, 35, "JFQA", "table"),
            ]:
                overview = await call("journal_layout", profile=code)
                require((overview["papers"], overview["journals"]) == (papers, journals), "Sample changed")
                require(sum(overview["columns"].values()) == papers, "Invalid column denominator")
                single = await call("journal_layout", profile=code, journal=title)
                require(single["journals"] == 1 and single["papers"] >= 10, "Journal selection")
                match = await call("find_layout_examples", profile=code, journal=title, feature=topic, limit=1)
                item = match["items"][0]
                require(item["pdf_page"] > item["skip_cover"] and item["paper_id"].startswith(code.upper()+"-"), "Invalid page")
                check = await call("find_layout_examples", profile=code, query=item["paper_id"], feature="body")
                require(check["count"] == 1 and check["items"][0]["sha256"] == item["sha256"], "Index join failed")
                require(check["items"][0]["pdf_page"] is None, "Article metrics must not imply a page")
                empty = await call("journal_layout", profile=code, journal="UnlistedXYZ123")
                require(empty["papers"] == 0, "Unlisted journal silently substituted")
                print(code, papers, "papers in", journals, "journals, first", topic, "at PDF page", item["pdf_page"])

            index = await call("find_evidence", limit=1)
            require(index["count"] and len(index["items"]) == 1, "Empty journal index")
            for code in ("cn","en"):
                subset = await call("find_evidence", profile=code,limit=1)
                require(subset["count"] > 0, "No region-specific evidence")
                folder = "Edition-"+code
                result = await call("create_"+code+"_paper",folder=folder)
                require(result["simulated"] and result["profile"]==code,"Wrong profile")
                require(hashlib.sha256((work/result["path"]).read_bytes()).hexdigest()==result["sha256"],"Wrong copy")
                audit = await call("check_paper",source=result["path"],spec=result["source"])
                require(not audit["report"]["mismatches"] and audit["report"]["pictures"] == 3,"Template mismatch")
                await call("create_"+code+"_paper",folder=folder,reject=True)
                await call("create_"+code+"_paper",folder="../escape",reject=True)
                print(code, subset["count"], "records, template verified")
            await call("find_evidence",profile="../escape",reject=True)
            term = index["items"][0]["journal"]
            hits = await call("find_evidence", query=term)
            require(hits["items"][0]["journal"] == term, "Incorrect journal lookup")
            print("Journal index:", index["count"], "records")
            for kind in ("event", "mechanism", "mindmap", "flow"):
                src = kind + (".csv" if kind == "event" else ".json")
                dest = "outputs/示例_" + kind + ".svg"
                out = await call("draw_event" if kind == "event" else "draw_diagram",
                                 source=src, output=dest)
                data = (work / dest).read_bytes()
                require(ElementTree.fromstring(data).tag.endswith("svg"), "Invalid SVG")
                if kind == "mechanism":
                    paths = ElementTree.fromstring(data).findall(".//{*}polyline")
                    require(len(paths) == 6 and sum("stroke-dasharray" in p.attrib for p in paths) == 3,
                            "Dashed mechanism path lost its style at convergence")
                require(hashlib.sha256(data).hexdigest() == out["sha256"], "Wrong SHA-256")
            dest = "outputs/模拟结果.docx"
            await call("build_paper", source="paper.json", output=dest)
            with ZipFile(work / dest) as z:
                require(b"<w:tbl>" in z.read("word/document.xml"), "Missing native table")
            audit = await call("check_paper", source=dest, spec="paper.json")
            require(audit["report"]["checked_against_spec"] and not audit["report"]["mismatches"],
                    "Unexpected spec mismatch")
            await call("check_paper", source=dest, spec="changed.json", reject=True)
            await call("build_paper", source="paper.json", output=dest, reject=True)
            await call("build_paper", source="bad.json", output="bad.docx", reject=True)
            for invalid in ("existing.svg", "../escape.svg", r"..\escape.svg", "bad.docx",
                            "no/parent.svg", "NUL.svg", "existing.svg:hidden.svg",
                            str(work / "absolute.svg")):
                await call("draw_event", source="event.csv", output=invalid, reject=True)
            require((work / "existing.svg").read_bytes() == b"existing", "Original was modified")
            require(not (work / "bad.docx").exists(), "Invalid output was published")
            require((work / "paper.json").read_bytes() == original, "Spec was modified")
            print("PASS: four SVGs, editable DOCX, source comparison, mismatch and path safeguards.")


if __name__ == "__main__":
    with tempfile.TemporaryDirectory(prefix="econ-mcp-test-") as temp:
        workspace = Path(temp) / "test project"
        workspace.mkdir()
        asyncio.run(test(workspace))
