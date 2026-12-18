# 经济金融论文排版的本地 MCP 接口

适合多个编辑器共用同一套排版规则，或反复从不同结果表生成稿件。单次处理可以直接运行 Skill 的脚本。两种入口共用相同的制图、Word 和核对程序，不会自动下载或上传论文。散点图仅在输入明确指定 `fit=ols` 时计算一条描述性拟合线。

## 启动

使用包含官方 Python MCP SDK 的解释器。已测试 Python 3.13 与 mcp 2.2.0，代码也为 1.x 保留了 FastMCP 导入分支。文档功能需要 python-docx。若两个依赖分属不同环境，客户端启动前将环境变量 ECON_DOCUMENT_PYTHON 设为含 python-docx 的解释器绝对路径。解释器以隔离模式启动，请使用能在 -I 下导入相应包的环境。

选择只存本次任务材料的本地目录。客户端需启动下述进程，通过标准输入输出传递 MCP 消息。替换命令中的绝对路径，脚本目录和项目目录要分开。直接在终端运行时进程会等待协议输入。

```text
"/absolute/path/python" -I -B -X utf8 "/absolute/path/econ-finance-paper/scripts/server.py" --workspace "/absolute/path/project"
```

下例提供常见的 stdio 客户端配置片段。外层字段由客户端决定，仅在用户要求时修改配置。

```json
{
  "mcpServers": {
    "econ-finance-paper": {
      "command": "C:/tools/venv/Scripts/python.exe",
      "args": [
        "-I", "-B", "-X", "utf8",
        "C:/tools/econ-finance-paper/scripts/server.py",
        "--workspace", "D:/papers/current"
      ]
    }
  }
}
```

## 调用

先将要处理的源文件放入项目目录。可复制 assets 下的模拟示例进行试验。所有工具参数中的文件名均相对于项目目录，图片路径相对于 JSON 所在目录。调用前创建输出的父目录并选用未占用的文件名。

| 工具 | 最小示例参数 | 返回 |
|---|---|---|
| create_cn_paper | `{"folder":"国内示例"}` | 在工作区新建中文模拟示例及图源 |
| create_en_paper | `{"folder":"International"}` | Create an English sample, editable figures and Word file |
| journal_layout | `{"profile":"en","journal":"JFQA"}` | 分栏、字号、纸张尺寸、有效样本数与图表候选数量 |
| find_layout_examples | `{"profile":"cn","journal":"财经研究","feature":"event","limit":3}` | 原文链接、可得 DOI、物理页码、文件摘要 |
| visual_evidence | `{"profile":"cn","feature":"mechanism","limit":2}` | 图表候选统计、形态标签或定向原页核查，分母见下文 |
| draw_exhibit | `{"profile":"en","source":"International/forest.json","output":"estimates.svg"}` | 横向点区间、折线、分组柱、多面板 SVG |
| draw_map | `{"profile":"cn","source":"国内示例/map.json","output":"分布.svg"}` | 中国省级行政区中心点，34 个地区 |
| draw_map | `{"profile":"cn","source":"国内示例/map-city.json","output":"城市.svg"}` | 中国地级市中心点，293 个城市。见[官方底图与使用说明](../assets/china/README.md) |
| draw_china_area | `{"profile":"cn","source":"国内示例/map.json","boundaries":"maps/province.geojson","output":"省域.svg"}` | [省域和市域填色](../assets/china/areas.md)，另传本地全国 GeoJSON |
| draw_scatter | `{"profile":"en","source":"International/scatter.json","output":"points.svg"}` | 分组散点，示例显式开启全样本拟合 |
| draw_heatmap | `{"profile":"cn","source":"国内示例/heatmap.json","output":"相关.svg"}` | 相关矩阵或正负数值网格 |
| build_panel_table | `{"profile":"cn","source":"国内示例/table.json","output":"分组.docx"}` | 含跨列表头和多组结果的独立原生 Word 表 |
| find_evidence | `{"query":"Energy Policy","limit":5,"offset":0}` | 本地期刊索引内的匹配总数与条目，区分作者要求和单篇实例 |
| draw_did_event | `{"profile":"cn","source":"国内示例/did_event.json","output":"did_event.svg"}` | 多期 DID 事件研究 |
| draw_trend_sensitivity | `{"profile":"cn","source":"国内示例/trend_sensitivity.json","output":"trend_sensitivity.svg"}` | 平行趋势敏感性 |
| draw_placebo_density | `{"profile":"cn","source":"国内示例/placebo_density.json","output":"placebo_density.svg"}` | 安慰剂核密度 |
| draw_synthetic_path | `{"profile":"cn","source":"国内示例/synthetic_path.json","output":"synthetic_path.svg"}` | 合成控制拟合路径 |
| draw_robustness_forest | `{"profile":"cn","source":"国内示例/robustness_forest.json","output":"robustness_forest.svg"}` | 稳健性系数森林图 |
| draw_marginal_effects | `{"profile":"cn","source":"国内示例/marginal_effects.json","output":"marginal_effects.svg"}` | 异质性与边际效应 |
| draw_specification_curve | `{"profile":"cn","source":"国内示例/specification_curve.json","output":"specification_curve.svg"}` | 规格曲线 |
| draw_event | `{"source":"event.csv","output":"动态.svg","columns":2}` | 事件图路径、字节数和 SHA-256 |
| draw_diagram | `{"source":"mechanism.json","output":"机制.svg"}` | 可编辑 SVG，样本流程图和思维导图分别传 flow.json 和 mindmap.json |
| build_paper | `{"source":"paper.json","output":"文稿.docx"}` | 带原生表格的 Word 稿路径、字节数和 SHA-256 |
| check_paper | `{"source":"文稿.docx","spec":"paper.json"}` | 文档结构和表格核对，省略 spec 时只检查文档本身 |

find_evidence 可选 profile 参数，cn 查国内，en 查国际并以英文返回，all 查全库。新建示例只接收未占用的一级目录名，内容均为模拟数据。索引按字段内子串匹配，忽略大小写，每次 1 至 30 条。事件图还支持 base、xlabel、ylabel 和 categorical。图形输入格式见 [chart-usage.md](chart-usage.md)。输出 SVG 是独立的矢量源图。文稿引用的图片使用 PNG 或 JPEG。核对失败时请查阅工具返回的错误，包括 mismatches。通过核对不能代替 Word 或 PDF 的逐页目检，也不能证明实际数据、统计方法或引文准确。

## 计量图 / Econometrics

`create_cn_paper` 和 `create_en_paper` 各复制八份[计量图 JSON](../assets/econometrics/README.md)。七个新工具均接收 `profile`、`source` 和 `output`。输入上限 1 MiB。分组异质性将 `heterogeneity.json` 交给 `draw_marginal_effects`。原有 `draw_event` 继续支持 CSV。禁止用示例区间代填真实论文的标准误或置信带。

The seven econometric tools validate the expected chart kind, return a file path, byte count and SHA-256, and reject existing targets. Each project starter includes eight additional JSON files. Use `draw_marginal_effects` for both continuous and grouped results. The templates are separate exhibits and are not inserted automatically in the Word sample.

## 运行边界与自测

服务只接受 stdio，按固定工具执行，无远程监听端口。输入须为已有普通文件，不接受绝对路径、上级跳转、软链接、重解析点和硬链接。CSV 和 JSON 单个文件最多 8 MiB，图片 32 MiB，DOCX 64 MiB。每次辅助程序最长运行 90 秒。请在受信任的独立工作目录运行，不与会在处理期间替换目录或文件的进程共享。此接口没有操作系统级隔离能力。

在完成安装的 Skill 根目录执行下列命令。自测启动真实的 stdio 子进程，读取随包索引并在临时目录中处理模拟数据，覆盖二十三项工具。设定 ECON_TEST_MAPS 后可验证省市面图生成，未设置时该工具仅验证拒绝路径。其余测试涵盖图表生成、可编辑表格、改值后检出差异、路径越界和同名拒写。它不修改客户端配置。

```text
python -I -B -X utf8 scripts/smoke.py
```

## 如何核查已发表的版式

两个新工具仅查阅随包数据。必填 `profile` 取 `cn` 或 `en`。可按 `journal` 指定刊名，或按 `group` 选择 `economics`、`related`、`all`，并用 `year_from`、`year_to` 指定含端点的元数据年份。只接受规范化后的完整刊名或预设简称（如 `JFQA`）。未命中时返回 0，有近似刊名时提示并终止查询，即使只有一个近似刊名也不会自动替换。

`find_layout_examples` 支持 `body`（整篇）、`table`、`figure`、`three_rule`、`regression`、`event`、`mechanism`、`se`、`tstat`、`ci`、`note`。用 `query` 搜题名、编号、DOI 或 SHA-256。每次最多 15 条，可用 `offset` 翻页。除整篇外，返回候选物理页码，含资料库封面。命中后请回看原文。详见[中文统计](layout/report-cn.md)及[英文统计](layout/report-en.md)。

## 图表专项 / Visual evidence

The creation tools copy [chart inputs](../assets/exhibits/README.md) into the workspace. The English set has seven. The Chinese set has eight including map-city.json, plus the china-codes.json lookup. China drafts embed the complete official JPEG and require separate review before publication. Use `draw_exhibit` for forest, line, bars and panels. Use `draw_map`, `draw_scatter` and `draw_heatmap` for the matching JSON files (1 MiB each at most). They reject mismatched kinds. For heatmap examples in the literature, search `visual_evidence` with shape `matrix`. The chart examples use simulated observations. Remove the scatter example's `fit` field for points alone. The geographic map uses `map.json`. Planning maps use `outline.json` with `draw_diagram`, which also accepts `pathways.json`. Use `build_panel_table` for `table.json`. Use new output names. The grouped table is a separate editable DOCX. `draw_event` accepts `connect=true` for adjacent periods.

`visual_evidence` 使用 `profile=cn/en`，可选完整刊名或预设简称、`group=all/economics/related`、`limit=1…15`、从 0 开始的 `offset`。仅查询本地记录。按刊查不到时不要借用其他刊物。

- `figure`、`table` 查询图题和表题候选。仅 figure 可按 `shape` 过滤，取 line、interval、bar、scatter、diagram、map、matrix、mixed、other 或 unclear。筛选后 records 为符合条件的候选数。未定位时没有 box 字段。
- `event`、`mechanism`、`regression` 查询定向核查。records 是候选核查数，statistics.matched.n 依次为有效动态图、实际机制图、回归候选页见表的数量。返回项保留未命中的核查记录，需看 kind 或 interval_style。不要把首个候选的命中比例当成全刊采用率。
- `spot_figure`、`spot_table` 返回每刊一篇的原页抽查。pdf_page 按原始 PDF 计入资料库封面。Definitions and exclusions are in the [bilingual codebook](visual/methods.md).
