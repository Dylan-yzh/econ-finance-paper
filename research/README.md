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
