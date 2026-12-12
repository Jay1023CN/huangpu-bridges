# 闵浦二桥

[江面全景](preview.jpg) · [下层地铁与上层公路](detail.jpg) · [BLEND](minpu2.blend) · [GLB](minpu2.glb)

一座偏置桥塔，桥面跑汽车，桥下走地铁。38.25、147、251.4 米三跨合计 436.65 米，底层两条轨道均按 1.435 米轨距重建。紫色腰线六节列车、受电弓、转向架和车门是运营示意，不是车辆技术图。
[上海市城市建设设计研究总院](https://www.sucdri.com/case/casedetails-157.html) · [总体与横断面设计](https://www.tunnelling.cn/PLibrary/PLibraryTechnicalDetail.aspx?Tech=138)


## 模型和重建

模型采用米制实尺。BLEND 保留分件和可编辑的桥体材质，GLB 可直接导入。图版使用独立滨江场景，公开文件不附完整地理模型或原始地图。

在仓库根目录，以 Blender 4.3.2 生成：

```sh
blender -b --factory-startup --python-exit-code 1 \
  -P bridges/build_minpu.py -- build/minpu2 minpu2
```

桥名字形可通过 `--font=/path/to/NotoSansCJK-Regular.ttc` 指定本地 Noto Sans CJK Regular。

## 图版与素材

全景与局部均为 Blender Cycles 三维渲染，不是现场照片。河面轮廓与部分地物基于 [© OpenStreetMap contributors](https://www.openstreetmap.org/copyright)，ODbL。远景厂房、植被、楼高、车辆与船迹为情景补充，不反映实时交通或工程实测。天光来自 Poly Haven 的 [Wasteland Clouds (Pure Sky)](https://polyhaven.com/a/wasteland_clouds_puresky)，铺装为 [Concrete Pavement 02](https://polyhaven.com/a/concrete_pavement_02)，近岸树木为 [Tree Small 02](https://polyhaven.com/a/tree_small_02)，均为 CC0。桥名字形使用 Noto Sans CJK，遵循 SIL OFL 1.1，字形不是手书题字原迹。

江面全景保留一段没有船只经过的河面，双层桥与西渡两岸仍沿用同一机位。
