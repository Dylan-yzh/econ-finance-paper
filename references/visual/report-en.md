# Figures, tables and mechanism diagrams in English articles

[中文报告](report-cn.md) · [Journals](journals-en.csv) · [Page checks](audit-en.csv) · [Object measurements](objects-en.csv) · [Visual codes](forms-en.csv) · [Methods](methods.md)

The 600 articles in 35 journals yielded 1,986 figure and 2,431 table candidates on 3,770 distinct PDF pages. We located 1,868 figure regions and 2,219 table regions. The targeted review comprised 135 checks on 128 distinct pages in 87 papers.

**Choose a visual for the comparison, then check the journal.** In economics and finance, line or curve forms accounted for 701 of 1,751 candidates. In the related fields, the count was 36 of 235. Diagrams and networks accounted for 130 and 105 respectively. The distribution depends on the journal mix.

![Share of five forms in each field group](shares-en.svg)

[Chart input](shares-en.json) uses the [group summaries](summary-en.json). The five displayed forms omit some categories. Each denominator includes all candidates in its group. Papers with many figures receive more weight.

## Dominant appearance of thumbnails

| Form | Candidates | Possible use |
| --- | ---: | --- |
| Lines and continuous curves | 737 | Trends, density curves, cumulative returns |
| Bars and histograms | 270 | Group comparisons, distributions |
| Diagrams, flows and networks | 235 | Hypotheses, sample construction, relationships |
| Visible intervals, bounds or bands | 218 | Dynamics, subgroup effects, sensitivity |
| Unclear | 130 | Includes 118 unlocated candidates |
| Other identifiable forms | 114 | Box plots, pies or surfaces |
| Scatter or dot clouds | 102 | Associations, fit diagnostics |
| Maps | 92 | Spatial variation |
| Mixed | 71 | Different encodings in the same exhibit |
| Matrices and heat maps | 17 | Pairwise relationships, cross-classification |

Among 1,868 localized regions, 1,203 crossed the colour threshold and 665 did not. The caption fell below the region midpoint in 1,506 cases. Vector dashes were detected in 191. Raster dashes can be missed. Exact coordinate deduplication within pages leaves 1,855 regions. Diagrams include many objects other than mechanisms.

## Targeted page review

- **Dynamics.** Of 16 first event-study candidates, 13 had a relevant plot. Seven of these connected estimates. Twelve showed intervals, with ten sets of vertical bars, one continuous band and one set of discrete blocks. [Hsu et al., Figure 4, PDF p. 16](https://doi.org/10.1017/S002210902400084X) separate annual estimates from sensitivity to departures from parallel trends. Keep the axes distinct when the estimands or horizontal scales differ.
- **Mechanisms.** Of 19 first candidates, 15 showed mechanism diagrams. Twelve ran left to right and three used other arrangements. Twelve were monochrome and three used colour. A discussion map with undirected branches does not identify a causal effect.
- **Tables.** Thirty journals had an eligible regression-related candidate. Twenty-nine sampled pages contained tables, including other types of results. Twelve used grouped headers, three used vertical separators, 26 put notes below, one above and two showed no note on that page. Eleven had a clear standard-error code and three a t-statistic code. The remainder included mixed statistics and unclear cases. [Chen, Xiong and Zou, Table 2, PDF p. 13](https://doi.org/10.1017/S0022109024000644) group six columns under three distance thresholds. Their table note identifies the parenthesized numbers as t-statistics.

## Table geometry

| Group | Localized tables | Long vertical detected | Three long horizontals without a long vertical |
| --- | ---: | ---: | ---: |
| Economics and finance | 1,912 | 188 | 815 |
| Related fields | 307 | 8 | 186 |
| All | 2,219 | 196 | 1,001 |

All 2,219 localized table regions had distinct within-page coordinates. In 761, numerical text beside asterisks was detected. The table locator searches below captions only. It cannot estimate table caption position. Stroke counts are imperfect signals of ruling conventions.

**Cross-check.** One separate selection rule picked a paper with both figure and table candidates per journal. For figure colour, 31 of 32 comparable decisions agreed with the pixel test. Three were unpaired. The mismatch was EN-735fe88f22db, PDF p. 6. For table verticals, 32 of 32 comparable decisions agreed, with three unpaired. These checks do not establish recall or reliability for all visual types.

[Chart examples](../../assets/exhibits/README.md) · [Grouped tables](../../assets/panel-tables/README.md) · [Drawing options](../chart-usage.md) · [Original selection criteria](../layout/methods-en.md)
