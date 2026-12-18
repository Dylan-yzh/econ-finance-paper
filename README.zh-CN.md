# 经济金融论文排版

[English](README.md) · [快速开始](#快速开始) · [版式统计](references/layout/report-cn.md) · [中文源文件](assets/profiles/cn/) · [英文源文件](assets/profiles/en/) · [图表专项](#图表专项与新模板) · [三端实测与 MCP 刷新](#三端实测与-mcp-刷新) · [MIT 许可](LICENSE)

用已有的研究结果生成可编辑的 Word 论文、三线回归表、原生公式和图表。可直接运行 Python 脚本，也可通过 [Skill 和 MCP](#skill-和-mcp) 使用。

两套样稿使用同一组模拟公司债数据。点击题名与摘要可阅读完整的 3 页样稿，点击表格或图可查看大图。

<table>
  <thead>
    <tr>
      <th width="50%" align="center"><a href="docs/previews/manuscript-cn.pdf">中文样稿 · PDF</a></th>
      <th width="50%" align="center"><a href="docs/previews/manuscript-en.pdf">English · PDF</a></th>
    </tr>
  </thead>
  <tbody>
    <tr>
      <td align="center">
        <a href="docs/previews/manuscript-cn.pdf"><img src="docs/previews/title-cn.png" alt="信息披露与公司债利差的中文样稿，含页眉、题名、摘要及关键词" width="100%"></a>
      </td>
      <td align="center">
        <a href="docs/previews/manuscript-en.pdf"><img src="docs/previews/title-en.png" alt="English manuscript on disclosure and corporate bond spreads, with abstract and keywords" width="100%"></a>
      </td>
    </tr>
    <tr>
      <td align="center">
        <strong>三线回归表</strong><br>
        <a href="docs/previews/table-cn.png"><img src="docs/previews/table-cn.png" alt="三线回归表列出两种规格、聚类标准误及 95% 置信区间。行业内比较的估计值为 −8 个基点。" width="100%"></a>
      </td>
      <td align="center">
        <strong>Regression table</strong><br>
        <a href="docs/previews/table-en.png"><img src="docs/previews/table-en.png" alt="Two specifications with clustered standard errors and 95% confidence intervals. The within-industry estimate is −8 basis points." width="100%"></a>
      </td>
    </tr>
    <tr>
      <td align="center">
        <strong>事件研究图</strong><br>
        <a href="assets/profiles/cn/event.png"><img src="assets/profiles/cn/event.png" alt="以 2022 年为参照的逐年利差变化。空心点为参照年，竖线为逐点 95% 置信区间。" width="100%"></a>
      </td>
      <td align="center">
        <strong>Event study</strong><br>
        <a href="assets/profiles/en/event.png"><img src="assets/profiles/en/event.png" alt="Annual spread differences relative to 2022. The open circle marks the reference year and bars show pointwise 95% intervals." width="100%"></a>
      </td>
    </tr>
    <tr>
      <td align="center">
        <strong>研究思维导图</strong><br>
        <a href="assets/profiles/cn/mindmap.png"><img src="assets/profiles/cn/mindmap.png" alt="以新增披露要求与公司债利差为中心，分为样本与口径、可检验预测、识别与推断。" width="100%"></a>
      </td>
      <td align="center">
        <strong>Mind map</strong><br>
        <a href="assets/profiles/en/mindmap.png"><img src="assets/profiles/en/mindmap.png" alt="Research questions grouped by sample and units, predictions, and identification." width="100%"></a>
      </td>
    </tr>
    <tr>
      <td align="center">
        <strong>理论机制图</strong><br>
        <a href="assets/profiles/cn/mechanism.png"><img src="assets/profiles/cn/mechanism.png" alt="信息透明度提高可能使利差收窄，合规支出增加可能使利差扩大。" width="100%"></a>
      </td>
      <td align="center">
        <strong>Mechanisms</strong><br>
        <a href="assets/profiles/en/mechanism.png"><img src="assets/profiles/en/mechanism.png" alt="The information channel could lower spreads and compliance costs could raise them." width="100%"></a>
      </td>
    </tr>
    <tr>
      <td align="center">
        <strong>样本筛选图</strong><br>
        <a href="assets/profiles/cn/flow.png"><img src="assets/profiles/cn/flow.png" alt="初始 240 家企业，剔除报价不全的 36 家和缺少基准收益率的 24 家，保留 180 家。" width="100%"></a>
      </td>
      <td align="center">
        <strong>Sample selection</strong><br>
        <a href="assets/profiles/en/flow.png"><img src="assets/profiles/en/flow.png" alt="The sample falls from 240 to 180 issuers after excluding 36 without complete quotes and 24 without benchmark yields." width="100%"></a>
      </td>
    </tr>
  </tbody>
</table>

思维导图供研究构思时单独使用。两份 PDF 均含公式、回归表、事件研究图、理论机制图和样本筛选图。

## 计量经济学制图

七个专用工具，八种图形。所有数值均为模拟数据，同一行的中英文版本使用相同输入。点击图片查看矢量原图，点击 JSON 获取可编辑图源。

[论文原图与设计依据](assets/econometrics/papers.md) · [输入格式与命令](assets/econometrics/README.md) · [MCP 调用](references/mcp-usage.md) · [三端实测 42/42 通过](#三端实测与-mcp-刷新)

<table>
  <tr><th width="50%">多期 DID 事件研究 · <a href="assets/econometrics/cn/did_event.json">JSON</a></th><th width="50%">Multi-period DID event study · <a href="assets/econometrics/en/did_event.json">JSON</a></th></tr>
  <tr><td><a href="assets/econometrics/cn/did_event.svg"><img src="assets/econometrics/cn/did_event.svg" width="100%" alt="多期 DID 事件研究"></a></td><td><a href="assets/econometrics/en/did_event.svg"><img src="assets/econometrics/en/did_event.svg" width="100%" alt="Multi-period DID event study"></a></td></tr>
  <tr><th width="50%">平行趋势敏感性 · <a href="assets/econometrics/cn/trend_sensitivity.json">JSON</a></th><th width="50%">Parallel trends sensitivity · <a href="assets/econometrics/en/trend_sensitivity.json">JSON</a></th></tr>
  <tr><td><a href="assets/econometrics/cn/trend_sensitivity.svg"><img src="assets/econometrics/cn/trend_sensitivity.svg" width="100%" alt="平行趋势敏感性"></a></td><td><a href="assets/econometrics/en/trend_sensitivity.svg"><img src="assets/econometrics/en/trend_sensitivity.svg" width="100%" alt="Parallel trends sensitivity"></a></td></tr>
  <tr><th width="50%">安慰剂核密度 · <a href="assets/econometrics/cn/placebo_density.json">JSON</a></th><th width="50%">Placebo density · <a href="assets/econometrics/en/placebo_density.json">JSON</a></th></tr>
  <tr><td><a href="assets/econometrics/cn/placebo_density.svg"><img src="assets/econometrics/cn/placebo_density.svg" width="100%" alt="安慰剂核密度"></a></td><td><a href="assets/econometrics/en/placebo_density.svg"><img src="assets/econometrics/en/placebo_density.svg" width="100%" alt="Placebo density"></a></td></tr>
  <tr><th width="50%">合成控制拟合路径 · <a href="assets/econometrics/cn/synthetic_path.json">JSON</a></th><th width="50%">Synthetic control paths · <a href="assets/econometrics/en/synthetic_path.json">JSON</a></th></tr>
  <tr><td><a href="assets/econometrics/cn/synthetic_path.svg"><img src="assets/econometrics/cn/synthetic_path.svg" width="100%" alt="合成控制拟合路径"></a></td><td><a href="assets/econometrics/en/synthetic_path.svg"><img src="assets/econometrics/en/synthetic_path.svg" width="100%" alt="Synthetic control paths"></a></td></tr>
  <tr><th width="50%">稳健性系数森林图 · <a href="assets/econometrics/cn/robustness_forest.json">JSON</a></th><th width="50%">Robustness forest plot · <a href="assets/econometrics/en/robustness_forest.json">JSON</a></th></tr>
  <tr><td><a href="assets/econometrics/cn/robustness_forest.svg"><img src="assets/econometrics/cn/robustness_forest.svg" width="100%" alt="稳健性系数森林图"></a></td><td><a href="assets/econometrics/en/robustness_forest.svg"><img src="assets/econometrics/en/robustness_forest.svg" width="100%" alt="Robustness forest plot"></a></td></tr>
  <tr><th width="50%">异质性与边际效应 · <a href="assets/econometrics/cn/marginal_effects.json">JSON</a></th><th width="50%">Heterogeneity and marginal effects · <a href="assets/econometrics/en/marginal_effects.json">JSON</a></th></tr>
  <tr><td><a href="assets/econometrics/cn/marginal_effects.svg"><img src="assets/econometrics/cn/marginal_effects.svg" width="100%" alt="异质性与边际效应"></a></td><td><a href="assets/econometrics/en/marginal_effects.svg"><img src="assets/econometrics/en/marginal_effects.svg" width="100%" alt="Heterogeneity and marginal effects"></a></td></tr>
  <tr><th width="50%">规格曲线 · <a href="assets/econometrics/cn/specification_curve.json">JSON</a></th><th width="50%">Specification curve · <a href="assets/econometrics/en/specification_curve.json">JSON</a></th></tr>
  <tr><td><a href="assets/econometrics/cn/specification_curve.svg"><img src="assets/econometrics/cn/specification_curve.svg" width="100%" alt="规格曲线"></a></td><td><a href="assets/econometrics/en/specification_curve.svg"><img src="assets/econometrics/en/specification_curve.svg" width="100%" alt="Specification curve"></a></td></tr>
  <tr><th width="50%">分组异质性 · <a href="assets/econometrics/cn/heterogeneity.json">JSON</a></th><th width="50%">Subgroup heterogeneity · <a href="assets/econometrics/en/heterogeneity.json">JSON</a></th></tr>
  <tr><td><a href="assets/econometrics/cn/heterogeneity.svg"><img src="assets/econometrics/cn/heterogeneity.svg" width="100%" alt="分组异质性"></a></td><td><a href="assets/econometrics/en/heterogeneity.svg"><img src="assets/econometrics/en/heterogeneity.svg" width="100%" alt="Subgroup heterogeneity"></a></td></tr>
</table>

输入须来自已核对的结果。工具不运行 DID、HonestDiD、合成控制或规格搜索。安慰剂图按给定带宽计算核密度。

## 图表专项与新模板

第二轮重新扫描全部 1,000 篇 PDF。2,940 个图题候选按缩略图外观编码，4,738 个表题候选按几何和像素测量。223 篇中另有 291 个不同页面接受 308 项定向核查。图题候选中 146 个无法可靠分类。100 个机制候选页中确认 84 个有机制图。统计按语言和期刊分别查询。

[中文统计](references/visual/report-cn.md) · [英文统计](references/visual/report-en.md) · [原页核查方法](references/visual/methods.md) · [制图选型](references/chart-usage.md)

下方均为模拟数据或假设路径。横向系数图保留给定的区间端点，折线分面共享刻度，Word 表中的组标题和单元格可以编辑。

<table>
  <tr><th width="50%">中文</th><th width="50%">English</th></tr>
  <tr><td><a href="assets/exhibits/cn/forest.svg"><img src="assets/exhibits/cn/forest.svg" width="100%" alt="横向点区间图"></a></td><td><a href="assets/exhibits/en/forest.svg"><img src="assets/exhibits/en/forest.svg" width="100%" alt="Forest plot"></a></td></tr>
  <tr><td><a href="assets/exhibits/cn/panels.svg"><img src="assets/exhibits/cn/panels.svg" width="100%" alt="同尺度多面板"></a></td><td><a href="assets/exhibits/en/panels.svg"><img src="assets/exhibits/en/panels.svg" width="100%" alt="Shared-scale panels"></a></td></tr>
  <tr><td><a href="assets/pathways/cn.svg"><img src="assets/pathways/cn.svg" width="100%" alt="直角机制路径"></a></td><td><a href="assets/pathways/en.svg"><img src="assets/pathways/en.svg" width="100%" alt="Mechanism paths"></a></td></tr>
  <tr><td><a href="assets/panel-tables/cn.png"><img src="assets/panel-tables/cn.png" width="100%" alt="分组表"></a></td><td><a href="assets/panel-tables/en.png"><img src="assets/panel-tables/en.png" width="100%" alt="Grouped table"></a></td></tr>
</table>

[图表源文件](assets/exhibits/README.md) · [Word 分组回归表](assets/panel-tables/README.md) · [研究思维导图](assets/pathways/map-cn.svg)

### 地图、散点图和热图

**[省域、市域分级设色](assets/china/areas.md)** 使用 `draw_china_area` 和本地全国 GeoJSON。支持 34 个省级行政区和 293 个地级市，保留南海诸岛与境界线，分别显示缺失值与样本外地区。下方展示行政中心点图采用的官方原图。

中文地图使用外交部发布、自然资源部监制的中国全图，保留国界和南海诸岛附图。按六位代码生成 [34 个省级行政区](assets/exhibits/cn/map.json)或 [293 个地级市](assets/exhibits/cn/map-city.json)的行政中心点图。图中展示的是未修改的官方原图，审图号 GS(2021)5448号。模拟数据叠加图仅供本地核对，公开前须另行送审。英文模板保留美国州级分级设色示例。

<table>
  <tr><th width="50%">中国地图 · <a href="assets/exhibits/cn/map.json">省级</a> · <a href="assets/exhibits/cn/map-city.json">地级市</a></th><th width="50%">Choropleth · <a href="assets/exhibits/en/map.json">JSON</a></th></tr>
  <tr><td><a href="assets/china/GS-2021-5448.jpg"><img src="assets/china/GS-2021-5448.jpg" width="100%" alt="中国地图 · GS(2021)5448号 · 自然资源部监制"></a></td><td><a href="assets/exhibits/en/map.svg"><img src="assets/exhibits/en/map.svg" width="100%" alt="Choropleth"></a></td></tr>
  <tr><th width="50%">分组散点图 · <a href="assets/exhibits/cn/scatter.json">JSON</a></th><th width="50%">Grouped scatter · <a href="assets/exhibits/en/scatter.json">JSON</a></th></tr>
  <tr><td><a href="assets/exhibits/cn/scatter.svg"><img src="assets/exhibits/cn/scatter.svg" width="100%" alt="分组散点图"></a></td><td><a href="assets/exhibits/en/scatter.svg"><img src="assets/exhibits/en/scatter.svg" width="100%" alt="Grouped scatter"></a></td></tr>
  <tr><th width="50%">相关矩阵热图 · <a href="assets/exhibits/cn/heatmap.json">JSON</a></th><th width="50%">Correlation heatmap · <a href="assets/exhibits/en/heatmap.json">JSON</a></th></tr>
  <tr><td><a href="assets/exhibits/cn/heatmap.svg"><img src="assets/exhibits/cn/heatmap.svg" width="100%" alt="相关矩阵热图"></a></td><td><a href="assets/exhibits/en/heatmap.svg"><img src="assets/exhibits/en/heatmap.svg" width="100%" alt="Correlation heatmap"></a></td></tr>
</table>

[输入格式、运行命令与区界来源](assets/exhibits/README.md) · [中国地图原件、使用条件及命令](assets/china/README.md) · [美国区界 Natural Earth](https://www.naturalearthdata.com/about/terms-of-use/)

## 1,000 篇已发表论文的版式统计

[中文逐刊报告](references/layout/report-cn.md) · [英文逐刊报告](references/layout/report-en.md) · [页码抽查](references/layout/audit.md) · [复算说明](research/README.md)

| 样本 | 期刊 | 论文 | 正文及附录等页数 | 以单栏为主 | 正文主字号中位数 |
| --- | ---: | ---: | ---: | ---: | ---: |
| [中文 · CSSCI](references/layout/journals-cn.csv) | 16 | 400 | 6,050 | 258/400 | 10.3 磅 |
| [英文 · ABDC](references/layout/journals-en.csv) | 35 | 600 | 15,878 | 506/600 | 10.0 磅 |

样本包含经济金融和相关管理、资源、地理等交叉领域。两种语言分开统计，每篇等权。只比较经济金融组时加 `--group economics`。刊印版式可供参考，投稿仍按具体期刊的现行要求。

```sh
python scripts/layout.py cn --journal 财经研究 --feature event --limit 3
python scripts/layout.py en --journal JFQA
```

使用 MCP 时可用 `journal_layout` 查单刊分布，用 `find_layout_examples` 定位图表候选页。请填完整刊名或预设简称，近似刊名只作提示。

查询离线读取[中文逐篇清单](references/layout/papers-cn.csv)和[英文逐篇清单](references/layout/papers-en.csv)。按编号、DOI 或题名检索可用 `--feature body --query`。命中页码含资料库封面，引用细节前请回看原页。仓库不分发来源论文全文。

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
4. 用 `check` 比对表格单元格、内嵌图片、图表标题及注释。Word 核对程序不估计回归，也不判断识别策略、引文和译文是否准确。不同电脑字体会影响分页，投稿前请逐页检查。

## 投稿指南与原页笔记

| 范围 | 期刊 | 指南 | 刊印观察条数 | 本地检索入口 |
| --- | ---: | ---: | ---: | --- |
| [国内中文](references/journals-cn.csv) | 10 | 7 | 11 | `docs/index-cn.html` |
| [国际英文](references/journals-en.csv) | 8 | 7 | 11 | `docs/index-en.html` |

另有一份独立的阅读索引，覆盖 18 种期刊，不能与上面的全文统计相加。22 条版式观察来自 12 种期刊的 18 篇论文（中文 8 篇、英文 10 篇），同一篇论文可有多条记录。另有 14 条指南记录，其中 6 种期刊只收录了指南。样例用于比较排版方法，不能据此推断各类版式的使用频率。

下载后可直接打开 HTML 离线筛选。原文链接需要联网，投稿前请核对目标期刊的最新要求。

## Skill 和 MCP

- 支持 Skill 的客户端可将完整仓库放在技能目录，保留文件夹名称 `econ-finance-paper`，入口为 [SKILL.md](SKILL.md)。只用命令行时无需注册服务。
- [本机 MCP 配置和二十三项工具](references/mcp-usage.md)提供期刊查询、两种模拟模板、制图、建稿与核对。客户端中的相对路径以服务器的 `--workspace` 为准。工作目录应与代码目录分开，选择专用项目文件夹。
- 服务通过标准输入输出运行，只处理本地文件。客户端可能将请求和结果交给模型提供方。敏感数据应遵守原始授权和所在机构的共享要求。

## 三端实测与 MCP 刷新

**42/42 次调用通过。** 在[实测版本 `3fff93c`](https://github.com/Dylan-yzh/econ-finance-paper/tree/3fff93ce1b55df5a34cdf221224de65f4164de8d/assets/econometrics) 上，三个客户端分别用中英文模拟数据调用了[七种计量制图工具](#计量经济学制图)。每张 SVG 均可解析，语言标记正确，SHA-256 与对应的发布版样图一致。边际效应使用连续变量示例，分组图未单独计入。测试范围为制图与文件输出，不含模型估计。

| 客户端 | 中文 | 英文 | 更新代码后，本次生效的刷新操作 |
| --- | ---: | ---: | --- |
| Codex | 7/7 | 7/7 | 在同一项目开启新会话，从新会话调用 MCP。旧会话可能保留旧工具列表。 |
| Claude Desktop（Cubiola 内的 Linux 版） | 7/7 | 7/7 | 在 Cubiola 内保存工作，完全退出 Claude（本次用 `Ctrl+Q`），重新打开并新建对话。仅刷新页面未生效。 |
| Antigravity Desktop | 7/7 | 7/7 | 打开 **Plugins → Installed → MCP Servers**，在 `econ-finance-paper` 右侧选择 **⋮ → Restart**。本次工具数从 9 增至 23。 |

**刷新后验证。** 实测版本完整注册 23 个工具。若客户端只显示部分工具，先查找 `draw_did_event` 和 `draw_specification_curve`。可以把下面这段发给客户端，验证能否实际出图。

> 只用 econ-finance-paper MCP。先调用 `create_cn_paper`，参数为 `{"folder":"Check-CN"}`。再调用 `draw_did_event`，参数为 `{"profile":"cn","source":"Check-CN/did_event.json","output":"check-cn.svg"}`。请返回输出路径、字节数和 SHA-256。

打开 `--workspace` 下的 `check-cn.svg`，与[中文样图](assets/econometrics/cn/did_event.svg)对照。重测时换用未占用的文件夹名和输出名，同步修改 `source`。

**仍看不到新工具？** 检查[客户端启动配置](references/mcp-usage.md)中的 Python 解释器和 `scripts/server.py` 绝对路径。若客户端用的是单独安装的副本，也要更新该副本。工具可见但找不到输入时，核对 `--workspace` 指向的目录，尤其注意 Cubiola 内的路径与宿主机路径可能不同。

## 版权与来源

Copyright (c) 2026 Dylan-yzh。原创代码、模板与文档采用 [MIT 许可](LICENSE)。索引中的论文、期刊指南、商标和第三方依赖各自适用原权利人的条件。仓库仅提供资料链接和排版观察，不含期刊原文、个人研究数据或本地客户端配置。
