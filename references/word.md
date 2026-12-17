# 新建 Word 与核对

在技能目录内使用已安装 python-docx 的 Python 3.10+。事先选择不存在的输出名。Word 排版脚本对原稿不作就地修改。

    python scripts/journal.py build assets/paper.json -o demo.docx
    python scripts/journal.py check demo.docx --spec assets/paper.json

输入为 UTF-8 JSON，顶层 title 是文档属性，header 是可选短页眉，blocks 为有序数组。可选 style 中 body、leading、table 为磅值，latin、cjk、heading_font 为字体。例见 ../assets/paper.json。输入与图片目录由使用者控制，拒绝读取范围外的图片。每个块有 type。

- title、sub、h1、h2、p、lead、note、ref 另含 text。lead 可选 label。ref 允许附公开的 http 或 https 地址，文字成为可点击条目。page 令下一段另起一页。段落可用 leading 改行距。
- eq 的 text 为简洁的 Word 数学式，支持拉丁或希腊字母后接 _{it}、^{2} 等上下标和 Unicode 运算符。复杂多层积分、矩阵、分式请用完整 OMML 另排。此处没有 LaTeX 解析器。
- table 需要 caption、header 与 rows。每个单元格传**显示字符串**，保留尾零、负号和区间。可用换行符拆行。可选 note、列相对宽度 widths、按列的 align 字符串（L/C/R）、字号 size 和 row_height。rules_after 在指定数据行下加细线，keep_rows 指定与下一行不分离的数据行，两者从 1 计数。表头自动跨页重复。长表应按含义拆分，检查页脚和表注。
- figure 需要 path 和 caption，另可加 note、alt 与 width（厘米）。仅在 JSON 所在目录树内提供高分辨率 PNG 或 JPEG。保留 SVG 图源，另渲染供 Word 使用，避免把回归表截图。图内不带总标题。

check --spec 比较逐表单元格、图像内容、图表题注与注释。未给 --spec 时只报告文档结构与 SHA-256。程序不判断回归是否成立，不替代正文、参考文献、渲染或视觉核对。多行表头、复杂脚注等需使用目标模板或直接编辑 OOXML。

顶层 profile 可填 cn（中文默认）或 en（国际英文）。后者采用英文段首缩进、加粗左对齐的章节和图表标题、右侧页码。标题编号、语种、措辞及数据由输入明确提供，脚本不改写数值或翻译。
