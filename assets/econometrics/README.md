# 计量经济学制图 / Econometric figures

[原文图号与取舍 / Published figures](papers.md) · [中文输入](cn/) · [English inputs](en/) · [MCP](../../references/mcp-usage.md)

所有示例均为模拟数据。工具接受已核对的估计结果，绘制可编辑 SVG。安慰剂图计算给定样本的高斯核密度，规格曲线可按估计值排序。其余数值由调用者提供。程序不拟合模型、不生成置信区间、不自动做检验。图表标题与图注写入 SVG 元数据，排版时请另加正文题注。

Each plot uses simulated examples and is rendered offline with Python 3.10+ and the standard library. Supply verified estimates, bounds, labels, and units. The scripts do not select models, compute inferential intervals or infer statistical significance. Title and note are SVG metadata. Add a visible caption in your manuscript.

## 运行 / Run

```sh
python -I -B -X utf8 scripts/econometrics.py cn assets/econometrics/cn/did_event.json -o did.svg
python -I -B -X utf8 scripts/econometrics.py en assets/econometrics/en/specification_curve.json -o curve.svg
python -I -B -X utf8 assets/econometrics/verify.py
```

MCP 中先用 `create_cn_paper` 或 `create_en_paper` 生成示例文件夹。调用对应工具时，例如 `draw_did_event`，填入下列参数。八个输入随项目复制，分组异质性和连续边际效应共用一个工具。

```json
{"profile":"cn","source":"国内示例/did_event.json","output":"动态效应.svg"}
```

Use workspace-relative paths and a new output name. The CLI reads a JSON file up to 1 MiB. Choose `width_mm` from 140 to 210, normally 180. The optional `palette` is `duo` or `mono`. Keep labels short. If the plot is too dense, widen it or split it on substantive grounds, preserving every observation and comparable scales.

| MCP | 中文 | English |
| --- | --- | --- |
| `draw_did_event` | [多期 DID 事件研究](cn/did_event.svg) · [JSON](cn/did_event.json) | [Multi-period DID event study](en/did_event.svg) · [JSON](en/did_event.json) |
| `draw_trend_sensitivity` | [平行趋势敏感性](cn/trend_sensitivity.svg) · [JSON](cn/trend_sensitivity.json) | [Parallel trends sensitivity](en/trend_sensitivity.svg) · [JSON](en/trend_sensitivity.json) |
| `draw_placebo_density` | [安慰剂核密度](cn/placebo_density.svg) · [JSON](cn/placebo_density.json) | [Placebo density](en/placebo_density.svg) · [JSON](en/placebo_density.json) |
| `draw_synthetic_path` | [合成控制拟合路径](cn/synthetic_path.svg) · [JSON](cn/synthetic_path.json) | [Synthetic control paths](en/synthetic_path.svg) · [JSON](en/synthetic_path.json) |
| `draw_robustness_forest` | [稳健性系数森林图](cn/robustness_forest.svg) · [JSON](cn/robustness_forest.json) | [Robustness forest plot](en/robustness_forest.svg) · [JSON](en/robustness_forest.json) |
| `draw_marginal_effects` | [异质性与边际效应](cn/marginal_effects.svg) · [JSON](cn/marginal_effects.json) | [Heterogeneity and marginal effects](en/marginal_effects.svg) · [JSON](en/marginal_effects.json) |
| `draw_specification_curve` | [规格曲线](cn/specification_curve.svg) · [JSON](cn/specification_curve.json) | [Specification curve](en/specification_curve.svg) · [JSON](en/specification_curve.json) |
| `draw_marginal_effects` | [分组异质性](cn/heterogeneity.svg) · [JSON](cn/heterogeneity.json) | [Subgroup heterogeneity](en/heterogeneity.svg) · [JSON](en/heterogeneity.json) |

## 输入与核对 / Inputs and interpretation

Common fields are `kind` (tool name without `draw_`), `title`, optional `note`, and the axes and legend text shown in each example. Use an explicit `interval` label when required. Bounds are `lo` and `hi` in the plotted units. Match the confidence level and method to the actual results. Do not substitute symmetric bounds when an estimator gives asymmetric ones.

1. **多期 DID / Event time.** `base` 为负整数。基期行只写 `period`。其余各行填 `period, estimate, lo, hi`。虚线置于 −1 与 0 之间。缺期留空，不补零。Use 3–41 rows, one series at a time. Optional `connect: true` joins adjacent estimated periods only. State the treatment timing, estimator, aggregation weights, and whether intervals are simultaneous or pointwise. A pretrend test requires separate inference.
2. **敏感性 / Trend restrictions.** `original` 给出原始上下界，每行按递增顺序填 `m, lo, hi`。相对幅度用 `relative`，平滑度用 `smoothness`。Specify the restriction and label its parameter in `xlabel`. Supply 2–20 distinct nonnegative parameters. Keep the estimand fixed. The original interval is separate from the robust interval at zero. The plot does not run HonestDiD.
3. **安慰剂 / Placebo.** `draws` 填 20–10,000 个模拟系数，`observed` 填主估计，`bandwidth` 为与横轴同量纲的正带宽。Report the assignment mechanism, replication count, seed, smoothing choice and any tail rule separately. The fixed-bandwidth Gaussian density and reference line give no permutation p-value.
4. **合成控制 / Synthetic paths.** `periods` 严格递增，`observed` 和 `synthetic` 数组等长。首个干预期为 `intervention`，步长 `step` 默认为 1。Use 3–250 integer periods. A null or a skipped step breaks that path. Identify donor selection, pre-period fit and estimator in the caption. No donor weights are estimated.
5. **森林图 / Robustness.** `rows` 的每行设 `label, estimate, lo, hi`，按需加 `group`，恰好一行设 `baseline: true`。Use 2–18 comparable rows. Keep repeated groups together, retain the declared order and choose `digits` for display. The square marks the reference specification. Group changes in sample, controls and inference separately.
6. **边际效应 / Marginal effects.** `continuous` 模式按递增的 `x` 提供 `points`，每行填 `estimate, lo, hi`，三项均为 `null` 才代表断点。`groups` 模式按森林图的行格式提供 `rows`，省略 `baseline`。Use 2–500 moderator positions or 2–18 groups. Do not connect beyond supported observations. Report group contrasts explicitly. Comparing significance across subgroups is insufficient.
7. **规格曲线 / Specification curve.** `dimensions` 为模型选择维度，每项含 `label` 和 `levels`。每个规格包含唯一的 `id`、估计值、上下界和 `choices`。每个维度填一个从 0 开始的索引。如有两个维度，`[1,0]` 代表第一维第二项和第二维第一项。Use 2–120 rows, 1–8 dimensions and up to 24 levels in total. Use `order: estimate` for a stable ascending sort or `order: input` for the supplied sequence. All design choices move with their estimates. Keep unsuccessful fits in a separate audit record. The plot performs no joint test or multiplicity adjustment.
