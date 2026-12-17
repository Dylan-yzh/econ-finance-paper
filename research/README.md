# Reproduce the layout statistics

[中文统计口径](../references/layout/methods-cn.md) · [English methods](../references/layout/methods-en.md)

From the repository root, check both language indexes, paper IDs, duplicate keys, locator ranges, journal CSVs and summary JSONs. Only Python 3.10 or later is needed for this step.

```sh
python -I -B -X utf8 research/reproduce.py
python -I -B -X utf8 scripts/layout.py cn --journal 财经研究
python -I -B -X utf8 scripts/layout.py en --journal JFQA --feature table --limit 2
```

To regenerate the four aggregates deliberately, add `--write`. This option replaces those four generated files only. It does not change the article indexes or Markdown reports.

## Verify the source measurements

PDF processing is separate from the Skill and MCP server. Use a dedicated virtual environment with Python 3.13 and [PyMuPDF](https://pymupdf.readthedocs.io/) for this optional step. Check its separate license for your use. No third-party PDF files or PDF libraries are bundled.

```sh
python -m pip install -r research/requirements.txt
python -I -B -X utf8 research/layout_pdf.py "/path/to/paper.pdf" --lang zh
python -I -B -X utf8 research/layout_pdf.py "/path/to/english.pdf" --lang en --skip 1
python -I -B -X utf8 research/reproduce.py --corpus "/path/to/local/pdfs" --jobs 4
```

Use `--skip 1` only for a PDF with a repository cover. The optional full check looks up each original PDF by SHA-256 under the specified folder, remeasures it and compares every published measurement. It fails if a file is missing, changed or produces a different measurement. File names are immaterial. It does not fetch missing files, open links or transmit text.

Source pages can move or replace a file. The two paper CSVs are the frozen selection, not a complete inventory of accessible articles. Reproduction starts with those rows. The initial search and subject screening are not reconstructed by the script.

## 中文说明

默认命令只读校验两套 CSV 和整刊汇总。只查询统计无需安装 PDF 解析器。重测全文时需要自行持有与清单哈希完全一致的合法副本。文件名不限，按内容校验。单篇中文提取参数用 `--lang zh`，查询中文统计则用 `cn`。包含资料库封面的论文按表中 `cover_pages` 跳过封面，返回的页码仍以整个 PDF 为准。脚本不联网，不保存原文内容。

## Verify the visual evidence / 图表专项复核

Run the lightweight checks first. The journal rollups are computed from the candidate and visual coding files. The verifier also checks the page selection for the targeted review. Add `--write` to replace only the two visual summaries and two visual journal CSVs.

```sh
python -I -B -X utf8 research/verify_visual.py
python -I -B -X utf8 scripts/visual_evidence.py cn mechanism --limit 2
python -I -B -X utf8 scripts/visual_evidence.py en figure --shape interval --journal JFQA
```

Optional PDF verification runs independently of the MCP environment. Use a separate Python 3.13 environment. The following commands need exact local copies, use CPU and make no network calls after installing the dependencies. They reproduce the object CSVs only. Visual annotations are separate, fixed observations. The comparison checks text-normalized CSV content. To write new measurements instead, add `--output` with a new directory name.

```sh
python -m pip install -r research/visual-requirements.txt
python -I -B -X utf8 research/visual_scan.py "/path/to/local/pdfs" --jobs 4
```

查看[分类与测量方法](../references/visual/methods.md)。轻量校验复算分组统计、检查原页抽取和编号。PDF 重测会逐篇扫描、渲染候选页、核对像素和几何指标。缩略图判断和定向原页判断为固定输入，无法仅由几何测量复原。
