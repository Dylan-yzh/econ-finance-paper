# 图表分类与原页核查 / Visual coding and page checks

[中文统计](report-cn.md) · [English results](report-en.md) · [复算 / Reproduction](../../research/README.md)

## 中文口径

研究材料沿用[首轮 1,000 篇全文](../layout/methods-cn.md)。每份本地 PDF 以 SHA-256 对应到公开索引，中文、英文分别计算。每篇按类别和编号保留首次命中的图题或表题。正文提及、跨页续表、附录编号和图像化题注都可能造成误检或漏检。论文的作者、来源和权利不因统计而改变。

1. **测量层**。对所有候选页重新渲染，排除批注，比例为每 PDF 磅 1.5 像素。程序在相邻题注之间寻找来源图的矢量路径和位图，用相距不超过 25 磅的纵向投影聚类，并按距离、面积和语言先验评分。中文图在题注上方时加权 1.35。表格只搜索题注下方对齐的横线。旋转页、无合适边界或墨迹异常的区域留空。图题位置有先验，表题位置有筛选约束，两者都不宜推断投稿规定。
2. **缩略图层**。用原 PDF 渲染编号联系表，共 99 张，每张至多 30 格。按视觉主体给每个图题候选一个形态码。同类多面板仍记一项。连续曲线含理论函数和密度图，柱条含直方图，区间类要求能看到误差棒、上下界或色带。混合用于不同形式并置。无法定位或看不清的记为 unclear。关系图包括网络和一般流程，不能代替机制图核查。截图可能切到相邻对象，曲线之间可能混淆。识别的是外观，不推断真实统计量或置信水平。
3. **原页层**。按首轮逐篇索引的 first_* 物理页核对。每刊在同时有图、表候选的文章中按文件 SHA-256 升序取第一篇，分别看第一处图、表。另在有回归候选的刊物中按相同方式各取一篇。再看所有 first_event 与 first_mechanism 非空的文章的首次命中页。合计 308 个核查任务，来自 223 篇论文、291 个不同页面。一页可对应多项。原页记录与缩略图分别保存，目标或范围不同时不强行覆盖。
4. **专题定义**。机制图要求有可辨识的理论关联或作用路径，一般流程单列。事件专题的连线、区间样式按对应子图记录，多面板数按原图独立坐标系计。首表按明确的 Panel 分区，跨列分组表头另记。统计量看表注或明确标识，复合统计量和未注明的括号不猜测。回归候选只要求核查页是否有对应的表，可能含其他体裁。
5. **解释边界**。缩略图与原页均由视觉模型辅助编码，未做两名人类审阅者的独立一致性试验。可复算的是测量和给定编码后的汇总。所选页不代表无候选论文。不从这批定向样本估算全库召回率。没有汇总原图像素或重新分发论文。

## English protocol

The same [1,000 articles](../layout/methods-en.md) are joined by exact PDF hash. Candidate units follow the first numbered label of each type within an article. Labels can refer to prose, split objects or adjacent figures. Image captions and appendix material can escape detection.

All candidate pages are rasterized without annotations at 1.5 pixels per PDF point. Within a caption neighbourhood, vector and raster footprints are clustered by vertical overlap with a 25-point gap tolerance. Extent and distance affect the score. A chart above a Chinese caption receives a 1.35 weight. Tables require aligned rules below the caption. Rotation, no plausible outline or abnormal ink density can result in missing coordinates. The source code specifies the complete procedure.

A visual model coded the dominant apparent shape from 99 contact sheets of up to 30 tiles. One code per label, including same-form panels. Visible intervals take precedence over a plain curve. Bars include histograms. Networks and flows share the diagram category. Mixed encodings remain separate. Unlocated or uninterpretable regions remain unclear. The codes describe appearance only. Region boundaries, uncertainty bands and overlays can be ambiguous. No independent human inter-rater reliability is claimed.

The page review used the first label pages in the article index. For each journal we selected the smallest SHA-256 among articles with both figure and table locators. For regression cues we selected the smallest SHA-256 separately where eligible. We also reviewed every first event and first mechanism candidate. These 308 tasks span 291 pages of 223 papers. Pages can serve more than one purpose. The page coding describes a targeted object, which can differ from a thumbnail. No recall estimate is available.

Event style follows the relevant subplot, with panels counted over the whole exhibit. For tables, explicit panel labels and spanning headers are separate fields. Statistics require clear labels or notes. The regression review records tables on candidate pages and includes non-regression material. The mechanism review requires a visible conceptual link or proposed pathway, excluding ordinary process charts. Every measurement can be rerun from matching PDFs. Visual annotations are fixed inputs to the aggregation. The source articles and crops are excluded from this distribution.

## 字段 / Data dictionary

| File or field | Meaning |
| --- | --- |
| objects-*.csv | One row per candidate, joined by paper_id, kind, page and number. Page is the one-based physical PDF page including repository covers. |
| caption_y, box, side | PDF points. Box coordinates are left, top, right, bottom from the upper left. Side describes caption position relative to the box midpoint. |
| cue, event_cue, mechanism_cue | Lexical proximity to a label. A cue is not a visual decision. |
| color | Pixel signal in objects. Channel spread ≥32 and grey <243 for at least 35 pixels and at least 1.2% of ink count (grey <205). Annotations in audit exclude unrelated page ornaments and links. |
| h_rules, v_rules | Long horizontal or vertical strokes after morphological opening. Minimum length 65% of width or 46% of height, with a 22-pixel floor. Nearby runs within four pixels are merged. Values are imperfect proxies for table rules. |
| dash, raster, panel_letters | Overlapping vector dash, image overlap greater than 12% of area, or multiple panel text markers. |
| star, se_cue, t_cue, ci_cue, note_side | Nearby numerical asterisks and text patterns. They cannot identify a coefficient's reported statistic. |
| forms-*.csv | Thumbnail codes for figure candidates only. Join by paper_id, page and number. Missing boxes retain the unclear code. |
| audit-*.csv | Targeted visual observations. Feature figure or table denotes the per-journal pair. Other features are event, mechanism or regression. Blank or na means missing or inapplicable. |
| kind, color, panels, vertical, stat, structure | Visual category, apparent colour, panel count, table separators, explicit statistic and pathway orientation (lr, tb, radial or other). |
| interval_style, connected | bars, bounds, band, blocks, none or na. Connection refers to the estimates. |
| group_header, note_side, stat_detail | Spanning header, observed note location and evidence for reported statistics. inherited_t records an explicit same-page convention. |
| summary-*.json, journals-*.csv | Candidate-weighted totals by field and journal. Repeated boxes remain in totals. different_boxes counts exact within-page coordinates once. Event matched requires interval_style other than na or blank, including none. Mechanism matched requires kind=mechanism. Regression matched requires kind=table. |
