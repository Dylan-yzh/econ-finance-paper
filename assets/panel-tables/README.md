# 分组回归表 / Grouped regression tables

从仓库根目录运行。生成独立的 Word 文档，表格和数值可直接编辑。示例为模拟数据，现有文件不会被覆盖。

Run these commands from the repository root after installing python-docx. Each command creates a standalone Word document. Edit the cells directly or copy the table into a manuscript. Choose a new filename each time.

```sh
python -I -B -X utf8 scripts/panel_table.py cn assets/panel-tables/cn.json -o example-cn.docx
python -I -B -X utf8 scripts/panel_table.py en assets/panel-tables/en.json -o example-en.docx
python -I -B -X utf8 assets/panel-tables/verify.py
```

[中文数据](cn.json) · [中文预览](cn.png) · [English input](en.json) · [English preview](en.png)

## 按研究设计填写

- 两份模拟示例使用同一组系数。中文示例在括号中报告按企业聚类的标准误，英文示例报告以同一组标准误计算的 t 统计量。这两个选项均可用于任一语言，按目标期刊和原始输出选择。
- 每张表只允许一种括号口径。数字必须以字符串提供，保留正负号和尾零。程序不会计算标准误、t 值或显著性。每对缺失的估计值与统计量用同一种空字符串或破折号占位。
- 两个表头行标为跨页重复，单行不得拆页。跨页后检查分组标签、长变量名、数字换行与表注。表格独立导出，导入另一份 Word 后需按目标纸宽复看。
- 版式可参考[《财经研究》2023 年第 5 期表 1](https://qks.sufe.edu.cn/j/PDFFull/03a9b506-2de6-4a23-89f5-11dda952fab7.pdf#page=8)的列线与标准误注释，以及 [JFQA 表 2](https://doi.org/10.1017/S0022109024000644) 的跨列标题与 t 统计量说明。示例没有复制原表数值。具体规则以目标期刊要求为准。

## Input fields

| Field | Meaning |
| --- | --- |
| `caption` | Complete table number and title. |
| `groups` | Group headings with a `label` and `columns` of model names. Use 2–6 model columns in total. Numbering runs across groups. |
| `panels` | One to eight panels with a `label`, `rows` and optional `summary`. Limit the combined total to 120 rows including panel titles. |
| `rows` | Each entry has a `label`, `values` for estimates and `stats` for bare statistics without parentheses. Pass one display string per model in each array. Match omitted cells using identical empty strings or em dashes. |
| `summary` | Each entry has a `label` and `values` for settings, observations or fit statistics. |
| `statistic`, `cluster` | Choose `se` for clustered standard errors or `t` for t-statistics using clustered standard errors. Supply the clustering unit in the output language. The renderer reproduces the supplied results without estimation. |
| `note`, `star_note` | Optional source or sample details. Include `star_note` exactly when input estimates use one to three trailing stars. Verify significance and rounding against the underlying statistical output. |
| `note_position`, `vertical_rules` | Optional `above` or `below` (default). Optional Boolean vertical dividers, off by default. |

The examples use synthetic observations. Both formats support either statistic. The parser treats display strings literally and does not convert between statistics. The command accepts UTF-8 JSON up to 1 MiB. The in-memory interface is `render(spec, profile)` and returns DOCX bytes. Inspect line breaks and page breaks in the final document.
