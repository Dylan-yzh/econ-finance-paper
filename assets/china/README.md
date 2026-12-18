# 中国地图 · China map layers

[外交部原图发布页，2026 年 7 月 22 日](https://www.mfa.gov.cn/ziliao_674904/zgdt/202607/t20260722_11989560.shtml) · [横版原图下载](https://www.mfa.gov.cn/ziliao_674904/zgdt/202607/P020260722590998526390.JPG) · [本地原图](GS-2021-5448.jpg) · [地区代码与图上位置](anchors.json)

**中国地图对开横版，审图号 GS(2021)5448号，自然资源部监制。** 原图比例尺 1∶7 400 000，右下角南海诸岛附图 1∶14 800 000。原件含国界、省级行政区界、台湾岛、海南岛、钓鱼岛、赤尾屿及南海诸岛。原图由外交部提供，文件未剪裁、未改色、未重新编码。地图原件和第三方资料不适用本项目的 MIT 许可。

![自然资源部监制的中国地图原图，GS(2021)5448号](GS-2021-5448.jpg)

省域或市域填色请用 [draw_china_area 与全国 GeoJSON](areas.md)。下列点图可独立运行，无需另备面数据。

## 两种统计口径

| 用途 | 输入 | 绘制方式 |
| --- | --- | --- |
| 省级行政区 | [map.json](../exhibits/cn/map.json) | 34 个省级行政区，以省级行政中心定位 |
| 地级市 | [map-city.json](../exhibits/cn/map-city.json) | 293 个地级市，以地级市行政中心定位。三沙市标在南海诸岛附图中 |

两种层级都用同一张全国全图。地级市口径不混入直辖市、自治州、盟、地区、省直管县级单位等，样本范围不改变底图范围。行政中心的符号颜色表示数值档位。原图的行政区底色不表示投资率。点的大小仅随可用空间调整，不能用于比较数值。原图图例没有提供逐市的完整市域面界，工具不推测市界。

### 生成本地草图

在仓库根目录执行，两个示例分别使用各自的模拟数据。图中“缺失不绘点”仅指专题符号，官方原图的行政中心标记仍保留。

```sh
python -I -B -X utf8 scripts/exhibits.py cn assets/exhibits/cn/map.json -o province.svg
python -I -B -X utf8 scripts/exhibits.py cn assets/exhibits/cn/map-city.json -o city.svg
python -I -B -X utf8 assets/exhibits/verify.py
```

在 MCP 中先调用 `create_cn_paper`，再向 `draw_map` 传入生成目录下的 `map.json` 或 `map-city.json` 和新的 SVG 路径。目录下的 `china-codes.json` 是代码查找表。

1. 复制输入，设置 `kind` 为 `map`、`basemap` 为 `china`、`level` 为 `province` 或 `city`。替换标题、单位、说明和全部模拟值。
2. 在 `values` 中用六位字符串代码匹配。按 [天地图行政区划](https://cloudcenter.tianditu.gov.cn/administrativeDivision)的[地区目录](https://cloudcenter.tianditu.gov.cn/api/portal/region/menu)核对名称与代码。历史面板须自行核对年份和区划调整。传错层级、未知代码、重复 JSON 键会报错。缺键和 `null` 不加符号，零值正常分档。
3. `breaks` 填 1–4 个递增分界点，恰在边界的值进入较高一档。浏览器单独打开 SVG，放大到城市密集区，悬停查看名称、代码和值。可在矢量编辑器隐藏 `observations` 图层，对照下方的完整原图。底图是嵌入的 JPEG，专题标记是矢量对象。
4. 对照原图核查边界、附图、地名、图例和审图号。**公开发布新专题图前须另行送审，不得沿用原图审图号。** 参见[上海市规划和自然资源局用图说明](https://ghzyj.sh.gov.cn/hyxw/20230222/c97d40c87fc84a0f8cd414a6bf2b8fb9.html)。公开示例展示原件，本地生成的叠加图只供内部核对。

## 核验记录

- 原图为 10,336 × 7,257 像素，8,487,286 字节。SHA-256 为 `bddee5487ab15591f9f3b4c83dd35bc6fde077390dcb9b6ca8aeec7807c1ef74`。
- `anchors.json` 每项保存名称、原图从左至右的像素位置及从上至下的像素位置。依据图例定位行政中心，逐项核对标注。坐标只用于这一张图，不能解释为经纬度或用于其他图幅。
- 离线测试逐字节比较原件和输出内嵌的底图，核对图幅比例、点位总数、三沙附图位置、数据档位、缺失与零值、密集区符号间距和跨层级拒绝。程序校验不能替代地图审核。

## English

The Ministry of Foreign Affairs hosts the complete landscape sheet supervised by the Ministry of Natural Resources. GS(2021)5448 applies only to the unmodified original. The original map is outside the MIT license. Both templates use symbols at administrative seats, with separate codes for 34 provincial units and 293 prefecture-level cities. The official sheet supplies no complete set of municipal polygons. The inset locates Sansha. Use the Chinese inputs above with `en` for English captions after translating your own labels. Chinese map lettering stays intact. Generated layers are local drafts and require separate review before publication.
