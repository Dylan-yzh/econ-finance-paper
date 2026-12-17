# English journal layouts

[中文样本](report-cn.md) · [Journal data](journals-en.csv) · [Paper index with sources](papers-en.csv) · [Methods](methods-en.md)

The sample comprises 600 articles and 15,878 pages in 35 ABDC-listed journals. Metadata years range from 2013 to 2026. One-column layouts predominate in 469 of 517 economics and finance papers, compared with 37 of 83 in related fields. Look at the target journal first, then compare its disciplinary group.

## Reading the measurements

Each paper contributes one observation. Brackets show the interquartile range among measurable papers. Caption sizes refer to the line containing the figure or table number. They do not measure the text inside tables. Baseline distances are physical points. They cannot be used as Word spacing multipliers.

| Measure | Median [Q1, Q3] | Papers measured |
| --- | ---: | ---: |
| Body size (pt) | 10 [9.8, 10] | 600 |
| Baseline distance (pt) | 12 [11.7, 13] | 598 |
| Table label (pt) | 8 [7.7, 9] | 492 |
| Figure label (pt) | 8 [7.7, 8.5] | 471 |
| Article pages | 25 [18, 33] | 600 |
| Table labels | 3 [1, 6] | 600 |
| Figure labels | 2 [1, 4] | 600 |
| Page width (mm) | 174 [155, 210] | 600 |
| Page height (mm) | 247 [234.9, 276] | 600 |

## Journal comparison

Column counts describe the dominant layout in each article. The last two columns are median counts of numbered label candidates per paper.

| Journal | Group | Papers | One col. | Two col. | Body pt | Tables | Figures |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Agricultural and Resource Economics Review | Econ/fin | 21 | 21 | 0 | 9.5 | 4 | 2 |
| Econometric Theory | Econ/fin | 21 | 21 | 0 | 10 | 2 | 1 |
| Environment and Development Economics | Econ/fin | 18 | 18 | 0 | 9.8 | 3 | 1 |
| Environmental and Resource Economics | Econ/fin | 14 | 14 | 0 | 9.5 | 4 | 6.5 |
| Financial History Review | Econ/fin | 22 | 22 | 0 | 11 | 0 | 0 |
| Financial Innovation | Econ/fin | 20 | 20 | 0 | 9.8 | 6 | 2.5 |
| Health Economics | Econ/fin | 10 | 8 | 2 | 10 | 3.5 | 3.5 |
| Health Economics Review | Econ/fin | 20 | 0 | 20 | 9.8 | 4 | 2 |
| IZA Journal of Labor Economics | Econ/fin | 20 | 20 | 0 | 9.8 | 6.5 | 3 |
| International Journal of Central Banking | Econ/fin | 14 | 14 | 0 | 11 | 3 | 5.5 |
| International Tax and Public Finance | Econ/fin | 13 | 13 | 0 | 10 | 3 | 5 |
| Journal of Agricultural and Applied Economics | Econ/fin | 22 | 22 | 0 | 10.3 | 5.5 | 2.5 |
| Journal of Benefit-Cost Analysis | Econ/fin | 18 | 18 | 0 | 10 | 1 | 0 |
| Journal of Demographic Economics | Econ/fin | 20 | 20 | 0 | 9.8 | 3 | 3 |
| Journal of Financial and Quantitative Analysis | Econ/fin | 22 | 22 | 0 | 10 | 8 | 3 |
| Journal of Institutional Economics | Econ/fin | 22 | 22 | 0 | 9.8 | 0.5 | 1.5 |
| Journal of Pension Economics & Finance | Econ/fin | 22 | 22 | 0 | 9.8 | 4.5 | 3 |
| Journal of Population Economics | Econ/fin | 11 | 11 | 0 | 10 | 8 | 3 |
| Journal of Wine Economics | Econ/fin | 20 | 20 | 0 | 10 | 2.5 | 2 |
| Macroeconomic Dynamics | Econ/fin | 21 | 21 | 0 | 10.2 | 3 | 2 |
| Prague Economic Papers | Econ/fin | 20 | 20 | 0 | 10 | 4 | 2 |
| Quantitative Economics | Econ/fin | 22 | 22 | 0 | 10 | 3.5 | 5 |
| Review of Economic Analysis | Econ/fin | 21 | 21 | 0 | 10.6 | 4 | 2 |
| Sustainable Development | Econ/fin | 12 | 0 | 12 | 9 | 3 | 3.5 |
| The European Journal of Health Economics | Econ/fin | 14 | 0 | 14 | 10 | 3 | 4.5 |
| The Journal of Economic History | Econ/fin | 22 | 22 | 0 | 12 | 4.5 | 3.5 |
| Theoretical Economics | Econ/fin | 22 | 22 | 0 | 10 | 0 | 2 |
| World Trade Review | Econ/fin | 13 | 13 | 0 | 10.3 | 1 | 0 |
| Business Strategy and the Environment | Related | 13 | 0 | 13 | 8 | 3 | 2 |
| Corporate Social Responsibility and Environmental Management | Related | 10 | 0 | 10 | 8 | 4 | 2.5 |
| Journal of Business Economics | Related | 15 | 15 | 0 | 10 | 4 | 3 |
| Journal of Business Ethics | Related | 10 | 0 | 10 | 10 | 3.5 | 2 |
| Management Review Quarterly | Related | 11 | 11 | 0 | 10 | 2 | 2 |
| Review of Managerial Science | Related | 11 | 11 | 0 | 10 | 6 | 2 |
| Small Business Economics | Related | 13 | 0 | 13 | 10 | 5 | 3 |

## Finding figures, tables and notes

Counts refer to papers with at least one match. Features may overlap. These are search aids. Missed labels and false positives prevent interpreting them as adoption rates or checks of statistical validity.

| Search target | Feature | Papers |
| --- | --- | ---: |
| Numbered table | `table` | 492 |
| Numbered figure | `figure` | 471 |
| Three long rules without a detected long vertical | `three_rule` | 276 |
| Regression or estimation near a table label | `regression` | 181 |
| Event study or trends near a figure label | `event` | 16 |
| Mechanism or framework near a figure label | `mechanism` | 19 |
| Standard error terminology | `se` | 265 |
| t or z statistic terminology | `tstat` | 68 |
| Confidence interval terminology | `ci` | 143 |
| Statistical note terminology | `note` | 272 |

## Trace a measurement to the page

Links go to the source. Count from PDF page 1, including repository covers. Compare SHA-256 values before checking a page on a site that may replace files.

- `event` · Journal of Demographic Economics · [The effects of deferred action for childhood arrivals on labor market outcomes](https://doi.org/10.1017/dem.2025.5) · [PDF p. 21](https://www.cambridge.org/core/services/aop-cambridge-core/content/view/FA260F3A19BCF91E476123951561E5FC/S2054089225000057a.pdf/div-class-title-the-effects-of-deferred-action-for-childhood-arrivals-on-labor-market-outcomes-div.pdf#page=21)
- `mechanism` · Financial Innovation · [Fintech platforms: Lax or careful borrowers' screening?](https://www.econstor.eu/handle/10419/237289) · [PDF p. 8](https://www.econstor.eu/bitstream/10419/237289/1/1765196701.pdf#page=8)
- `three_rule` · Quantitative Economics · [A Unified Empirical Framework to Study Neighborhood Segregation](https://www.econometricsociety.org/publications/quantitative-economics/2025/07/01/A-Unified-Empirical-Framework-to-Study-Neighborhood-Segregation) · [PDF p. 9](https://www.econometricsociety.org/publications/quantitative-economics/2025/07/01/A-Unified-Empirical-Framework-to-Study-Neighborhood-Segregation/file/quan200387.pdf#page=9)
- `regression` · Journal of Financial and Quantitative Analysis · [Labor Market Power and Financial Leverage: Evidence from Online Job Postings](https://doi.org/10.1017/s0022109025101816) · [PDF p. 11](https://www.cambridge.org/core/services/aop-cambridge-core/content/view/33E5AE015405A3B5AECC992B04CF65E1/S0022109025101816a.pdf/div-class-title-labor-market-power-and-financial-leverage-evidence-from-online-job-postings-div.pdf#page=11)

Use the submission guide, editorial instructions and author template for manuscript preparation. Mind maps are a planning tool. This study does not estimate their frequency in journal articles.
