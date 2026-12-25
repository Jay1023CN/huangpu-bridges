# 茸浦大桥 V5 · 权利与素材来源 / Asset & data notices

## 本项目的原创部分 / Original work
作者署名沿用仓库 **Jay**。原创模型几何、程序生成物、场景布局及四张渲染图的原创部分采用 [Creative Commons Attribution 4.0 International (CC BY 4.0)](https://creativecommons.org/licenses/by/4.0/)；自主编写的 Python 代码采用 [MIT](https://github.com/Jay1023CN/huangpu-bridges/blob/main/LICENSE)。这些许可不改变以下各项第三方材料、数据、字体、原桥设计或商标的权利。未声明实际桥梁设计权利，也不提供工程图纸或实测数据。

## OpenStreetMap / ODbL 地理数据库
**© OpenStreetMap contributors** — [copyright](https://www.openstreetmap.org/copyright). [Open Database License (ODbL) 1.0](https://opendatacommons.org/licenses/odbl/1-0/)，许可原文随附 `licenses/ODbL-1.0.html`。本次发布的独立 `rongpu-v5-source-data.zip` 提供实际来源数据库及变更：`source/osm-local.xml` 来源于官方 [Map API](https://api.openstreetmap.org/api/0.6/map?bbox=121.214,30.948,121.248,30.978)，含当地河岸、水域、道路、用地边界。保留 `source/geo.json`、`geo-height.npy`、`geo-shore-distance.npy`、`geo-water.npy`、`geo-shore.png`、`placements.json` 以及 `far-water-mask.npy`、涉及 OSM 的遥感融合地理数据和完整处理脚本 `geo_data.py`、`placements.py`、`build_geo_scene.py`、`physical_environment.py`、`landscape_sunny.py`、`far_water_mask.py`、`far_scene_upgrade.py`、`v5_water_land.py` 等；上述 OSM 数据及其地理数据库衍生部分以 ODbL 1.0 提供（不将独立原创艺术、Sentinel影像或 CC0 材质重新许可为 ODbL）。
- 原点 WGS84 121.23045259195763°E, 30.962772638016734°N；源数据 XML 保留元素原始时间戳。投影采用 UTM 51N（EPSG:32651）和本地桥轴旋转，详细数据 `geo.json`。桥岸轮廓以真实地理位置为参照，非测绘原图，地形高度为近似。
- 公开渲染图、可编辑模型及衍生数据库均标注来源。ODbL 数据下载位于同一 [Release](https://github.com/Jay1023CN/huangpu-bridges/releases/tag/rongpu-v5.0)，免费获取。真实资料用于结构与位置参考；用户可自由下载地理数据库、全部变更与生成脚本。

## Copernicus Sentinel-2 (2025) / 遥感影像
**Contains modified Copernicus Sentinel data 2025.** 原始观测 2025-12-18 Sentinel-2 L2A `S2B_51RUQ_20251218_0_L2A`，由 [Element 84 Earth Search AWS Open Data](https://earth-search.aws.element84.com/v1/collections/sentinel-2-l2a/items/S2B_51RUQ_20251218_0_L2A) 提供。授权依据 [Copernicus Sentinel data license](https://cds.climate.copernicus.eu/licences/ec-sentinel)。使用 UTM 局部 10m RGB 图、8m/10m 重采样、近场7.2km及外场18×18km的颜色/屋顶和水体分布估算。源包含 `earthsearch.json`、`satellite-meta.json`、`satellite-far-meta.json`、`sentinel-rgb.*`、`sentinel-far-rgb.npy`、`geo-albedo.png`、`geo-far-albedo.png`、`geo-field-detail.png`、`far-roofs*.json`、采样处理代码。授权覆盖数据利用与修改，并保留上文告知；不表示 ESA/EU 或数据供应方认可该模型。单栋房屋立面、位置/高度、交通和实际日期的光影并未从遥感辨认出来。

## CC0 实际扫描素材 / CC0 scans
[Poly Haven CC0 license](https://polyhaven.com/license)。完整 `.blend` 内嵌材料和独立扫描树/草原型来自以下资产；对应下载元信息、V5原始图及变换代码位于 source-data release。原有旧版环境光源亦保留为内嵌资料。
- [kloofendal_43d_clear_puresky](https://polyhaven.com/a/kloofendal_43d_clear_puresky) — CC0
- [belfast_sunset_puresky](https://polyhaven.com/a/belfast_sunset_puresky) — CC0
- [concrete_wall_007](https://polyhaven.com/a/concrete_wall_007) — CC0
- [clean_asphalt](https://polyhaven.com/a/clean_asphalt) — CC0
- [concrete_pavement_02](https://polyhaven.com/a/concrete_pavement_02) — CC0
- [river_small_rocks](https://polyhaven.com/a/river_small_rocks) — CC0
- [brown_mud](https://polyhaven.com/a/brown_mud) — CC0
- [muddy_tracks](https://polyhaven.com/a/muddy_tracks) — CC0
- [grass_ground](https://polyhaven.com/a/grass_ground) — CC0
- [leafy_grass](https://polyhaven.com/a/leafy_grass) — CC0
- [dirt_aerial_02](https://polyhaven.com/a/dirt_aerial_02) — CC0
- [grass_bermuda_01](https://polyhaven.com/a/grass_bermuda_01) — CC0
- [grass_medium_01](https://polyhaven.com/a/grass_medium_01) — CC0
- [island_tree_02](https://polyhaven.com/a/island_tree_02) — CC0
- [tree_small_02](https://polyhaven.com/a/tree_small_02) — CC0
- [asphalt_07](https://polyhaven.com/a/asphalt_07) — CC0
- [concrete_floor_03](https://polyhaven.com/a/concrete_floor_03) — CC0
- [blue_metal_plate](https://polyhaven.com/a/blue_metal_plate) — CC0
- [concrete_wall_006](https://polyhaven.com/a/concrete_wall_006) — CC0
- [roof_tiles_14](https://polyhaven.com/a/roof_tiles_14) — CC0

[ambientCG CC0 license](https://docs.ambientcg.com/license/): [Grass001](https://ambientcg.com/view?id=Grass001), [Grass004](https://ambientcg.com/view?id=Grass004), packed 1K color scans.

## 字体 / Font
模型含已内嵌的 Noto Serif CJK Bold TTC 字体，用于可编辑桥名字形；原形字体版权和全文 SIL Open Font License 1.1 随附 `licenses/OFL-1.1-Noto-CJK.txt`，上游 [Noto CJK Serif](https://github.com/notofonts/noto-cjk/tree/main/Serif)；字形渲染不代表原桥题字拓印。

## 新闻/公开建筑资料仅视觉参考 / Reference only
- [上海市人民政府 · 茸浦大桥](https://www.shanghai.gov.cn/nw4411/20261224/9169e3d985e049b897f638a727a6c2b4.html?siteId=1)
- [澎湃新闻 · 茸浦大桥公开建成照片](https://www.thepaper.cn/newsDetail_forward_34778153)
- [上海发布 · 桥梁规划](https://www.thepaper.cn/newsDetail_forward_7339884)
- [上观新闻 · 建桥报道](https://www.jfdaily.com/sgh/detail?id=4118195)
- [松江区规划公开资料](https://www.songjiang.gov.cn/zmhd/004002/20260702/fe20c37d-1acd-4fe1-91a9-9e3d938d8686.html)
- [上海市住建委 · 工程介绍](https://zjw.sh.gov.cn/gzdt/20200708/c347d6733ed542e18be4e21b6e042839.html)

上述报道中的照片、原图及设计文件未复制、未打包，不属于本项目许可。图像输出是真实 Cycles 三维渲染，而非相机实拍、摄影测量或 AI 替换合成。
