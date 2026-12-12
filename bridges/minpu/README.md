# 闵浦大桥

[江面全景](preview.jpg) · [双层公路与钢桁架](detail.jpg) · [BLEND](minpu.blend) · [GLB](minpu.glb)

两层都是公路。上层八车道，下面六车道，站在岸边能看见两层间约 9 米高的 N 形钢桁。主桥 1,212 米，主跨 708 米，上层结构宽 43.6 米、下层 28 米。检修廊、排水管和爬梯为示意。
[主桥施工技术](https://www.tunnelling.cn/PLibrary/PLibraryTechnicalDetail.aspx?Tech=133)


## 模型和重建

模型采用米制实尺。BLEND 保留分件和可编辑的桥体材质，GLB 可直接导入。图版使用独立滨江场景，公开文件不附完整地理模型或原始地图。

在仓库根目录，以 Blender 4.3.2 生成：

```sh
blender -b --factory-startup --python-exit-code 1 \
  -P bridges/build_minpu.py -- build/minpu minpu
```

桥名字形可通过 `--font=/path/to/NotoSansCJK-Regular.ttc` 指定本地 Noto Sans CJK Regular。

## 图版与素材

全景与局部均为 Blender Cycles 三维渲染，不是现场照片。河面轮廓与部分地物基于 [© OpenStreetMap contributors](https://www.openstreetmap.org/copyright)，ODbL。远景厂房、植被、楼高、车辆与船迹为情景补充，不反映实时交通或工程实测。天光来自 Poly Haven 的 [Wasteland Clouds (Pure Sky)](https://polyhaven.com/a/wasteland_clouds_puresky)，铺装为 [Concrete Pavement 02](https://polyhaven.com/a/concrete_pavement_02)，近岸树木为 [Tree Small 02](https://polyhaven.com/a/tree_small_02)，均为 CC0。桥名字形使用 Noto Sans CJK，遵循 SIL OFL 1.1，字形不是手书题字原迹。
