# 图表页码复核 / Checking the locators

[复核清单 / Audit rows](audit.csv) · [中文统计](report-cn.md) · [English results](report-en.md)

每刊在首次开发检查使用的两篇之外，按刊内固定顺序取第一篇同时检出表和图的论文。独立复核者查看 51 篇中的 97 个不同页面，5 篇的表和图指向同页。判断标准是指定页上能否看到相应对象。没有检查它是否为文中第一张，也没有以此估计全库查全率、分类准确率、三线表或事件研究识别率。

| 修正前 / Before fix | 论文 / Papers | 有表 / Table present | 有图 / Figure present |
| --- | ---: | ---: | ---: |
| 中文 | 16 | 16 | 16 |
| English | 35 | 34 | 35 |
| 合计 / Total | 51 | 50 | 51 |

唯一误判来自 *Health Economics* 的 [原文](https://www.econstor.eu/handle/10419/233686)。第 18 页是正文中的表格引用。程序未识别字母间留空的表题和图题。修正后重新测量全部 1,000 篇。该文在原 PDF 第 6 页有表、第 7 页有图，已经复看。对照表保留修正前的定位和判断，并单列现版页码。修正涉及 8 篇的图表相关字段。修正后使用过这组样本，不能再当作独立验证。

One paper per journal was chosen in deterministic within-journal order, requiring detections for both tables and figures and excluding two earlier development checks per journal. The reviewer inspected 97 distinct pages across 51 articles. Five papers shared a page for the two checks. This measures whether the indicated page contained the object. It does not test first occurrence, missed objects, topical subtypes or the entire corpus.

One table target referred to a prose mention on PDF page 18. Recognizing widely spaced letters in headings corrected it to page 6 and changed the first figure location to page 7. Both pages were checked again. All papers were remeasured and eight had changes to figure or table fields. The CSV preserves the original checks and the release locators separately. These papers are no longer independent validation for the revised detector.
