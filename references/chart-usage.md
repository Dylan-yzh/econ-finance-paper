# 白底矢量图

Python 3.10+ 标准库即可运行。以下从技能根目录调用，输入均为模拟示例。输出指定新的 .svg 文件。

    python scripts/figures.py event assets/event.csv --columns 2 --xlabel 相对期 --ylabel 系数 -o event.svg
    python scripts/figures.py diagram assets/mechanism.json -o mechanism.svg
    python scripts/figures.py diagram assets/flow.json -o flow.svg
    python scripts/figures.py diagram assets/mindmap.json -o mindmap.svg

事件图输入为 UTF-8 CSV，列 period,estimate,lo,hi，选填 panel、kind。估计行给实际系数和区间端点，不假设对称。kind 为 base 的行是归一化参照期，估计为零或空，两个端点均留空。missing 行所有数值留空，不能补零。--base 可指定数据中已列出的基期。--categorical 以输入顺序等距处理非数值时期。--columns 取 1 或 2。图注交代时间频率、区间类型、参照期含义、聚类和样本。不得把 95% 逐点区间标成同时置信带。

机制图和流程图按 JSON 树输入。direction 为 LR 或 TB，root 对象中提供 label，children 为子节点数组，可在子节点以 style 为 dashed 标出另一种路径。outcome 为可选的汇合结果节点。参考三个 JSON 样例的实际写法。标签以换行划分语义，保持简短。树适合层次分支，复杂交叉边、反馈环需要另绘，不能用分支替代因果逻辑。

从末端分支连接到共同结果时，连线沿用该分支末端的线型和箭头设置。若在 outcome 中指定 style 或 arrow，对应设置对所有汇入线生效。

宽度用 --width-mm 调整。渲染后按成稿宽度检查标签遮挡、符号缺失、图内外单位及灰度效果。需要 Word 嵌图时可用本地 SVG 渲染器生成 300 至 600 dpi PNG 并同时交付矢量源。

## 计量结果 / Econometric estimates

[七类计量图](../assets/econometrics/README.md)支持多期 DID、平行趋势敏感性、安慰剂密度、合成控制路径、稳健性森林图、边际效应与分组异质性、规格曲线。先核对[原刊图号与模板差别](../assets/econometrics/papers.md)。Use the supplied estimand, units, reference, interval type and support. Keep the same rank across the estimate and design panels.

## 按证据选图 / Choose an exhibit

先查[中文原页记录](visual/report-cn.md)或[英文原页记录](visual/report-en.md)，再确认目标刊和研究目的。原页观察与本工具的模拟示例分开使用。

| 比较对象 / Question | 输入与实现 / Inputs and output |
| --- | --- |
| 跨规格比较 / Comparable estimates | [横向点区间图](../assets/exhibits/cn/forest.json)直接使用点估计与上下端点，零线适合差值。Comparisons across subgroups still need a formal difference test. |
| 多序列或多面板 / Shared axes | [折线与柱图](../assets/exhibits/README.md)支持 2 或 4 个同尺度面板。Use separate axes for different units. Supply null for gaps. |
| 年度动态 / Event study | `draw_event` 默认不连线。可选 `connect=true` 或 CLI `--connect`。Only consecutive numeric periods one unit apart or adjacent categorical positions can connect. Explicit missing rows break the path. Normalized bases keep a hollow marker and no interval. |
| 理论机制 / Proposed channels | [中文](../assets/pathways/cn.json) · [English](../assets/pathways/en.json)。`routing="orthogonal"` 选择直角连接，`direct` 保留原样。Explain solid and dashed branches. Do not imply tested mediation. |
| 思维导图 / Research outline | [中文](../assets/pathways/map-cn.json) · [English](../assets/pathways/map-en.json)。无箭头并列节点。Keep the planning map separate from the causal argument. Inspect high-degree branching and redraw if edges overlap. |
| 跨列表头与多组回归 / Panel tables | [Word 分组表](../assets/panel-tables/README.md)独立生成可编辑表格。Specify the actual statistic and cluster unit. Copy the table into the manuscript and recheck the page break. |

```sh
python scripts/figures.py event assets/profiles/cn/event.csv --connect --xlabel 相对年份 --ylabel 利差变化（基点） -o connected.svg
python scripts/figures.py diagram assets/pathways/map-en.json -o outline.svg
python scripts/exhibits.py en assets/exhibits/en/forest.json -o estimates.svg
python scripts/panel_table.py cn assets/panel-tables/cn.json -o grouped.docx
```

[省域、市域填色](../assets/china/areas.md)用 `draw_china_area` 读取配套全国 GeoJSON，保留全部境界线。另有[中国地图](../assets/china/README.md)按省级或地级市行政中心绘制专题点。中国地图与通用分级设色地图均用 `draw_map`，分组散点图用 `draw_scatter`，热图用 `draw_heatmap`。参见[中英文图源、运行命令与边界数据来源](../assets/exhibits/README.md)。地图按 ID 核对地区，散点图在确认需要时才加拟合线，热图保留负号与缺失。跨图比较须固定分档或色标范围。

For the bilingual [map, scatter and heatmap examples](../assets/exhibits/README.md), supply your own region IDs, paired observations or matrix. The literature index calls the heatmap family `matrix`. Use `heatmap` in the rendering JSON. The map generator draws geographic regions. Use the planning template above for a mind map.
