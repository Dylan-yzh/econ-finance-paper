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
            require("draw_china_area" in names, "Missing China area tool")
            econometrics = ("did_event", "trend_sensitivity", "placebo_density", "synthetic_path",
                            "robustness_forest", "marginal_effects", "specification_curve")
            require(all("draw_"+k in names for k in econometrics), "Missing econometrics tools")
            special = ("map", "scatter", "heatmap")
            require({"visual_evidence", "draw_exhibit", "build_panel_table"}.issubset(names), "Missing visual tools")
            require(all("draw_" + kind in names for kind in special), "Missing specialist tools")
            await call("visual_evidence", profile="all", reject=True)
            await call("visual_evidence", profile="cn", feature="table", shape="line", reject=True)
            await call("visual_evidence", profile="en", journal="Journal of Labor Economics", reject=True)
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
                expected = {"cn": (954, 2307, 69, 43, 16), "en": (1986, 2431, 15, 13, 29)}[code]
                for feature, n in zip(["figure","table","mechanism","event","regression"],expected):
                    v = await call("visual_evidence", profile=code, feature=feature, limit=1)
                    actual = v["statistics"].get("matched",{}).get("n",v["records"])
                    require(actual == n and v["items"][0]["pdf_page"]>0,"Visual index mismatch")
                v = await call("visual_evidence", profile=code, shape="interval", limit=1)
                require(v["records"] == (78 if code=="cn" else 218),"Shape mismatch")
                for k in econometrics:
                    tool = "draw_"+k
                    src = folder+"/"+k+".json"
                    dest = "outputs/"+code+"-"+k+".svg"
                    await call(tool, profile=code, source=folder+"/bars.json", output=dest, reject=True)
                    await call(tool, profile=code, source="../outside.json", output=dest, reject=True)
                    result = await call(tool, profile=code, source=src, output=dest)
                    await call(tool, profile=code, source=src, output=dest, reject=True)
                    raw = (work/dest).read_bytes()
                    require(hashlib.sha256(raw).hexdigest() == result["sha256"], "Bad econometric digest")
                    expected = (ASSETS/"econometrics"/code/(k+".svg")).read_text("utf-8")
                    require(raw.decode("utf-8") == expected, "Preview mismatch for "+k)
                group_path = "outputs/"+code+"-groups.svg"
                await call("draw_marginal_effects", profile=code, source=folder+"/heterogeneity.json",
                           output=group_path)
                require((work/group_path).read_text("utf-8") ==
                        (ASSETS/"econometrics"/code/"heterogeneity.svg").read_text("utf-8"),
                        "Subgroup example mismatch")
                print(code, "7 econometric tools and 8 examples verified through MCP")
                kinds = ("forest","bars","line","panels","pathways","outline","table",*special)
                if code == "cn":
                    kinds += ("map-city",)
                    require((work/folder/"china-codes.json").is_file(), "Missing China index")
                for kind in kinds:
                    src = folder + "/" + kind + ".json"
                    dst = "outputs/" + code + "-" + kind + (".docx" if kind=="table" else ".svg")
                    if kind in ("pathways","outline"):
                        result = await call("draw_diagram",source=src,output=dst)
                    else:
                        cmd = "build_panel_table" if kind=="table" else "draw_exhibit"
                        if kind in special or kind == "map-city":
                            cmd = "draw_map" if kind == "map-city" else "draw_" + kind
                            await call(cmd, profile=code, source=folder+"/line.json", output=dst, reject=True)
                        result = await call(cmd,profile=code,source=src,output=dst)
                        await call(cmd,profile=code,source=src,output=dst,reject=True)
                    raw = (work/dst).read_bytes()
                    require(hashlib.sha256(raw).hexdigest()==result["sha256"],"Wrong exhibit hash")
                    if code == "cn" and kind in ("map", "map-city"):
                        import base64
                        root_svg = ElementTree.fromstring(raw)
                        base = root_svg.find(".//{*}image")
                        original_sheet = (ASSETS / "china" / "GS-2021-5448.jpg").read_bytes()
                        require(base64.b64decode(base.get("href").split(",", 1)[1]) == original_sheet,
                                "Official sheet mismatch")
                        layer = root_svg.find(".//{*}g[@id='observations']")
                        require(len(layer) == (33 if kind == "map" else 292), "Wrong China layer")
                    elif kind in special:
                        expected_svg = (ASSETS / "exhibits" / code / (kind + ".svg")).read_text("utf-8")
                        require(raw.decode("utf-8") == expected_svg, "Specialist output differs from preview")
                    if kind=="table":
                        with ZipFile(work/dst) as z:
                            xml=z.read("word/document.xml")
                            require(b"<w:gridSpan" in xml and b"<w:tblHeader" in xml, "Header not merged")
                    else:
                        tree=ElementTree.fromstring(raw)
                        require(tree.tag.endswith("svg"),"Not SVG")
                        if kind=="outline":
                            require(not tree.findall(".//{*}polygon"),"Mind map gained arrows")
                        if kind=="pathways":
                            for edge in tree.findall(".//{*}polyline"):
                                xy=[p.split(",") for p in edge.attrib["points"].split()]
                                require(all(x==a or y==b for (x,y),(a,b) in zip(xy,xy[1:])),"Not orthogonal")
                if code == "cn":
                    (work/"bad.geojson").write_text('{"type":"FeatureCollection","features":[]}', "utf-8")
                    for bad_path in ("../bad.geojson", "bad.geojson", "bad.json"):
                        await call("draw_china_area", profile=code, source=folder+"/map.json",
                                   boundaries=bad_path, output="invalid.svg", reject=True)
                    require(not (work/"invalid.svg").exists(), "Invalid area sheet published")
                    if os.environ.get("ECON_TEST_MAPS"):
                        for level, stem, n in (("province", "map", 34), ("city", "map-city", 293)):
                            path = level+".geojson"
                            shutil.copyfile(Path(os.environ["ECON_TEST_MAPS"])/path, work/path)
                            args = dict(profile=code, source=folder+"/"+stem+".json", boundaries=path,
                                        output=level+".svg")
                            response = await call("draw_china_area", **args)
                            await call("draw_china_area", **args, reject=True)
                            raw = (work/args["output"]).read_bytes()
                            require(hashlib.sha256(raw).hexdigest() == response["sha256"], "Bad area output")
                            tree = ElementTree.fromstring(raw)
                            require(tree.get("data-geojson-sha256") == hashlib.sha256((work/path).read_bytes()).hexdigest(),
                                    "Boundary hash mismatch")
                            areas = tree.find(".//{*}g[@id='areas']")
                            require(sum(g.get("data-bin") != "excluded" for g in areas) == n, "Sample mismatch")
                            require(sum(g.get("data-bin") == "missing" for g in areas) == 1, "Lost missing value")
                            require(len(tree.findall(".//{*}path[@data-type='maritime']")) >= 10, "Lost line")
                            print(level, len(areas), "area features verified via MCP")
                print(code, subset["count"], "records, template and exhibits verified")
            for tool in ("draw_exhibit","build_panel_table","draw_map","draw_scatter","draw_heatmap"):
                await call(tool,profile="all",source="bad.json",output="new.svg",reject=True)
                await call(tool,profile="cn",source="../bad.json",output="new.svg",reject=True)
                await call(tool,profile="en",source="bad.json",output="rejected"+(".docx" if tool=="build_panel_table" else ".svg"),reject=True)
            missing = "period,estimate,lo,hi,kind\n-1,0,,,base\n0,1,-1,2,estimate\n1,,,,missing\n2,1,0,3,estimate\n4,1,0,3,estimate\n"
            (work/"gap.csv").write_text(missing,encoding="utf-8")
            await call("draw_event",source="gap.csv",output="gap.svg",connect=True)
            require((work/"gap.svg").read_text(encoding="utf8").count('data-join="adjacent"')==1,"Invalid connection over gap")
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
            print("PASS: 23 tools registered, bilingual exhibits, Word and path tests.")
            if not os.environ.get("ECON_TEST_MAPS"):
                print("Area rendering skipped without ECON_TEST_MAPS. Rejection tests passed.")


if __name__ == "__main__":
    with tempfile.TemporaryDirectory(prefix="econ-mcp-test-") as temp:
        workspace = Path(temp) / "test project"
        workspace.mkdir()
        asyncio.run(test(workspace))
