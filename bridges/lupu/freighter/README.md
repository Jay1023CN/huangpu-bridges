# 黄浦江散货船
独立的米制船模。按黄浦江常见散货船做可视化复原，约 99 米长，不对应一条特定实船或登记号。船艏上扬、船尾收窄；甲板上有分段舱盖、锚机、系泊柱，驾驶舱外做了护栏、舷梯和通风格栅。

[Blender 源工程](freighter.blend) · [GLB](freighter.glb)

[![散货船船艏、分段舱盖和驾驶台](bow.jpg)](bow.jpg)

BLEND 保留磨损、锈色和金属粗糙度材质；GLB 用基础色，适合导入其他场景。模型的 Z=0 是展示用水线，江水和尾流只在渲染场景中，不在模型文件内。

形态参考：[上海市交通委宣传展示中心：黄浦江上的散货船](https://sghexport.shobserver.com/html/baijiahao/2024/08/19/1406023.html) · [Anderson Wei：卢浦桥下的实际行船](https://www.pexels.com/photo/shanghai-lupu-bridge-with-cargo-ship-on-huangpu-river-34808344/)。未使用参考照片作为贴图。

从仓库根目录重建（Blender 4.3.2）：
```sh
blender -b --factory-startup --python-exit-code 1 \
  -P bridges/lupu/freighter/export.py -- build/freighter
```
