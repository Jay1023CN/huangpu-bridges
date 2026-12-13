# 闵浦三桥（昆阳路越江大桥）

[江面全景](preview.jpg) · [江上慢行道与电梯](detail.jpg) · [BLEND](minpu3.blend) · [GLB](minpu3.glb)

主桥 540 米，主跨为两个 220 米跨，28 米宽的车行道下方，两侧各悬挑一条慢行通道。桥名竖排在中央分隔带的独立题字碑上。红绿分色路面、四组共十六部电梯和遮阳格栅独立建模。图案、灯具、轿厢位置均作示意。
[主桥设计资料](https://csdqyfh.ijournals.cn/csdqyfh/article/pdf/240488)


## 模型和重建

模型采用米制实尺。BLEND 保留分件和可编辑的桥体材质，GLB 可直接导入。图版使用独立滨江场景，公开文件不附完整地理模型或原始地图。

在仓库根目录，以 Blender 4.3.2 生成：

```sh
blender -b --factory-startup --python-exit-code 1 \
  -P bridges/build_minpu.py -- build/minpu3 minpu3
```

桥名字形可通过 `--font=/path/to/NotoSansCJK-Regular.ttc` 指定本地 Noto Sans CJK Regular。

## 图版与素材

全景与局部均为 Blender Cycles 三维渲染，不是现场照片。河面轮廓与部分地物基于 [© OpenStreetMap contributors](https://www.openstreetmap.org/copyright)，ODbL。远景厂房、植被、楼高、车辆与船迹为情景补充，不反映实时交通或工程实测。天光来自 Poly Haven 的 [Wasteland Clouds (Pure Sky)](https://polyhaven.com/a/wasteland_clouds_puresky)，铺装为 [Concrete Pavement 02](https://polyhaven.com/a/concrete_pavement_02)，近岸树木为 [Tree Small 02](https://polyhaven.com/a/tree_small_02)，均为 CC0。桥名字形使用 Noto Sans CJK，遵循 SIL OFL 1.1，字形不是手书题字原迹。

江面全景改为中央索面正视角，展示桥塔、电梯井和两岸连接。场景船为自建的短船身工程艇，并非实地船只测绘。
