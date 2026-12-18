# 计量图的论文依据 / Figure-level evidence

以下为按图种定向核对的原文实例。图号对应链接中的版本，页码优先写期刊页码。示例只借用图形表达方法，图中数值、题目、标签和代码另行构造。样本不足以判断哪一种设计最常见。

The entries below identify specific figures, rather than journal-wide prescriptions. The demonstrations use invented values. They do not reproduce the papers’ estimates, figures or artwork. The optional templates reflect editorial decisions. No article files are distributed.

## 1. 多期 DID / Event time

- 齐鹰飞、管鑫（2025），《市场统一如何促进企业吸纳就业？——基于长三角一体化的准自然实验》，《财经研究》第 1 期，[第 40 页图 2](https://qks.sufe.edu.cn/j/PDFFull/A0mV23LAoG-oxi2-ubfy-BrGN-Hde7PejYpyN3.pdf#page=8)。点估计、竖向端帽区间和零线配合政策分界线。原文附近的区间表述有出入，使用时应核对原始输出。模板显式标出参照期和区间种类。
- Sun & Abraham (2021), [Estimating dynamic treatment effects in event studies with heterogeneous treatment effects](https://doi.org/10.1016/j.jeconom.2020.09.006), *Journal of Econometrics* 225. [Author manuscript, Fig. 2, PDF p. 35](https://arxiv.org/pdf/1804.05785#page=35). Two estimators are compared on an event clock. The template uses one supplied series per plot, a hollow reference marker and a simultaneous band in the simulation. The article uses pointwise intervals.

## 2. 平行趋势敏感性 / Sensitivity to deviations

- 齐鹰飞、管鑫（2025），[同文图 3](https://qks.sufe.edu.cn/j/PDFFull/A0mV23LAoG-oxi2-ubfy-BrGN-Hde7PejYpyN3.pdf#page=8)。相对偏离与平滑限制分别作图，原始区间置于敏感性区间左侧。模板用两份输入分别表达两种约束，保持估计对象一致。
- Rambachan & Roth (2023), [A More Credible Approach to Parallel Trends](https://doi.org/10.1093/restud/rdad018), *Review of Economic Studies* 90. [Fig. 5, p. 2585](https://www.jonathandroth.com/assets/files/HonestParallelTrends_Main.pdf#page=31) compares conventional and robust intervals for relative-magnitude restrictions. [Fig. 7, p. 2587](https://www.jonathandroth.com/assets/files/HonestParallelTrends_Main.pdf#page=33) illustrates smoothness. The original estimate is separate from the zero-restriction case. The renderer adds no interval midpoints.

## 3. 安慰剂 / Placebo density

- 刘玉杰、顾江、石志如（2025），《数字化与文化产业高质量发展格局重塑：创新升级与效率变革》，《经济理论与经济管理》第 10 期，[图 2，PDF 第 9 页](https://jjll.ruc.edu.cn/CN/PDF/13684#page=9)。原图呈现 1,000 次随机分配的系数分布与真实估计位置。示例改用 500 个模拟值，图例写出带宽，横轴始终包括主估计。
- Sun Pengbo & Ge Liming (2023), [《税收激励能否提升企业能源效率？——来自增值税结构性改革的经验证据》](https://doi.org/10.16538/j.cnki.jfe.20221116.301), *Journal of Finance and Economics* (财经研究), Fig. 2, PDF p. 9. The placebo distribution is based on 500 assignments. The template explicitly accommodates the observed statistic even when it falls outside the simulated range.

## 4. 合成控制 / Synthetic control

- 徐明（2022），《省际对口支援与农户生活水平提升——基于消费视角的实证检验》，《财经研究》48(2)，[第 143 页图 2、图 3](https://qks.sufe.edu.cn/J/PDFFull/98ea5cc0-e8f5-4dd4-ada2-c53524a9af84.pdf#page=6)。实际与合成路径采用同一量纲，差值图另列。这里实现路径对照，缺期不插值。
- Abadie, Diamond & Hainmueller (2010), [Synthetic Control Methods for Comparative Case Studies](https://doi.org/10.1198/jasa.2009.ap08746), *Journal of the American Statistical Association* 105. [Fig. 2, p. 500](https://economics.mit.edu/sites/default/files/publications/Synthetic%20Control%20Methods.pdf#page=8). A solid observed line, a dashed synthetic line and an intervention marker leave the pre-intervention fit visible. The new example uses a simulated electricity-intensity index.

## 5. 稳健性 / Robustness forest

- Monsees & Schmitz (2025), [The Effect of Compulsory Schooling on Vaccination Against COVID](https://doi.org/10.1002/hec.4929), *Health Economics* 34(4), Fig. 4, p. 649. Horizontal estimates and intervals are grouped by specification changes and sample choices, with a vertical zero reference. The template adds an explicit baseline square and numerical endpoints.
- 模板保留输入顺序，区分模型、样本和推断方式。基准方块是排版选择。仅改变标准误时，估计值应与相应基准一致。

## 6. 异质性与边际效应 / Conditional effects

- 马双、肖翰、李丁、张鹏（2023），《最低工资与异质性人力资本需求：基于招聘网站数据的研究》，《世界经济》第 12 期，[第 111 页图 4](https://pengzhang.weebly.com/uploads/3/1/7/6/31762679/%E4%B8%96%E7%95%8C%E7%BB%8F%E6%B5%8E.pdf#page=20)。工作经验为横轴，效应和置信界随经验变化。模板改用透明区间带，离散分组改用横向点区间。
- Li & Sun (2024), [The Impact of Uncertainty on Investment: Empirical Challenges and a New Estimator](https://doi.org/10.1017/S0022109023000169), *Journal of Financial and Quantitative Analysis* 59(1), Fig. 10, p. 335. The two panels use a solid curve, dashed bounds and a horizontal zero. The example shades the interval between supplied limits and leaves gaps in the reported support.

## 7. 规格曲线 / Specification curve

- Tran (2026, first published online 2025), [The effects of deferred action for childhood arrivals on labor market outcomes](https://doi.org/10.1017/dem.2025.5), *Journal of Demographic Economics* 92, Fig. 8, p. 321. Five panels align estimates for 97 RDD choices with dot matrices. Some extremes were left out of two published panels for display. Our example shows one outcome and preserves all 36 supplied specifications, including ties.
- 两层共用横向列位置。下层每个维度恰有一个选项。保留原 ID 便于回查。区间逐项显示，不能把同向或显著的比例当作联合检验。
