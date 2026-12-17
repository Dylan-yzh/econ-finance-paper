# 白底矢量图

Python 3.10+ 标准库即可运行。以下从技能根目录调用，输入均为模拟示例。输出指定新的 .svg 文件。

    python scripts/figures.py event assets/event.csv --columns 2 --xlabel 相对期 --ylabel 系数 -o event.svg
    python scripts/figures.py diagram assets/mechanism.json -o mechanism.svg
    python scripts/figures.py diagram assets/flow.json -o flow.svg
    python scripts/figures.py diagram assets/mindmap.json -o mindmap.svg

事件图输入为 UTF-8 CSV，列 period,estimate,lo,hi，选填 panel、kind。估计行给实际系数和区间端点，不假设对称。kind 为 base 的行是归一化参照期，估计为零或空，两个端点均留空。missing 行所有数值留空，不能补零。--base 可指定数据中已列出的基期。--categorical 以输入顺序等距处理非数值时期。--columns 取 1 或 2。图注交代时间频率、区间类型、参照期含义、聚类和样本。不得把 95% 逐点区间标成同时置信带。

机制图和流程图按 JSON 树输入。direction 为 LR 或 TB，root 对象中提供 label，children 为子节点数组，可在子节点以 style 为 dashed 标出另一种路径。outcome 为可选的汇合结果节点。参考三个 JSON 样例的实际写法。标签以换行划分语义，保持简短。树适合层次分支，复杂交叉边、反馈环需要另绘，不能用分支替代因果逻辑。

从末端分支连接到共同结果时，连线沿用该分支末端的线型和箭头设置。若在 outcome 中指定 style 或 arrow，对应设置对所有汇入线生效。

宽度用 --width-mm 调整。渲染后按成稿宽度检查标签遮挡、符号缺失、图内外单位及灰度效果。需要 Word 嵌图时可用本地 SVG 渲染器生成 300 至 600 dpi PNG 并同时交付矢量源。
