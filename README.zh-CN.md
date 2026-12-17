# 经济金融论文排版

[English](README.md) · [国内中文模板](assets/profiles/cn/) · [国际英文模板](assets/profiles/en/) · [MIT 许可](LICENSE)

用现有结果制作可编辑的 Word 论文、三线回归表、原生公式、事件研究图和理论机制图。两套模板共用一组模拟的公司债数据，便于直接比较统计口径、章节结构和图表标注。

![公司债利差的两条可能影响路径，使用模拟示例](assets/profiles/cn/mechanism.png)

## 快速开始

使用 Python 3.10 或更高版本。发布前测试环境为 Python 3.13。在新目录执行以下命令。

```sh
git clone https://github.com/Dylan-yzh/econ-finance-paper.git
cd econ-finance-paper
python -m venv .venv
```

在 Windows PowerShell 中运行 `.\.venv\Scripts\Activate.ps1`，在 macOS 或 Linux 中运行 `source .venv/bin/activate`。也可以直接用虚拟环境中的解释器绝对路径替换下方的 `python`。

```sh
python -m pip install -r requirements.txt
python scripts/journal.py build assets/profiles/cn/paper.json -o chinese.docx
python scripts/journal.py build assets/profiles/en/paper.json -o english.docx
python scripts/journal.py check chinese.docx --spec assets/profiles/cn/paper.json
python -I -B -X utf8 scripts/smoke.py
```

每次构建都使用新文件名。样稿包含可编辑表格和公式、三幅正文插图及独立思维导图。正文用图附 PNG 和 SVG 源文件。所有示例数值均为模拟值，不可作为实证证据。

## 用自己的数据排版

1. 将 [中文示例目录](assets/profiles/cn/) 或 [英文示例目录](assets/profiles/en/) 整体复制到独立项目中。按目标期刊要求确定盲审、版心、引文和图表格式。
2. 在 `paper.json` 填入正文、表格和注释。表格单元格使用显示字符串，保留负号、尾零、区间和单位。详见 [Word 输入与核对](references/word.md)。
3. 将实际系数、区间和参照期填入事件图 CSV，修改机制图、样本筛选图、思维导图的 JSON。按 [制图说明](references/chart-usage.md) 输出 SVG，重新导出正文要用的 PNG 后再生成 Word。改动 CSV 不会自动更新表格或嵌图。
4. 用 `check` 比对表格单元格、内嵌图片、图表标题及注释。程序不估计回归，也不判断识别策略、引文和译文是否准确。不同电脑字体会影响分页，投稿前请逐页检查。

![模拟事件研究，空心点表示参照期，竖线为逐点区间](assets/profiles/cn/event.png)

## 期刊索引

| 范围 | 期刊 | 指南 | 刊印实例 | 本地检索入口 |
| --- | ---: | ---: | ---: | --- |
| [国内中文](references/journals-cn.csv) | 10 | 7 | 11 | `docs/index-cn.html` |
| [国际英文](references/journals-en.csv) | 8 | 7 | 11 | `docs/index-en.html` |

下载后直接打开 HTML 即可离线筛选。原文链接需要联网。单篇刊例只反映该文的处理方式，历史指南可能已经更新。请以目标刊当前要求为准。

## Skill 和 MCP

- 支持 Skill 的客户端可将完整仓库放在技能目录，保留文件夹名称 `econ-finance-paper`，入口为 [SKILL.md](SKILL.md)。只用命令行时无需注册服务。
- [本机 MCP 配置和七项工具](references/mcp-usage.md)提供期刊查询、两种模拟模板、制图、建稿与核对。客户端中的相对路径以服务器的 `--workspace` 为准。工作目录应与代码目录分开，选择专用项目文件夹。
- 服务通过标准输入输出运行，只处理本地文件。客户端可能将请求和结果交给模型提供方。敏感数据应遵守原始授权和所在机构的共享要求。

## 版权与来源

Copyright (c) 2026 Dylan-yzh。原创代码、模板与文档采用 [MIT 许可](LICENSE)。索引中的论文、期刊指南、商标和第三方依赖各自适用原权利人的条件。仓库仅提供资料链接和排版观察，不含期刊原文、个人研究数据或本地客户端配置。
