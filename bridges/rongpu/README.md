# 茸浦大桥 · Rongpu Bridge · V5

![茸浦大桥晴天航拍视角](preview.png)

黄浦江上游新建的茸浦大桥，是黄浦江首座悬索桥。以公开建成照片、桥形资料及真实地理数据为参照，重建双塔自锚式悬索桥、黄埃色窗花结构，从18公里遥感背景到桥面、江岸、村落的近景细部。

| 视角 | 说明 |
| :--- | :--- |
| [全景航拍](preview.png) | 主桥、引桥、真实地理对齐的江面与周边地物 |
| [中景江岸](riverbank.png) | 桥身、江岸林带、货船尾流与低层村落 |
| [桥面近景](detail.png) | 实际扫描沥青、桥塔材质、栏杆连接件及标线 |
| [建筑特写](architecture.png) | 真实屋瓦扫描纹理、玻璃、墙面风化、檐沟与排水 |

![中景江岸和村落](riverbank.png)

![桥面与塔柱近景](detail.png)

![住宅建筑近景](architecture.png)

## 下载与编辑

独立大场景不放入 Git 源码树，也不替换既有七桥全线沙盘。

- [Blender 完整可编辑工程及许可（ZIP）](https://github.com/Jay1023CN/huangpu-bridges/releases/download/rongpu-v5.0/rongpu-v5-scene.zip)
- [地理数据、精修源码、真实扫描材质与许可](https://github.com/Jay1023CN/huangpu-bridges/releases/download/rongpu-v5.0/rongpu-v5-source-data.zip)
- [下载校验 SHA256](https://github.com/Jay1023CN/huangpu-bridges/releases/download/rongpu-v5.0/SHA256SUMS.txt) · [发布页](https://github.com/Jay1023CN/huangpu-bridges/releases/tag/rongpu-v5.0)

Blender 4.3.2 解压打开 `rongpu-v5.blend`，按场景中的 A（航拍）、B（江岸）、C（桥面）、F（屋顶与建筑）切换相机。文件采用米制实尺、完整内嵌材质；本次独立全域场景没有提供 GLB，宜先确认内存、渲染资源后打开。四张1920×1080画面均为同一三维场景实际 Cycles 路径追踪渲染。

## 第五轮精修

- 16 种桥梁专用材质、443 处代表性栏杆连接件与路面细节，保留原有桥梁主体几何。
- 17 种屋顶、10 种墙面、4 种基础表面处理；院落道路、种植花坛、玻璃与细小风化。保留 GIS 推估的屋址位置。
- 四艘货船的渐散尾流、非周期水面微波、河岸扫描植被及不同尺度的真实地物近似。

## 真实性与许可

**这是效果重建，不是实拍、测绘、摄影测量或3DGS。** 方案按实际 OpenStreetMap 河岸和道路与 2025-12-18 Copernicus Sentinel-2 10m 影像约束，住宅结构、高程、船舶状态、路况与天气属于估计；仍可看出三维渲染痕迹，不宜用于工程或现实通行决策。

© OpenStreetMap contributors ([ODbL 1.0](https://www.openstreetmap.org/copyright)); **Contains modified Copernicus Sentinel data 2025**. 原创模型和画面原创部分 CC BY 4.0，署名 Jay；原创建模脚本 MIT。Poly Haven、ambientCG CC0 材质和 Noto CJK OFL 字体分别保持原许可。完整来源、授权和可获取的衍生地理数据库见 [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md)。

**English:** A physically rendered, GIS-referenced reconstruction of Rongpu Bridge and its surroundings, not a surveyed or photographic 3D scan. The separate release includes the editable scene, source/data and attribution. Original artwork CC BY 4.0 (Jay); OSM-derived geographic data ODbL 1.0, Sentinel data and third-party assets retain their original licenses.
