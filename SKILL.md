---
name: econ-finance-paper
description: 国内中文与国际英文经济、金融及能源环境实证论文排版。Format English and Chinese economics and finance manuscripts, tables, event studies, sensitivity intervals, specification curves, marginal effects, choropleths, scatter plots, heatmaps and diagrams. 用于期刊或学术竞赛稿、三线回归表、多期 DID、平行趋势敏感性、安慰剂核密度、合成控制、稳健性森林图、异质性和边际效应、规格曲线、金融组合与CAR表、分级设色地图、散点图、热图、机制图、样本流程和研究思维导图、Word成稿、数表一致性与匿名核对。支持按刊查询中英文版式分布、候选图表原文页码和出版样例。适合指定期刊或按中文应用经济学惯例重排，单纯行情查询和新估计不触发。
---

# 经济金融论文排版

先辨别用户需要原文排版、用新结果同步改稿、局部图表，还是仅要样式意见。保留原文件，另存版本。格式授权不自动包括改数据、重新估计、向外发送或注册服务。

## 选择版本 / Choose an edition

- 国内中文稿选 cn。需要示例时调用 create_cn_paper，或查看 [国内中文体例](assets/profiles/cn/style.md) 和 [中文示范](assets/profiles/cn/paper.json)。表头、变量解释、图例、注释和思维导图统一中文，保留通用缩写和原语种书目。
- For an international manuscript choose en. Use create_en_paper for a standalone example. Consult the [English style guide](assets/profiles/en/style.md) and [sample](assets/profiles/en/paper.json). Localize headings, axis labels, tables, notes, and alt text as well as the prose. Preserve the original estimand, uncertainty and source identity.
- 同时交付两种语言时，使用相同的原始结果，分别检查数字、参照期、单位、表格列序、推断和结论。不得复用模板中的模拟数字。用 find_evidence 的 profile 参数筛选 cn 或 en，省略时搜索全库。每个模板含可编辑 Word 所需输入、三类插图和一幅独立思维导图。命令行可直接在各模板目录用 journal.py build 处理 paper.json。
- 客户端调用须给工作区内的相对路径。create_cn_paper 和 create_en_paper 只生成模拟范例，不翻译真实论文。真实论文另用对应语言写好 JSON，手工核对译文后调用 build_paper 和 check_paper。修改 SVG 后，须同步渲染 PNG 再构建文稿。

## 先选期刊，再定格式 / Journal evidence

1. 先确认是投稿稿、复刻刊印样式还是仅看数据。用户模板与目标期刊现行指南优先。投稿时保留审稿行距、匿名要求和作者须知明确指定的字体。刊印稿的物理尺寸不可直接套入投稿稿。
2. 查当前语言的 `journal_layout`。指定刊名时只用该刊的分布。未命中就明说无样本，再查 `find_evidence` 的指南与单篇笔记。不能用别刊统计冒充。用完整刊名或预设简称。检索只提示近似刊名时，先核对是否为同一刊，不能自动替换。未给刊名可用 `group="economics"` 查经济金融组，或用 `related` 查交叉组。不可混合两种语言求均值。
3. 报篇数、元数据年份、栏目分布、主字号的中位数和四分位数。跨年分栏变化时用 `year_from` 和 `year_to` 分段，少于 10 篇要提醒样本小。以《中央财经大学学报》为例，样本既有单栏又有双栏，不能一律改双栏。物理磅数不是字号规范，字体标签不是本机字体，基线距离不等同于 Word 行距倍数。对照文稿时分开列出观察、编辑选择及仍需核实的要求。
4. 用 `find_layout_examples` 检索 `table`、`figure`、`three_rule`、`regression`、`event`、`mechanism`、`se`、`tstat`、`ci`、`note` 或 `body`。先对照可访问原页，再引用图表细节。记录刊名、题名、来源和含封面的 PDF 页码。正文只提及的例子要排除。打不开就标为候选，不能称已核验。不要由统计术语推断括号内统计量，不能将命中率写成真实采用率。思维导图单独作为研究构思工具。
5. 无 MCP 时运行 `python scripts/layout.py cn --journal 财经研究 --feature event` 或 `python scripts/layout.py en --journal JFQA`。查[中文统计](references/layout/report-cn.md)、[English results](references/layout/report-en.md)和[页码抽查](references/layout/audit.md)。查询离线完成，无需提供原始稿件。

For a submission follow the current author guide. For a published-style comparison, use one language and journal at a time. Cite the denominator and year range, verify candidate pages, and disclose unavailable evidence. If a title is absent, label any broader comparison explicitly.

## 选图与定表 / Match evidence to the question

1. 用 `visual_evidence` 分语言查目标刊。先看样本数，再看形态和原页。figure/table 是候选，mechanism/event/regression 是定向核查。对照 statistics.matched 与总记录数。截图只能表明形态，不能认定推断方法。无 MCP 时用 `python scripts/visual_evidence.py en figure --journal JFQA --shape interval`。见[中文](references/visual/report-cn.md)、[英文](references/visual/report-en.md)和[数据定义](references/visual/methods.md)。
2. 比较不同规格或群体，用 `draw_exhibit` 的 forest，在相同单位下保留真实区间端点。组间差异须单独检验。趋势用 line，离散类别用 bars，可用同轴多面板。动态估计用 `draw_event`，按证据决定是否 connect。缺失不补零，基期不画误差棒。画累计收益前先确认基准和复利口径。见[中英文模板](assets/exhibits/README.md)。
3. 回归表先查原始统计量、聚类层级、样本和固定效应，不能从括号或语言猜标准误或 t 值。多组表用 `build_panel_table` 输出[独立可编辑 Word 表](assets/panel-tables/README.md)，按刊决定是否有竖线及表注位置。正文中要比较的精确值仍应保留在表内。
4. 机制图以可解释的理论路径为主，必要时用直角分支与汇合，注明尚未检验的渠道。构思图去箭头，筛选图核查各分支人数与单位。思维导图不作为已发表机制证据。
5. 中国地图先查[官方原图与用图说明](assets/china/README.md)。省级用 map.json，地级市用 map-city.json，以六位代码定位行政中心。保留国界和南海诸岛附图，专题草图公开前另行送审，不将点位称为市域面。要求省域、市域填色时用 [draw_china_area](assets/china/areas.md)，另传匹配层级的完整全国 GeoJSON。核对岛屿与境界线，区别样本外和缺失值。缺少边界时说明限制，不以点代面。其他地区差异用 `draw_map`，核对区划版本、投影、ID、分母、分档及缺失。点对关系用 `draw_scatter`，默认不拟合。只在明确要求时启用描述性全样本 OLS，换入真实数据时先移除示例中的 `fit`。相关矩阵或正负数值网格用 `draw_heatmap`，核对行列顺序、单位、色标与缺失。见[三种图的输入与自测](assets/exhibits/README.md)。
6. Use `draw_china_area` for Chinese province or city polygons with a separate complete national GeoJSON. Use `draw_map` for other spatial rates, `draw_scatter` for paired observations and `draw_heatmap` for supplied matrices. Verify the projection and ID join, omit the sample's optional fit unless requested, and fix comparable heatmaps to one scale. Missing data must stay distinct from zero.
7. Review the target journal before borrowing a form. Use the published page for evidence and a template for execution. Preserve missing values, distinguish pointwise intervals from simultaneous coverage and separate planning maps from tested paths.

## 计量图 / Econometrics

先读[输入和示例](assets/econometrics/README.md)，按需查[原刊中的图号与取舍](assets/econometrics/papers.md)。示例是模拟数据，换成真实结果时同步替换题名、注释、轴单位和区间口径。保留原始设定、未显著结果和缺失记录。

- 多期 DID 用 `draw_did_event`，基期不填系数和区间。交错实施注明估计量与聚合方法。供给 CSV 时可沿用 `draw_event`。
- 平行趋势敏感性用 `draw_trend_sensitivity`，区分相对幅度、平滑度与原始区间，不能从普通区间猜稳健端点。
- `draw_placebo_density` 需要安慰剂估计、主估计与带宽。核密度高度不能当作置换 p 值。`draw_synthetic_path` 保留干预前拟合偏差，缺期断开。
- `draw_robustness_forest` 只标一个基准。`draw_marginal_effects` 可选连续或分组，组间比较须另有差异检验。`draw_specification_curve` 须有每个规格的 ID、区间和完整设定，禁止筛掉不利规格后排序。
- Use verified inputs only. Label pointwise versus simultaneous coverage, preserve the support of the moderator and distinguish a trend sensitivity bound from a coefficient. A sorted curve is descriptive. No estimator, randomization test or multiplicity adjustment runs automatically.

## 决定风格

- 用户给定模板及任务阶段优先。目标明确时查 [刊物证据索引](references/journals.csv) 对应行，辨认历史指南、当前作者要求和正式刊印实例。需要现行细则时查官网原文，核对匿名送审、录用后制版与附录规则，指出实际冲突。分栏、单篇配色、图题位置以及括号里的统计量不可跨刊照套。
- 仅在中文稿缺少特定模板和目标刊要求时，使用以下应用经济学实证稿起点。A4 单栏，正文宋体 10.5 磅，数字和英文 Times New Roman，图表题黑体 10 磅，表内 9.5 磅，注 9 磅。白底、黑字、细线、可黑白辨读。保留单色点线或必要的符号区别。图中用线型和点形区分各组，结论放回正文。
- 段落、题注、引文、金融与计量推断核查见 [审稿和排版细则](references/editorial.md)。正文交代经济量级与识别边界，表格给精确值，图展示轨迹或路径。资料不足时标明具体缺口，不补造结果或书目。

## 选择操作

- 既有 Word 只调格式时在副本修改原生样式、表格、公式和题注，保留原有批注、脚注、交叉引用。复杂表头、目录或另有版面要求时按模板处理。不要把已有富文档转为简化结构后丢掉内容。
- 新稿或从结果表重建正文可按 [Word 数据格式](references/word.md) 组织内容，以 scripts/journal.py build 生成原生 Word，再用 check 核对。脚本不执行回归。完整示例见 assets/paper.json，仅使用模拟金融数值。
- 需要系数图、机制路径、样本筛选或思维导图时，先看 [矢量制图](references/chart-usage.md)。scripts/figures.py 将 CSV 或 JSON 转为可编辑 SVG。选择图种须服从研究问题。组合收益曲线、累计异常收益与 DID 事件图的基准及量纲不同。
- 批量或跨客户端可使用 [本机 MCP](references/mcp-usage.md)，与命令行共用程序。没有启动服务时可直接运行脚本。不要擅自改动应用配置。

## 交付前

对照原始结果逐表核对系数、符号、样本量、分母、误差、基期和版本。先核未取整数，再检查所有显示字符串、图中点位和注释。校验程序仅能确认与输入一致。检查参考文献及政策原文，匿名稿排查作者、学校、文件属性和内嵌路径。将 Word 实际渲染，逐页看断表、公式、乱码、孤标题、图注和脚注。保留可编辑稿、需要的图源与核查记录，清楚区分已核实和未覆盖部分。