# 经济金融图表 / Economics and finance exhibits

[中文图源](cn/) · [English sources](en/) · [事件研究与路径图 / Event studies and paths](../../references/chart-usage.md)

These editable SVGs use **simulated data**. The Chinese and English editions share numeric inputs. Choose the form by the comparison readers need to make. The renderer draws supplied values and intervals without estimating models, accumulating returns or testing differences.

所有示例均为模拟数据。先核对估计对象、区间、单位和参照期，再选择模板。两种语言的示例共用相同数值，标签单独编写。这里的样式是编辑选择，具体投稿以目标期刊的要求为准。

| 何时选用 / Question | 中文源文件与预览 | English source and preview |
| --- | --- | --- |
| 跨规格、分组估计与给定区间 / Compare estimates and intervals | [JSON](cn/forest.json) · [横向系数图](cn/forest.svg) | [JSON](en/forest.json) · [Forest plot](en/forest.svg) |
| 观察时间路径 / Trace cumulative abnormal returns | [JSON](cn/line.json) · [多序列折线图](cn/line.svg) | [JSON](en/line.json) · [Line chart](en/line.svg) |
| 比较行业或其他类别 / Compare categories at a common zero | [JSON](cn/bars.json) · [分组柱状图](cn/bars.svg) | [JSON](en/bars.json) · [Grouped bars](en/bars.svg) |
| 同尺度下比较两类对象 / Compare series on shared scales | [JSON](cn/panels.json) · [双面板折线图](cn/panels.svg) | [JSON](en/panels.json) · [Two panels](en/panels.svg) |

## 运行 / Run

From the repository root with Python 3.10+ and its standard library, choose a fresh output name. Edit a copy of the JSON first. The language argument controls built-in labels and SVG language metadata. Supply translated axis, group and legend text in the input.

```sh
python -I -B -X utf8 scripts/exhibits.py cn assets/exhibits/cn/forest.json -o example-cn.svg
python -I -B -X utf8 scripts/exhibits.py en assets/exhibits/en/panels.json -o example-en.svg
python -I -B -X utf8 assets/exhibits/verify.py
```

The final command checks all eight previews in memory. It also verifies interval endpoints, gaps, sign changes, positive bar baselines and rejected inputs. No files are overwritten.

## 输入约定 / Input

- **All charts** require `kind`, `title` and `xlabel`. Optional `note` and required `title` are stored as SVG description and title metadata. Add the visible figure title and note to the manuscript. Default `width_mm` is 160 (100–210). `palette` accepts `mono` or `duo`. Colors are paired with different line styles, marks or fill shades. Use concise, single-line labels and check for substituted fonts at publication width.
- **横向系数图 / `forest`** requires an `interval` heading and 1–18 `rows`. Each row supplies `label`, `estimate`, `lo` and `hi`. Keep rows of each optional `group` together. `digits` controls displayed decimal places (0–6, default 2). Points and limits retain their input coordinates, including asymmetric intervals. The reference is zero. Report the uncertainty method and confidence level in the caption. Comparing separate intervals does not test a between-group difference.
- **折线图 / `line`** uses 2–250 strictly increasing numeric `x` positions. Optional `reference` marks an in-range x position. Set `include_zero` to false for a nonzero level chart when justified. A JSON `null` breaks a line without interpolation. Explicitly include all missing dates as gaps. For a CAR chart, calculate returns upstream and identify the benchmark model, window and unit in the manuscript.
- **柱状图 / `bars`** uses 1–16 distinct category labels in `x`. Bars are grouped around a common zero. Do not replace missing observations with zeros. A missing or nonnumeric value is rejected. These bars describe observed levels or changes without uncertainty bars.
- **Series and panels** for both `line` and `bars` require `ylabel` and either `series` or `panels`. A series list has 1–4 objects, each with a `label` and a `values` array as long as `x`. Enter 2 or 4 panels as objects with a `label` and a `series` list. Panel series labels and order must match. Every panel shares the same x positions, y scale, units and legend. Split different units into separate exhibits.

## 出稿核对

1. 用同一单位画同一组系数。零参考线适合差值。比率的无效应值为 1，使用该模板前须明确转换尺度并同步改写标签。置信限直接取输入值。超出中心点的非对称区间按原值绘制。
2. 折线图中的 `null` 表示断点。如果某年整行省略，程序会直接连接相邻观测。切勿把缺失补零。累计异常收益图须说明市场基准与累计起点，政策动态系数请改用[事件图](../../references/chart-usage.md)。
3. 柱形图从零开始。需要区间时，优先选横向系数图。多面板图共用刻度和图例，单位不同的结果应分图展示。
4. SVG 可编辑。标题和注释放在 SVG 元数据内，正文要另配可见图题、注释和来源。按实际印刷宽度检查黑白区分、负号、图例和字体替换。标签过密时缩短文字、增大宽度或拆图。
