# Econ Finance Paper

[简体中文](README.zh-CN.md) · [Quick start](#build-your-first-manuscript) · [Layout data](references/layout/report-en.md) · [English files](assets/profiles/en/) · [中文源文件](assets/profiles/cn/) · [Visual evidence](#visual-evidence-and-new-templates) · [Client tests & MCP refresh](#client-tests-and-mcp-refresh) · [MIT license](LICENSE)

Build editable Word manuscripts, regression tables and figures for economics and finance. Use the Python scripts, the [editorial skill](SKILL.md) or a [local MCP server](#local-mcp-server).

Both editions use the same simulated bond data. Select a title to read the three-page PDF. Select any table or figure to enlarge it.

<table>
  <thead>
    <tr>
      <th width="50%" align="center"><a href="docs/previews/manuscript-en.pdf">English · PDF</a></th>
      <th width="50%" align="center"><a href="docs/previews/manuscript-cn.pdf">中文样稿 · PDF</a></th>
    </tr>
  </thead>
  <tbody>
    <tr>
      <td align="center">
        <a href="docs/previews/manuscript-en.pdf"><img src="docs/previews/title-en.png" alt="English manuscript on disclosure and corporate bond spreads, with abstract and keywords" width="100%"></a>
      </td>
      <td align="center">
        <a href="docs/previews/manuscript-cn.pdf"><img src="docs/previews/title-cn.png" alt="信息披露与公司债利差的中文样稿，含页眉、题名、摘要及关键词" width="100%"></a>
      </td>
    </tr>
    <tr>
      <td align="center">
        <strong>Regression table</strong><br>
        <a href="docs/previews/table-en.png"><img src="docs/previews/table-en.png" alt="Two specifications with clustered standard errors and 95% confidence intervals. The within-industry estimate is −8 basis points." width="100%"></a>
      </td>
      <td align="center">
        <strong>三线回归表</strong><br>
        <a href="docs/previews/table-cn.png"><img src="docs/previews/table-cn.png" alt="三线回归表列出两种规格、聚类标准误及 95% 置信区间。行业内比较的估计值为 −8 个基点。" width="100%"></a>
      </td>
    </tr>
    <tr>
      <td align="center">
        <strong>Event study</strong><br>
        <a href="assets/profiles/en/event.png"><img src="assets/profiles/en/event.png" alt="Annual spread differences relative to 2022. The open circle marks the reference year and bars show pointwise 95% intervals." width="100%"></a>
      </td>
      <td align="center">
        <strong>事件研究图</strong><br>
        <a href="assets/profiles/cn/event.png"><img src="assets/profiles/cn/event.png" alt="以 2022 年为参照的逐年利差变化。空心点为参照年，竖线为逐点 95% 置信区间。" width="100%"></a>
      </td>
    </tr>
    <tr>
      <td align="center">
        <strong>Mind map</strong><br>
        <a href="assets/profiles/en/mindmap.png"><img src="assets/profiles/en/mindmap.png" alt="Research questions grouped by sample and units, predictions, and identification." width="100%"></a>
      </td>
      <td align="center">
        <strong>研究思维导图</strong><br>
        <a href="assets/profiles/cn/mindmap.png"><img src="assets/profiles/cn/mindmap.png" alt="以新增披露要求与公司债利差为中心，分为样本与口径、可检验预测、识别与推断。" width="100%"></a>
      </td>
    </tr>
    <tr>
      <td align="center">
        <strong>Mechanisms</strong><br>
        <a href="assets/profiles/en/mechanism.png"><img src="assets/profiles/en/mechanism.png" alt="The information channel could lower spreads and compliance costs could raise them." width="100%"></a>
      </td>
      <td align="center">
        <strong>理论机制图</strong><br>
        <a href="assets/profiles/cn/mechanism.png"><img src="assets/profiles/cn/mechanism.png" alt="信息透明度提高可能使利差收窄，合规支出增加可能使利差扩大。" width="100%"></a>
      </td>
    </tr>
    <tr>
      <td align="center">
        <strong>Sample selection</strong><br>
        <a href="assets/profiles/en/flow.png"><img src="assets/profiles/en/flow.png" alt="The sample falls from 240 to 180 issuers after excluding 36 without complete quotes and 24 without benchmark yields." width="100%"></a>
      </td>
      <td align="center">
        <strong>样本筛选图</strong><br>
        <a href="assets/profiles/cn/flow.png"><img src="assets/profiles/cn/flow.png" alt="初始 240 家企业，剔除报价不全的 36 家和缺少基准收益率的 24 家，保留 180 家。" width="100%"></a>
      </td>
    </tr>
  </tbody>
</table>

The mind map is a separate planning aid. Each PDF includes the equation, regression table, event study, mechanism diagram and sample selection chart.

## Econometric figures

Seven tools, eight displays. Each pair uses the same simulated values. Select an image for the vector original or JSON for editable inputs.

[Published figures and design decisions](assets/econometrics/papers.md) · [Inputs and commands](assets/econometrics/README.md) · [MCP calls](references/mcp-usage.md) · [42/42 client calls passed](#client-tests-and-mcp-refresh)

<table>
  <tr><th width="50%">Multi-period DID event study · <a href="assets/econometrics/en/did_event.json">JSON</a></th><th width="50%">多期 DID 事件研究 · <a href="assets/econometrics/cn/did_event.json">JSON</a></th></tr>
  <tr><td><a href="assets/econometrics/en/did_event.svg"><img src="assets/econometrics/en/did_event.svg" width="100%" alt="Multi-period DID event study"></a></td><td><a href="assets/econometrics/cn/did_event.svg"><img src="assets/econometrics/cn/did_event.svg" width="100%" alt="多期 DID 事件研究"></a></td></tr>
  <tr><th width="50%">Parallel trends sensitivity · <a href="assets/econometrics/en/trend_sensitivity.json">JSON</a></th><th width="50%">平行趋势敏感性 · <a href="assets/econometrics/cn/trend_sensitivity.json">JSON</a></th></tr>
  <tr><td><a href="assets/econometrics/en/trend_sensitivity.svg"><img src="assets/econometrics/en/trend_sensitivity.svg" width="100%" alt="Parallel trends sensitivity"></a></td><td><a href="assets/econometrics/cn/trend_sensitivity.svg"><img src="assets/econometrics/cn/trend_sensitivity.svg" width="100%" alt="平行趋势敏感性"></a></td></tr>
  <tr><th width="50%">Placebo density · <a href="assets/econometrics/en/placebo_density.json">JSON</a></th><th width="50%">安慰剂核密度 · <a href="assets/econometrics/cn/placebo_density.json">JSON</a></th></tr>
  <tr><td><a href="assets/econometrics/en/placebo_density.svg"><img src="assets/econometrics/en/placebo_density.svg" width="100%" alt="Placebo density"></a></td><td><a href="assets/econometrics/cn/placebo_density.svg"><img src="assets/econometrics/cn/placebo_density.svg" width="100%" alt="安慰剂核密度"></a></td></tr>
  <tr><th width="50%">Synthetic control paths · <a href="assets/econometrics/en/synthetic_path.json">JSON</a></th><th width="50%">合成控制拟合路径 · <a href="assets/econometrics/cn/synthetic_path.json">JSON</a></th></tr>
  <tr><td><a href="assets/econometrics/en/synthetic_path.svg"><img src="assets/econometrics/en/synthetic_path.svg" width="100%" alt="Synthetic control paths"></a></td><td><a href="assets/econometrics/cn/synthetic_path.svg"><img src="assets/econometrics/cn/synthetic_path.svg" width="100%" alt="合成控制拟合路径"></a></td></tr>
  <tr><th width="50%">Robustness forest plot · <a href="assets/econometrics/en/robustness_forest.json">JSON</a></th><th width="50%">稳健性系数森林图 · <a href="assets/econometrics/cn/robustness_forest.json">JSON</a></th></tr>
  <tr><td><a href="assets/econometrics/en/robustness_forest.svg"><img src="assets/econometrics/en/robustness_forest.svg" width="100%" alt="Robustness forest plot"></a></td><td><a href="assets/econometrics/cn/robustness_forest.svg"><img src="assets/econometrics/cn/robustness_forest.svg" width="100%" alt="稳健性系数森林图"></a></td></tr>
  <tr><th width="50%">Heterogeneity and marginal effects · <a href="assets/econometrics/en/marginal_effects.json">JSON</a></th><th width="50%">异质性与边际效应 · <a href="assets/econometrics/cn/marginal_effects.json">JSON</a></th></tr>
  <tr><td><a href="assets/econometrics/en/marginal_effects.svg"><img src="assets/econometrics/en/marginal_effects.svg" width="100%" alt="Heterogeneity and marginal effects"></a></td><td><a href="assets/econometrics/cn/marginal_effects.svg"><img src="assets/econometrics/cn/marginal_effects.svg" width="100%" alt="异质性与边际效应"></a></td></tr>
  <tr><th width="50%">Specification curve · <a href="assets/econometrics/en/specification_curve.json">JSON</a></th><th width="50%">规格曲线 · <a href="assets/econometrics/cn/specification_curve.json">JSON</a></th></tr>
  <tr><td><a href="assets/econometrics/en/specification_curve.svg"><img src="assets/econometrics/en/specification_curve.svg" width="100%" alt="Specification curve"></a></td><td><a href="assets/econometrics/cn/specification_curve.svg"><img src="assets/econometrics/cn/specification_curve.svg" width="100%" alt="规格曲线"></a></td></tr>
  <tr><th width="50%">Subgroup heterogeneity · <a href="assets/econometrics/en/heterogeneity.json">JSON</a></th><th width="50%">分组异质性 · <a href="assets/econometrics/cn/heterogeneity.json">JSON</a></th></tr>
  <tr><td><a href="assets/econometrics/en/heterogeneity.svg"><img src="assets/econometrics/en/heterogeneity.svg" width="100%" alt="Subgroup heterogeneity"></a></td><td><a href="assets/econometrics/cn/heterogeneity.svg"><img src="assets/econometrics/cn/heterogeneity.svg" width="100%" alt="分组异质性"></a></td></tr>
</table>

Supply verified results. The tools do not fit DID or synthetic controls, run HonestDiD or search for specifications. The placebo chart computes a density with the supplied bandwidth.

## Visual evidence and new templates

The second pass rescanned all 1,000 PDFs. It covers 2,940 figure candidates coded from thumbnails and 4,738 table candidates measured using geometry and pixels. The targeted review comprised 308 checks on 291 distinct pages from 223 articles. We retained 146 unclear figure candidates. Of 100 first mechanism candidates, 84 showed a mechanism diagram. Query the two languages separately.

[English results](references/visual/report-en.md) · [中文统计](references/visual/report-cn.md) · [Coding and checks](references/visual/methods.md) · [Chart sources](assets/exhibits/README.md)

These examples use simulated data and hypothetical pathways. Forest plots preserve the supplied bounds. Panels share scales. The grouped Word table has editable cells and spanning headers.

<table>
  <tr><th width="50%">English</th><th width="50%">中文</th></tr>
  <tr><td><a href="assets/exhibits/en/forest.svg"><img src="assets/exhibits/en/forest.svg" width="100%" alt="Forest plot"></a></td><td><a href="assets/exhibits/cn/forest.svg"><img src="assets/exhibits/cn/forest.svg" width="100%" alt="横向点区间图"></a></td></tr>
  <tr><td><a href="assets/exhibits/en/panels.svg"><img src="assets/exhibits/en/panels.svg" width="100%" alt="Shared-scale panels"></a></td><td><a href="assets/exhibits/cn/panels.svg"><img src="assets/exhibits/cn/panels.svg" width="100%" alt="同尺度多面板"></a></td></tr>
  <tr><td><a href="assets/pathways/en.svg"><img src="assets/pathways/en.svg" width="100%" alt="Mechanism paths"></a></td><td><a href="assets/pathways/cn.svg"><img src="assets/pathways/cn.svg" width="100%" alt="直角机制路径"></a></td></tr>
  <tr><td><a href="assets/panel-tables/en.png"><img src="assets/panel-tables/en.png" width="100%" alt="Grouped table"></a></td><td><a href="assets/panel-tables/cn.png"><img src="assets/panel-tables/cn.png" width="100%" alt="分组表"></a></td></tr>
</table>

[Grouped Word tables](assets/panel-tables/README.md) · [Research outline](assets/pathways/map-en.svg) · [Connected event study](assets/pathways/event-en.svg)

### Maps, scatter plots and heatmaps

[Province and city area fills](assets/china/areas.md) use `draw_china_area` with your local national GeoJSON. Complete geometry, missing values and regions outside the sample remain separate. The original sheet below illustrates the independent point-map workflow.

The Chinese templates use the complete official China sheet, including national borders and the South China Sea inset. [34 provincial units](assets/exhibits/cn/map.json) and [293 prefecture-level cities](assets/exhibits/cn/map-city.json) are represented at administrative seats. The preview shows the original sheet, GS(2021)5448. Local data overlays require separate review before publication. The English template retains the US choropleth. Numerical examples are simulated.

<table>
  <tr><th width="50%">Choropleth · <a href="assets/exhibits/en/map.json">JSON</a></th><th width="50%">中国地图 · <a href="assets/exhibits/cn/map.json">省级</a> · <a href="assets/exhibits/cn/map-city.json">地级市</a></th></tr>
  <tr><td><a href="assets/exhibits/en/map.svg"><img src="assets/exhibits/en/map.svg" width="100%" alt="Choropleth"></a></td><td><a href="assets/china/GS-2021-5448.jpg"><img src="assets/china/GS-2021-5448.jpg" width="100%" alt="中国地图 · GS(2021)5448号 · 自然资源部监制"></a></td></tr>
  <tr><th width="50%">Grouped scatter · <a href="assets/exhibits/en/scatter.json">JSON</a></th><th width="50%">分组散点图 · <a href="assets/exhibits/cn/scatter.json">JSON</a></th></tr>
  <tr><td><a href="assets/exhibits/en/scatter.svg"><img src="assets/exhibits/en/scatter.svg" width="100%" alt="Grouped scatter"></a></td><td><a href="assets/exhibits/cn/scatter.svg"><img src="assets/exhibits/cn/scatter.svg" width="100%" alt="分组散点图"></a></td></tr>
  <tr><th width="50%">Correlation heatmap · <a href="assets/exhibits/en/heatmap.json">JSON</a></th><th width="50%">相关矩阵热图 · <a href="assets/exhibits/cn/heatmap.json">JSON</a></th></tr>
  <tr><td><a href="assets/exhibits/en/heatmap.svg"><img src="assets/exhibits/en/heatmap.svg" width="100%" alt="Correlation heatmap"></a></td><td><a href="assets/exhibits/cn/heatmap.svg"><img src="assets/exhibits/cn/heatmap.svg" width="100%" alt="相关矩阵热图"></a></td></tr>
</table>

[Inputs, commands and boundary source](assets/exhibits/README.md) · [China sheet, terms and instructions](assets/china/README.md) · [US boundaries from Natural Earth](https://www.naturalearthdata.com/about/terms-of-use/)

## Layouts in 1,000 published papers

[English results](references/layout/report-en.md) · [中文统计](references/layout/report-cn.md) · [Page checks](references/layout/audit.md) · [Reproduce](research/README.md)

| Sample | Journals | Papers | Article pages | Mostly one column | Median body size |
| --- | ---: | ---: | ---: | ---: | ---: |
| [English · ABDC](references/layout/journals-en.csv) | 35 | 600 | 15,878 | 506/600 | 10.0 pt |
| [Chinese · CSSCI](references/layout/journals-cn.csv) | 16 | 400 | 6,050 | 258/400 | 10.3 pt |

These are measurements of accessible published PDFs. The sample includes related management and applied fields. Select `--group economics` to restrict the comparison. Each paper has the same weight within its language. Use the target journal's current instructions for submissions.

```sh
python scripts/layout.py en --journal JFQA
python scripts/layout.py cn --journal 财经研究 --feature event --limit 3
```

Use a full journal title or a supported alias. Partial matches return suggestions only, even when just one title looks similar.

The queries use the packaged [English](references/layout/papers-en.csv) and [Chinese](references/layout/papers-cn.csv) indexes offline. Match an article by ID, DOI or title with `--feature body --query`. Page numbers include repository covers. Check the linked page before citing a feature. PDF files are not redistributed.

## Build your first manuscript

Use Python 3.10 or later. The package versions in this release were tested with Python 3.13. Run these commands in a fresh checkout.

```sh
git clone https://github.com/Dylan-yzh/econ-finance-paper.git
cd econ-finance-paper
python -m venv .venv
```

Activate the environment with `source .venv/bin/activate` on macOS or Linux, or `.\.venv\Scripts\Activate.ps1` in PowerShell. Alternatively, replace `python` below with the full path to the environment's interpreter.

```sh
python -m pip install -r requirements.txt
python scripts/journal.py build assets/profiles/en/paper.json -o english.docx
python scripts/journal.py build assets/profiles/cn/paper.json -o chinese.docx
python scripts/journal.py check english.docx --spec assets/profiles/en/paper.json
python -I -B -X utf8 scripts/smoke.py
```

Choose a fresh output name on each run. Both editions use the same simulated issuer panel and estimates. The examples include a native Word table and equation, three embedded figures and a separate mind map. Local fonts and layout engines can change line breaks. Inspect the rendered file before submission.

## Work with your own results

1. Copy an entire [example folder](assets/profiles/) into a separate project directory. Keep the relative paths to its images intact.
2. Replace the text, references and displayed values in `paper.json`. Use strings for cells so that signs, trailing zeros and confidence intervals survive unchanged. Keep a record of each estimate's units, sample, clustering and reference period.
3. Edit the chart inputs, then regenerate the SVGs. Export the revised figures as PNGs at their final print size before rebuilding the Word manuscript. The builder embeds raster images and does not recalculate tables or infer estimates from a plot.
4. Run `check` with `--spec`. It compares table cells, embedded image bytes, captions and notes. It does not validate statistical identification, body text, citations or pagination.

The plotting script uses the standard library. For example, from the repository root run

```sh
python scripts/figures.py event assets/profiles/en/event.csv --base=-1 --xlabel "Years relative to adoption" --ylabel "Spread change (bp)" -o event.svg
python scripts/figures.py diagram assets/profiles/en/mechanism.json -o mechanism.svg
```

The [English style notes](assets/profiles/en/style.md) distinguish an author's submission requirements from choices observed in print. Browse the [international index](references/journals-en.csv) or [Chinese index](references/journals-cn.csv). For searchable offline copies, open `docs/index-en.html` or `docs/index-cn.html` locally. This separate reading list covers 18 journals. Do not add these entries to the measured corpus. It contains 14 guide entries and 22 layout observations from 18 distinct articles across 12 journals. Six journals are represented by guidance alone. These examples illustrate editorial choices. They do not measure how often journals use each format. Check the current guidelines before submitting.

## Local MCP server

Create a separate, trusted directory for the manuscripts. Replace all three absolute paths in this example with your virtual environment's interpreter, the server script and the project directory. Use the corresponding format in your client.

```json
{
  "mcpServers": {
    "econ-finance-paper": {
      "command": "/path/to/econ-finance-paper/.venv/bin/python",
      "args": ["-I", "-B", "-X", "utf8", "/path/to/econ-finance-paper/scripts/server.py", "--workspace", "/path/to/manuscripts"]
    }
  }
}
```

The server uses stdio. Its file arguments are relative to the configured workspace, which may differ from the editor's open project. Only use it with files you trust. These path checks do not provide OS-level isolation. The server does not need a network connection. Your client may send tool arguments and responses to a model provider.

| Tool | Example input |
| --- | --- |
| `create_en_paper` | `{"folder":"Example-EN"}` |
| `create_cn_paper` | `{"folder":"Example-CN"}` |
| `journal_layout` | `{"profile":"en","journal":"JFQA"}` |
| `find_layout_examples` | `{"profile":"cn","journal":"财经研究","feature":"event","limit":3}` |
| `visual_evidence` | `{"profile":"en","feature":"figure","shape":"interval","limit":3}` |
| `draw_exhibit` | `{"profile":"en","source":"Example-EN/forest.json","output":"estimates.svg"}` |
| `draw_map` | `{"profile":"en","source":"Example-EN/map.json","output":"map.svg"}` |
| `draw_map` | `{"profile":"cn","source":"Example-CN/map-city.json","output":"cities.svg"}` |
| `draw_china_area` | `{"profile":"cn","source":"Example-CN/map-city.json","boundaries":"maps/city.geojson","output":"city-areas.svg"}` |
| `draw_scatter` | `{"profile":"en","source":"Example-EN/scatter.json","output":"scatter.svg"}` |
| `draw_heatmap` | `{"profile":"en","source":"Example-EN/heatmap.json","output":"heatmap.svg"}` |
| `build_panel_table` | `{"profile":"en","source":"Example-EN/table.json","output":"grouped.docx"}` |
| `find_evidence` | `{"profile":"en","query":"Energy Policy","limit":3}` |
| `draw_did_event` | `{"profile":"en","source":"Example-EN/did_event.json","output":"did_event.svg"}` |
| `draw_trend_sensitivity` | `{"profile":"en","source":"Example-EN/trend_sensitivity.json","output":"trend_sensitivity.svg"}` |
| `draw_placebo_density` | `{"profile":"en","source":"Example-EN/placebo_density.json","output":"placebo_density.svg"}` |
| `draw_synthetic_path` | `{"profile":"en","source":"Example-EN/synthetic_path.json","output":"synthetic_path.svg"}` |
| `draw_robustness_forest` | `{"profile":"en","source":"Example-EN/robustness_forest.json","output":"robustness_forest.svg"}` |
| `draw_marginal_effects` | `{"profile":"en","source":"Example-EN/marginal_effects.json","output":"marginal_effects.svg"}` |
| `draw_specification_curve` | `{"profile":"en","source":"Example-EN/specification_curve.json","output":"specification_curve.svg"}` |
| `draw_event` | `{"source":"Example-EN/event.csv","output":"event.svg","xlabel":"Year","ylabel":"Spread change (bp)"}` |
| `draw_diagram` | `{"source":"Example-EN/flow.json","output":"flow.svg"}` |
| `build_paper` | `{"source":"Example-EN/paper.json","output":"draft.docx"}` |
| `check_paper` | `{"source":"draft.docx","spec":"Example-EN/paper.json"}` |

Both creation tools write synthetic examples. They do not translate or estimate a user's paper. Set `ECON_TEST_MAPS` to the local boundaries directory for both area renders. The smoke test checks all 23 tools in a temporary directory, including refusal to overwrite existing files and detection of altered table entries.

## Client tests and MCP refresh

**42/42 calls passed.** Each client ran the [seven econometric tools](#econometric-figures) with simulated Chinese and English inputs at [commit `3fff93c`](https://github.com/Dylan-yzh/econ-finance-paper/tree/3fff93ce1b55df5a34cdf221224de65f4164de8d/assets/econometrics). Each SVG parsed successfully, had the expected language tag and matched the SHA-256 of its published example. The marginal effects test used the continuous example. The grouped view was not counted separately. These checks cover rendering and file output only.

| Client | Chinese | English | What refreshed the tool list after the update |
| --- | ---: | ---: | --- |
| Codex | 7/7 | 7/7 | Start a new conversation in the same project and call MCP there. An existing conversation may retain the old list. |
| Claude Desktop (Linux inside Cubiola) | 7/7 | 7/7 | Save your work, quit Claude completely inside Cubiola (`Ctrl+Q` in this test), reopen it and start a new chat. Reloading the page alone did not work. |
| Antigravity Desktop | 7/7 | 7/7 | Open **Plugins → Installed → MCP Servers**. Next to `econ-finance-paper`, choose **⋮ → Restart**. The count rose from 9 to 23. |

**Verify the refresh.** The tested revision registers 23 tools. If your client filters the list, look for `draw_did_event` and `draw_specification_curve`. Try this prompt to check that the client can render a figure.

> Use only the econ-finance-paper MCP server. Call `create_en_paper` with `{"folder":"Check-EN"}`. Then call `draw_did_event` with `{"profile":"en","source":"Check-EN/did_event.json","output":"check-en.svg"}`. Return the output path, byte count and SHA-256.

Open `check-en.svg` under `--workspace` and compare it with the [English example](assets/econometrics/en/did_event.svg). For another run, choose a fresh folder and output name and update `source` accordingly.

**Still missing tools?** Check the Python interpreter and absolute `scripts/server.py` path in the [client configuration](#local-mcp-server). If the client runs a separate installed copy, update that copy too. If a tool appears but cannot find its input, check the directory passed to `--workspace`. Paths inside Cubiola can differ from host paths.

## License and sources

Copyright (c) 2026 Dylan-yzh. Original code, templates and documentation are available under the [MIT License](LICENSE). Referenced journal articles, guidelines, trademarks and external dependencies remain subject to their respective owners' rights and licenses. The repository includes source links and original observations, without publisher PDFs or proprietary research datasets.
