# 中国省域与市域分级设色 / Area maps of China

[行政中心点图与官方原图](README.md) · [省级模拟值](../exhibits/cn/map.json) · [地级市模拟值](../exhibits/cn/map-city.json)

`draw_china_area` 使用本地全国面数据填色。省级口径核对 34 个省级行政区，市级口径核对 293 个地级市。统计值与底图分别输入。工具保留全国范围内的岛屿和境界线，南海诸岛与大陆同幅、同投影。地图不裁切到有数据地区。直辖市、自治州、盟等在市级图中用中性底色标为样本外。样本内缺失用斜纹，零值正常分档。

## 准备边界

优先从[国家地理信息公共服务平台天地图](https://cloudcenter.tianditu.gov.cn/administrativeDivision)选择中国，分别取得全国省级、市级 GeoJSON，核对数据版本、使用条件及研究年份。保存为专用工作区的 `maps/province.geojson` 和 `maps/city.geojson`。不要把数据放入公开仓库。命令行与 MCP 均离线运行，不会自动下载。

输入为全国完整 FeatureCollection，支持 EPSG:4490 经纬度，顺序为经度、纬度。无 crs 时需自行确认同一坐标系。面要素使用 properties.name 和 properties.gb，支持六位代码及前缀 156。原始 Polygon、MultiPolygon、LineString、MultiLineString 要素须保留。境界线名称应为“境界线”。本版针对已核对的全国结构检查岛屿、海上界线、西段境界线和样本外覆盖。检查失败时先核对数据版本和完整性。不得手补断续线、拆拼不同年份的图层或借用审图号。

## 运行

在项目根目录使用 Python 3.10 或以上版本，输出须采用新文件名。

```sh
python -I -B -X utf8 scripts/china_area.py cn assets/exhibits/cn/map.json --boundaries ../maps/province.geojson -o provinces.svg
python -I -B -X utf8 scripts/china_area.py cn assets/exhibits/cn/map-city.json --boundaries ../maps/city.geojson -o cities.svg
python -I -B -X utf8 assets/china/verify_areas.py ../maps
```

MCP 可先调用 `create_cn_paper` 生成示例目录，再调用 `draw_china_area`。输入限定在工作区内，指标 JSON 上限 1 MiB，边界 GeoJSON 上限 16 MiB。

```json
{"profile":"cn","source":"国内示例/map-city.json","boundaries":"maps/city.geojson","output":"市域.svg"}
```

将模拟数据全部替换，核实分母、时点、单位与分界点。支持 1–5 个递增分界点，落在分界点的数值进入右侧一档。使用 150–210 mm 图宽。采用球面阿尔伯斯等积投影，中央经线 105°E，标准纬线 25°N、47°N。SVG 保留六位代码、分档属性、原始边界文件 SHA-256 和悬停说明。图上色块面积不代表样本权重。

## 复现本地验证

另一个经测试的输入来源是 [ggmapcn](https://github.com/Rimagination/ggmapcn#data-sources) 整理的天地图衍生数据。与直接下载的官方原件分开记录。省级 34 个面的坐标与另一份[公开下载记录](https://github.com/realMisakaMikoto/junrei_navi/blob/main/docs/REGION_DATA_PROVENANCE_v0.2.5.md)所对应的文件逐面一致。市级来源尚未与官方原件逐字节核实。

在许可范围内自行取得固定版本的 [China_sheng.rda](https://github.com/Rimagination/ggmapcn-data/blob/9897175474d8120b6ad43c218d2e945b42f5785e/data/China_sheng.rda) 和 [China_shi.rda](https://github.com/Rimagination/ggmapcn-data/blob/9897175474d8120b6ad43c218d2e945b42f5785e/data/China_shi.rda)。可选转换器只读取这两份哈希匹配的文件，保留原坐标和线层，仅需转换时安装 rdata。请在独立环境中运行。

```sh
python -m pip install rdata==1.1.0
python -B -X utf8 assets/china/convert_ggmapcn.py ../originals ../maps
```

| 验证样例 | 全国面要素 | 统计单元 | 样本外 | 线段组 |
| --- | ---: | ---: | ---: | ---: |
| 省级 | 34 | 34 | 0 | 31 |
| 市级 | 375 | 293 | 82 | 137 |

固定样本中的铁门关市（659006）有一个环自交。该市不属地级市统计集合，按样本外显示。没有擅自修复边界。正式使用前须复核数据拓扑和时点。自动检查不能确认所有几何、主权边界和版本均正确。以 `ECON_TEST_MAPS` 环境变量指定两份 GeoJSON 的目录，再运行 `scripts/smoke.py` 可复测真实 MCP 面图生成。缺少文件时默认自测只验证该工具的拒绝路径。

**公开前须另行送审。** [湖北省自然资源厅关于论文行政区划底图的答复](https://zrzyt.hubei.gov.cn/hdjl/lxbj/202608/t20260828_6003342.shtml)说明了数据获取和公开审核程序。仓库不分发第三方面数据或叠加后的专题图。原图审图号与项目 MIT 许可均不覆盖新生成的专题图。

## English

Use `draw_china_area` with a separate national GeoJSON file and the matching six-digit value codes. Select `en` and translate your own title, note and unit. The full sheet retains offshore islands and boundary lines. Neutral areas are outside the statistical universe, hatched areas have missing observations. The city sample excludes municipalities directly under the central government and other non-prefecture-city units. The tested third-party data are derived from Tianditu. Check applicable terms, vintage and topology before use. Local working maps require separate review before public release.
