# Copyright (c) 2026 Dylan-yzh
# SPDX-License-Identifier: MIT

"""Local stdio tools for econ-finance-paper. All project paths are workspace-relative."""
from __future__ import annotations

import argparse
import csv
import functools
import hashlib
import json
import os
from pathlib import Path, PureWindowsPath
import re
import runpy
import stat
import subprocess
import sys
import tempfile
import zipfile

try:
    from mcp.server.mcpserver import MCPServer
    from mcp.server.mcpserver.exceptions import ToolError
except ModuleNotFoundError as exc:
    if exc.name != "mcp.server.mcpserver":
        raise
    from mcp.server.fastmcp import FastMCP as MCPServer  # SDK 1.x
    from mcp.server.fastmcp.exceptions import ToolError

HERE = Path(__file__).resolve().parent
INDEX = HERE.parent / "references" / "journals.csv"
FIELDS = ("journal", "kind", "title", "year", "locator", "observation", "use", "url")
SIZE = {".geojson": 16, ".csv": 8, ".json": 8, ".docx": 64, ".png": 32, ".jpg": 32, ".jpeg": 32}
DEVICE = re.compile(r"(?i)^(con|prn|aux|nul|com[1-9¹²³]|lpt[1-9¹²³]|conin\$|conout\$)(?:\.|$)")


def local(root: Path, raw: str, suffixes: tuple[str, ...], new: bool = False) -> Path:
    """Confine paths to actual directories, excluding links, devices and NTFS streams."""
    if not isinstance(raw, str) or not raw or len(raw) > 512 or PureWindowsPath(raw).anchor:
        raise ValueError("Use a relative path inside the workspace.")
    parts = raw.replace("\\", "/").split("/")
    p = root
    for i, part in enumerate(parts):
        if (not part or part in {".", ".."} or part.endswith((".", " "))
                or DEVICE.match(part) or re.search(r'[\x00-\x1f:<>|"?*]', part)):
            raise ValueError("Invalid relative path component.")
        p = p / part
        if i == len(parts) - 1 and p.suffix.lower() not in suffixes:
            raise ValueError("Required extension: " + ", ".join(suffixes))
        try:
            info = p.lstat()
        except FileNotFoundError:
            if new and i == len(parts) - 1:
                return p
            raise ValueError("Input or parent directory is missing.") from None
        if (stat.S_ISLNK(info.st_mode) or getattr(info, "st_file_attributes", 0) & 0x400
                or not p.resolve().is_relative_to(root)):
            raise ValueError("Links and reparse points are not accepted.")
        if i < len(parts) - 1:
            if not stat.S_ISDIR(info.st_mode):
                raise ValueError("The output parent must be an existing directory.")
        elif new:
            raise ValueError("Output exists. Choose a new filename.")
        elif not stat.S_ISREG(info.st_mode) or info.st_nlink != 1:
            raise ValueError("Input must be a regular file without hard links.")
        elif info.st_size > SIZE[p.suffix.lower()] * 1024 * 1024:
            raise ValueError("Input is larger than the local MCP file limit.")
    return p


def validate_spec(spec: Path) -> None:
    data = json.loads(spec.read_text(encoding="utf-8-sig"))
    if not isinstance(data, dict) or not isinstance(data.get("blocks"), list):
        raise ValueError("Expected a manuscript JSON object with blocks.")
    for block in data["blocks"]:
        if not isinstance(block, dict):
            raise ValueError("Expected an object for each block.")
        if block.get("type") == "figure":
            local(spec.parent, block.get("path"), (".png", ".jpg", ".jpeg"))


def invoke(script: str, directory: Path, *args: object) -> str:
    """Run only a packaged Python entry point, with no shell or caller-defined switches."""
    target = HERE / script
    if script not in {"figures.py", "journal.py", "exhibits.py", "panel_table.py", "china_area.py", "econometrics.py"} or not target.is_file():
        raise ValueError("Required helper is missing in this installation.")
    python = sys.executable
    if script in {"journal.py", "panel_table.py"}:
        python = os.environ.get("ECON_DOCUMENT_PYTHON") or python
        if not Path(python).is_absolute() or not Path(python).is_file():
            raise ValueError("ECON_DOCUMENT_PYTHON must be an absolute interpreter path.")
    command = [python, "-I", "-B", "-X", "utf8", str(target), *map(str, args)]
    try:
        result = subprocess.run(command, cwd=directory, capture_output=True, timeout=90,
                                stdin=subprocess.DEVNULL, encoding="utf-8", errors="replace",
                                creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
    except subprocess.TimeoutExpired:
        raise ValueError("Renderer timed out after 90 seconds.") from None
    if result.returncode:
        msg = (result.stderr or result.stdout).strip().splitlines()
        raise ValueError("Helper rejected input: " + (msg[-1][:1100] if msg else "no details"))
    return result.stdout.strip()[:8192]


def write_result(root: Path, dest: str, source: Path, helper: str, action: str,
                 options: tuple[str, ...] = ()) -> dict:
    ext = ".docx" if action == "build" or helper == "panel_table.py" else ".svg"
    local(root, dest, (ext,), True)
    with tempfile.TemporaryDirectory(prefix=".econ-", dir=root) as temp:
        output = Path(temp) / ("result" + ext)
        invoke(helper, Path(temp), action, source, "-o", output, *options)
        data = output.read_bytes()
        if not data:
            raise ValueError("Helper produced no output.")
        out = local(root, dest, (ext,), True)
        # Exclusive create also protects a concurrent caller using this filename.
        with out.open("xb") as stream:
            stream.write(data)
        return {"path": out.relative_to(root).as_posix(), "bytes": len(data),
                "sha256": hashlib.sha256(data).hexdigest()}


def make_server(root: Path):
    server = MCPServer("econ-finance-paper", log_level="WARNING")

    layout_index = runpy.run_path(str(HERE / "layout.py"))
    visuals = runpy.run_path(str(HERE / "visual_evidence.py"))

    def tool(func):
        @functools.wraps(func)
        def handle(*args, **kwargs):
            try:
                return func(*args, **kwargs)
            except (ValueError, csv.Error, zipfile.BadZipFile) as exc:
                raise ToolError(str(exc)) from None
            except OSError:
                raise ToolError("Check the workspace paths, permissions and installation.") from None
        return server.tool()(handle)

    def copy_profile(code: str, folder: str) -> dict:
        # Copy only packaged synthetic materials. Never read an arbitrary template path.
        if not re.fullmatch(r"[A-Za-z0-9_一-鿿][A-Za-z0-9_一-鿿 -]{0,63}", folder) or folder.endswith(" ") or DEVICE.fullmatch(folder):
            raise ValueError("Use a new folder name, 1-64 letters, digits, CJK, spaces, _ or -.")
        directory = root / folder
        if directory.exists() or directory.is_symlink():
            raise ValueError("Choose an unused folder name.")
        template = HERE.parent / "assets" / "profiles" / code
        fixed = ["paper.json", "event.csv", "mechanism.json", "flow.json", "mindmap.json", "style.md"]
        fixed += [f"{stem}.{ext}" for stem in ("flow","mindmap","mechanism","event") for ext in ("png","svg")]
        with tempfile.TemporaryDirectory(prefix=".econ-", dir=root) as tmp:
            staged = Path(tmp)
            assets = HERE.parent / "assets"
            originals = {name: template / name for name in fixed}
            for stem in ("forest", "line", "bars", "panels", "map", "scatter", "heatmap"):
                originals[stem + ".json"] = assets / "exhibits" / code / (stem + ".json")
            if code == "cn":
                originals["map-city.json"] = assets / "exhibits" / "cn" / "map-city.json"
                originals["china-codes.json"] = assets / "china" / "anchors.json"
            for stem in ("did_event", "trend_sensitivity", "placebo_density", "synthetic_path",
                         "robustness_forest", "marginal_effects", "specification_curve", "heterogeneity"):
                originals[stem + ".json"] = assets / "econometrics" / code / (stem + ".json")
            originals["table.json"] = assets / "panel-tables" / (code + ".json")
            originals["pathways.json"] = assets / "pathways" / (code + ".json")
            originals["outline.json"] = assets / "pathways" / ("map-" + code + ".json")
            fixed = list(originals)
            for name, original in originals.items():
                if not original.is_file() or original.is_symlink():
                    raise ValueError("Template assets incomplete.")
                (staged / name).write_bytes(original.read_bytes())
            validate_spec(staged / "paper.json")
            invoke("journal.py", staged, "build", staged / "paper.json", "-o", staged / "sample.docx")
            directory.mkdir(mode=0o700)
            for name in fixed + ["sample.docx"]:
                with (directory / name).open("xb") as stream:
                    stream.write((staged / name).read_bytes())
        return {"profile":code, "simulated":True, "path":folder+"/sample.docx",
                "source":folder+"/paper.json", "guide":folder+"/style.md", "file_count":len(fixed)+1,
                "sha256":hashlib.sha256((directory/"sample.docx").read_bytes()).hexdigest()}

    @tool
    def create_cn_paper(folder: str) -> dict:
        """在工作区新建国内中文经济金融论文示例，含模拟表、机制图、事件图、筛样图、思维导图及可编辑 Word。仅传新目录名。"""
        return copy_profile("cn", folder)

    @tool
    def create_en_paper(folder: str) -> dict:
        """Create an English international economics or finance sample in a new folder. Includes editable Word, simulated tables, four figures and sources."""
        return copy_profile("en", folder)

    @tool
    def find_evidence(query: str = "", limit: int = 10, offset: int = 0, profile: str = "all") -> dict:
        """Search the local index. profile cn for Chinese journals, en for international journals in English, all for the full original catalogue."""
        if not (1 <= limit <= 30 and offset >= 0 and len(query) <= 180):
            raise ValueError("Use limit 1–30, nonnegative offset and a query up to 180 characters.")
        phrase = query.strip().casefold()
        if profile not in ("all","cn","en"):
            raise ValueError("Use profile all, cn or en.")
        evidence = INDEX if profile == "all" else INDEX.with_name("journals-"+profile+".csv")
        with evidence.open(encoding="utf-8-sig", newline="") as stream:
            reader = csv.DictReader(stream)
            if not set(FIELDS).issubset(reader.fieldnames or []):
                raise ValueError("Journal index has unexpected columns.")
            hits = [{f: row.get(f) or "" for f in FIELDS} for row in reader
                    if any(phrase in (row.get(f) or "").casefold() for f in FIELDS)]
        return {"count": len(hits), "offset": offset, "items": hits[offset:offset + limit]}

    @tool
    def journal_layout(profile: str, journal: str = "", group: str = "all",
                       year_from: int = 0, year_to: int = 0) -> dict:
        """Summarize published layouts, one language at a time. Use cn or en, an optional full journal title or explicit alias, group all/economics/related and inclusive metadata years (zero unbounded). Returns sample sizes, columns, point sizes, page dimensions and candidate counts. Not submission rules."""
        return layout_index["summary"](profile, journal, group, year_from, year_to)

    @tool
    def find_layout_examples(profile: str, feature: str = "table", journal: str = "",
                             group: str = "all", year_from: int = 0, year_to: int = 0,
                             limit: int = 5, offset: int = 0, query: str = "") -> dict:
        """Find cited paper IDs, URLs and first PDF candidate pages in cn or en. Features: body (article only, pdf_page is null), table, figure, three_rule, regression, event, mechanism, se, tstat, ci, note. Filter by journal, group, years, title/DOI/ID query. Inspect before citing. Never fetches a PDF."""
        return layout_index["examples"](profile, feature, journal, group, year_from, year_to,
                                        limit, offset, query)

    @tool
    def visual_evidence(profile: str, feature: str = "figure", journal: str = "",
                        group: str = "all", shape: str = "", limit: int = 5, offset: int = 0) -> dict:
        """Look up cn/en figure and table measurements or targeted event, mechanism, regression, spot_table, spot_figure page checks. Use a full journal name. Optional figure shape: line, interval, bar, scatter, diagram, map, matrix, mixed, other, unclear. Candidate and review counts are not journal adoption rates."""
        return visuals["query"](profile, feature, journal, group, shape, limit, offset)

    def exhibit(profile: str, source: str, output: str, helper: str, kind: str = "") -> dict:
        if profile not in ("cn", "en"):
            raise ValueError("Choose cn or en.")
        src = local(root, source, (".json",))
        if src.stat().st_size > 1024 * 1024:
            raise ValueError("Use a JSON file up to 1 MiB.")
        options = ("--expect-kind", kind) if kind else ()
        return write_result(root, output, src, helper, profile, options)

    @tool
    def draw_exhibit(profile: str, source: str, output: str) -> dict:
        """Draw a forest plot with supplied bounds, a line chart or grouped bars from a project JSON. Use cn/en and a new SVG path. Line and bar charts can share scales across panels."""
        return exhibit(profile, source, output, "exhibits.py")

    @tool
    def draw_map(profile: str, source: str, output: str) -> dict:
        """Draw an offline map. Chinese map.json and map-city.json place data at provincial or city seats on the complete official sheet. These local drafts require separate review before publication. Generic choropleths use inline polygons. Use cn/en and a new SVG path."""
        return exhibit(profile, source, output, "exhibits.py", "map")

    @tool
    def draw_china_area(profile: str, source: str, boundaries: str, output: str) -> dict:
        """Make an internal China area-fill SVG from map.json or map-city.json and a matching complete national .geojson (16 MiB max). No automatic boundary downloads. Separate review required for publication."""
        if profile not in ("cn", "en"):
            raise ValueError("Choose cn or en.")
        src = local(root, source, (".json",))
        geo = local(root, boundaries, (".geojson",))
        result = write_result(root, output, src, "china_area.py", profile, ("--boundaries", str(geo)))
        result["publication_review_required"] = True
        return result

    @tool
    def draw_scatter(profile: str, source: str, output: str) -> dict:
        """Draw grouped numeric pairs from scatter JSON. Use cn/en and a new SVG path. Only request fit=ols in the source for an authorized descriptive pooled fit."""
        return exhibit(profile, source, output, "exhibits.py", "scatter")

    @tool
    def draw_heatmap(profile: str, source: str, output: str) -> dict:
        """Draw a supplied correlation matrix or signed rectangular grid from heatmap JSON. Use cn/en and a new SVG path."""
        return exhibit(profile, source, output, "exhibits.py", "heatmap")

    @tool
    def build_panel_table(profile: str, source: str, output: str) -> dict:
        """Build a native Word regression table with grouped headers, panels and explicit SE or t labels from a project JSON. Supply cn/en and a new DOCX path."""
        return exhibit(profile, source, output, "panel_table.py")

    @tool
    def draw_did_event(profile: str, source: str, output: str) -> dict:
        """Plot multi-period DID estimates and supplied bounds by event time. Supply the omitted period without bounds. Use cn/en, project JSON and a new SVG file."""
        return exhibit(profile, source, output, "econometrics.py", "did_event")

    @tool
    def draw_trend_sensitivity(profile: str, source: str, output: str) -> dict:
        """Compare the original interval with supplied relative-magnitude or smoothness sensitivity bounds. Does not run HonestDiD. Use cn/en, project JSON and a new SVG file."""
        return exhibit(profile, source, output, "econometrics.py", "trend_sensitivity")

    @tool
    def draw_placebo_density(profile: str, source: str, output: str) -> dict:
        """Plot a Gaussian KDE of supplied placebo draws with the observed estimate and explicit bandwidth. No p-value calculation. Use cn/en, project JSON and a new SVG file."""
        return exhibit(profile, source, output, "econometrics.py", "placebo_density")

    @tool
    def draw_synthetic_path(profile: str, source: str, output: str) -> dict:
        """Compare observed and synthetic paths with a supplied intervention date. No weight estimation. Use cn/en, project JSON and a new SVG file."""
        return exhibit(profile, source, output, "econometrics.py", "synthetic_path")

    @tool
    def draw_robustness_forest(profile: str, source: str, output: str) -> dict:
        """Compare estimates and supplied intervals across specifications, highlighting exactly one baseline. Use cn/en, project JSON and a new SVG file."""
        return exhibit(profile, source, output, "econometrics.py", "robustness_forest")

    @tool
    def draw_marginal_effects(profile: str, source: str, output: str) -> dict:
        """Plot marginal effects with supplied limits across a moderator or by group. Does not fit interactions. Use cn/en, project JSON and a new SVG file."""
        return exhibit(profile, source, output, "econometrics.py", "marginal_effects")

    @tool
    def draw_specification_curve(profile: str, source: str, output: str) -> dict:
        """Align supplied estimates and intervals with a specification-choice matrix, preserving IDs and ties. Use cn/en, project JSON and a new SVG file."""
        return exhibit(profile, source, output, "econometrics.py", "specification_curve")

    @tool
    def draw_event(source: str, output: str, base: str | None = None, columns: int = 1,
                   xlabel: str = "相对期", ylabel: str = "估计系数", categorical: bool = False,
                   connect: bool = False) -> dict:
        """Create a new SVG from a project CSV of periods, estimates and intervals. Set connect to join adjacent observed periods. A missing period breaks the line."""
        src = local(root, source, (".csv",))
        if columns not in (1, 2) or any(len(v) > 120 for v in (xlabel, ylabel, base or "")):
            raise ValueError("Use one or two columns with short axis labels.")
        opts = [f"--columns={columns}", f"--xlabel={xlabel}", f"--ylabel={ylabel}"]
        if base is not None:
            opts.append("--base=" + base)
        if categorical:
            opts.append("--categorical")
        if connect:
            opts.append("--connect")
        return write_result(root, output, src, "figures.py", "event", tuple(opts))

    @tool
    def draw_diagram(source: str, output: str) -> dict:
        """Render a mechanism, screening flow or mind map JSON tree to a new SVG file. Use routing=orthogonal for elbow connectors."""
        return write_result(root, output, local(root, source, (".json",)), "figures.py", "diagram")

    @tool
    def build_paper(source: str, output: str) -> dict:
        """Build a new DOCX with editable text and tables from a paper specification JSON."""
        spec = local(root, source, (".json",))
        validate_spec(spec)
        return write_result(root, output, spec, "journal.py", "build")

    @tool
    def check_paper(source: str, spec: str | None = None) -> dict:
        """Check a DOCX with journal.py, optionally against its JSON. Does not render pages."""
        doc = local(root, source, (".docx",))
        with zipfile.ZipFile(doc) as package:
            files = package.infolist()
            if (len(files) > 4096 or sum(f.file_size for f in files) > 160 * 1024 * 1024
                    or "word/document.xml" not in package.namelist()):
                raise ValueError("Invalid or oversized DOCX archive.")
        args = []
        if spec is not None:
            expected = local(root, spec, (".json",))
            validate_spec(expected)
            args = ["--spec", expected]
        with tempfile.TemporaryDirectory(prefix=".econ-", dir=root) as temp:
            report = invoke("journal.py", Path(temp), "check", doc, *args)
        return {"path": source, "compared_with": spec, "report": json.loads(report)}

    return server


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--workspace", required=True, type=Path)
    opt = parser.parse_args()
    root = opt.workspace.expanduser()
    if not root.is_absolute() or not root.is_dir():
        parser.error("--workspace must be an existing absolute path to a project directory.")
    root = root.resolve(strict=True)
    if root == root.parent or root == Path.home().resolve() or HERE.is_relative_to(root):
        parser.error("Choose a separate project directory, not a drive, home or skill directory.")
    make_server(root).run(transport="stdio")


if __name__ == "__main__":
    main()
