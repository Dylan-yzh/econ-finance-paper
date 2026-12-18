# 经济金融图表 / Economics and finance exhibits

[中文图源](cn/) · [English sources](en/) · [事件研究与路径图 / Event studies and paths](../../references/chart-usage.md)

These editable SVGs use **simulated data**. The editions share numeric inputs except for the regional maps. Choose the form by the comparison readers need to make. The renderer draws supplied values and intervals without accumulating returns or testing differences. A scatter plot can optionally fit a single descriptive line.

所有示例均为模拟数据。先核对估计对象、区间、单位和参照期，再选择模板。除地图外，两种语言的示例共用相同数值，标签单独编写。这里的样式是编辑选择，具体投稿以目标期刊的要求为准。

| 何时选用 / Question | 中文源文件与预览 | English source and preview |
| --- | --- | --- |
| 跨规格、分组估计与给定区间 / Compare estimates and intervals | [JSON](cn/forest.json) · [横向系数图](cn/forest.svg) | [JSON](en/forest.json) · [Forest plot](en/forest.svg) |
| 观察时间路径 / Trace cumulative abnormal returns | [JSON](cn/line.json) · [多序列折线图](cn/line.svg) | [JSON](en/line.json) · [Line chart](en/line.svg) |
| 比较行业或其他类别 / Compare categories at a common zero | [JSON](cn/bars.json) · [分组柱状图](cn/bars.svg) | [JSON](en/bars.json) · [Grouped bars](en/bars.svg) |
| 同尺度下比较两类对象 / Compare series on shared scales | [JSON](cn/panels.json) · [双面板折线图](cn/panels.svg) | [JSON](en/panels.json) · [Two panels](en/panels.svg) |
| 地区间比率 / Compare spatial rates | [省级](cn/map.json) · [地级市](cn/map-city.json) · [官方原图与说明](../china/README.md) | [JSON](en/map.json) · [Choropleth](en/map.svg) |
| 配对观测 / Inspect paired observations | [JSON](cn/scatter.json) · [分组散点](cn/scatter.svg) | [JSON](en/scatter.json) · [Scatter](en/scatter.svg) |
| 相关矩阵 / Read signed associations | [JSON](cn/heatmap.json) · [热图](cn/heatmap.svg) | [JSON](en/heatmap.json) · [Heatmap](en/heatmap.svg) |

## 运行 / Run

From the repository root with Python 3.10+ and its standard library, choose a fresh output name. Edit a copy of the JSON first. The language argument controls built-in labels and SVG language metadata. Supply translated axis, group and legend text in the input.

```sh
python -I -B -X utf8 scripts/exhibits.py cn assets/exhibits/cn/forest.json -o example-cn.svg
python -I -B -X utf8 scripts/exhibits.py en assets/exhibits/en/panels.json -o example-en.svg
python -I -B -X utf8 scripts/exhibits.py cn assets/exhibits/cn/map.json -o province.svg
python -I -B -X utf8 scripts/exhibits.py cn assets/exhibits/cn/map-city.json -o city.svg
python -I -B -X utf8 scripts/exhibits.py en assets/exhibits/en/scatter.json -o points.svg
python -I -B -X utf8 scripts/exhibits.py cn assets/exhibits/cn/heatmap.json -o matrix.svg
python -I -B -X utf8 assets/exhibits/verify.py
```

The final command checks thirteen previews and two China layers in memory. It also verifies interval endpoints, gaps, sign changes, positive bar baselines and rejected inputs. No files are overwritten.

## 输入约定 / Input

- **All charts** require `kind` and `title`. Use `xlabel` except on maps and heatmaps, which require `unit`. Optional `note` and required `title` are stored as SVG description and title metadata. Add the visible figure title and note to the manuscript. Default `width_mm` is 160 (100–210). `palette` accepts `mono` or `duo`. Colors are paired with different line styles, marks or fill shades. Use concise, single-line labels and check for substituted fonts at publication width.
- **横向系数图 / `forest`** requires an `interval` heading and 1–18 `rows`. Each row supplies `label`, `estimate`, `lo` and `hi`. Keep rows of each optional `group` together. `digits` controls displayed decimal places (0–6, default 2). Points and limits retain their input coordinates, including asymmetric intervals. The reference is zero. Report the uncertainty method and confidence level in the caption. Comparing separate intervals does not test a between-group difference.
- **折线图 / `line`** uses 2–250 strictly increasing numeric `x` positions. Optional `reference` marks an in-range x position. Set `include_zero` to false for a nonzero level chart when justified. A JSON `null` breaks a line without interpolation. Explicitly include all missing dates as gaps. For a CAR chart, calculate returns upstream and identify the benchmark model, window and unit in the manuscript.
- **柱状图 / `bars`** uses 1–16 distinct category labels in `x`. Bars are grouped around a common zero. Do not replace missing observations with zeros. A missing or nonnumeric value is rejected. These bars describe observed levels or changes without uncertainty bars.
- **Series and panels** for both `line` and `bars` require `ylabel` and either `series` or `panels`. A series list has 1–4 objects, each with a `label` and a `values` array as long as `x`. Enter 2 or 4 panels as objects with a `label` and a `series` list. Panel series labels and order must match. Every panel shares the same x positions, y scale, units and legend. Split different units into separate exhibits.

## 地图、散点和热图 / Specialist renderers

### 中国省级与地级市 / China

[官方原图、代码表、数据口径与送审说明](../china/README.md)。中文模板使用 GS(2021)5448号中国全图，保留国界和南海诸岛附图。行政中心点的颜色表示数值。底图原件不适用 MIT 许可，专题草图须另行送审。Use `basemap: china` with `level: province` or `city` for seat symbols. The original sheet stays intact.

### 通用面数据与英文示例 / Polygon choropleth

将自有边界放进 `geography`，地区字符串 ID 须唯一。用 `values` 按 ID 匹配指标。斜纹表示未提供或为 `null` 的地区。零值正常分档，分界点计入右侧一档。比较年份时保持行政区划和分界点一致。绘制前自行核实边界、投影、用途许可和适用的地图审核要求。

Use `kind: map` with an inline FeatureCollection of 1–500 Polygon or MultiPolygon features and up to 50,000 two-dimensional positions. Use closed rings and unique string feature IDs. Inner rings are holes. Validate topology upstream. Join `values` by exact ID. Extra keys fail, absent or null observations are hatched. Provide 1–5 strictly increasing `breaks`. With [8, 12], bins are below 8, [8, 12) and at least 12. No external data is fetched.

Choose `projection` explicitly. Use `albers48` for contiguous US longitude/latitude (spherical Albers, parallels 29.5° and 45.5°, central meridian 96°W). Use `equirectangular` for unprojected longitude/latitude in degrees, splitting at the antimeridian first. This option distorts area. For preprojected coordinates use `planar` with x east and y north in equal units, in the same inline geometry structure. The renderer does not infer a CRS.

英文示例仅含美国本土相连的 48 州，堪萨斯州故意留空。区界取自 Natural Earth，投资率为模拟值。The demo keeps the 48 contiguous states, omits the District of Columbia and leaves Kansas unobserved. Boundaries come from [Natural Earth Admin 1, 1:50m, v5.1.2](https://github.com/nvkelso/natural-earth-vector/blob/v5.1.2/geojson/ne_50m_admin_1_states_provinces.geojson) under its [public domain terms](https://www.naturalearthdata.com/about/terms-of-use/). Only feature IDs and geometry are retained. The rates are simulated.

### 分组散点 / Scatter

每个点为一对实际数值。示例共 92 个模拟观测，虚线为两组共同的描述性线性拟合。换用真实数据时先删除 `fit`，经确认后再启用。点的重叠会遮盖样本密度，拟合线不提供因果结论。

Use `kind: scatter`, `xlabel`, `ylabel` and 1–3 uniquely labeled `series`, each with `label` and 1–2,000 numeric `points` in [x, y] order. Resolve incomplete pairs upstream. By default `fit` is `none`. Explicit `ols` draws one unweighted line with an intercept over the observed x range, pooling all groups. It requires at least three points and variation in x. There are no controls, uncertainty bands or significance tests.

### 数值热图 / Heatmap

相关模式固定为 −1 到 1。矩形模式须明确填写对称色标上限。正负号和数值直接写入格内，斜纹及长横线表示缺失。示例使用模拟的七个财务变量。跨图比较请固定相同的色标与排序。

Use `kind: heatmap`, unique `rows` and `columns` labels (up to 12 each), and a rectangular `values` array in row order. Split crowded matrices. The default `correlation` mode checks matching labels, symmetry, unit diagonal and bounds, without computing correlations or checking positive semidefiniteness. For rectangular signed data choose `signed` and supply positive `limit` for a fixed [−limit, limit] scale. Out-of-range data fail. Use `null` for missing cells and 0–4 `digits` (default 2). The duo palette distinguishes signs by hue. Mono uses darkness for magnitude and printed signs for direction.

## 出稿核对

1. 用同一单位画同一组系数。零参考线适合差值。比率的无效应值为 1，使用该模板前须明确转换尺度并同步改写标签。置信限直接取输入值。超出中心点的非对称区间按原值绘制。
2. 折线图中的 `null` 表示断点。如果某年整行省略，程序会直接连接相邻观测。切勿把缺失补零。累计异常收益图须说明市场基准与累计起点，政策动态系数请改用[事件图](../../references/chart-usage.md)。
3. 柱形图从零开始。需要区间时，优先选横向系数图。多面板图共用刻度和图例，单位不同的结果应分图展示。
4. SVG 可编辑。标题和注释放在 SVG 元数据内，正文要另配可见图题、注释和来源。按实际印刷宽度检查黑白区分、负号、图例和字体替换。标签过密时缩短文字、增大宽度或拆图。
