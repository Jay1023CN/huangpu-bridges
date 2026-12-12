<div align="center">

[![卢浦大桥实景重建：从黄浦江水面看钢拱、来船与两岸](bridges/lupu/preview.jpg)](bridges/lupu/preview.jpg)

# 把黄浦江搬上桌

**HUANGPU BRIDGES · 七座桥的 Blender 模型图鉴**

从昆阳路越江大桥的慢行道，到卢浦的拱顶步道，再到南浦的盘旋引桥。<br>
沿着黄浦江由上游往下游走，看看七座桥怎样用不同的结构跨过同一条江。

**[选一座桥](#沿江索引)**　·　[看卢浦实景重渲](#卢浦实景重渲)　·　[看构件近景](#走近看)　·　[重新生成模型](#重建与校验)

<sub>7 座单桥 · Blender 工程 + GLB · 造型参考和校验记录随仓库公开</sub>

</div>

## 沿江索引

[![闵浦三桥、闵浦二桥、闵浦大桥、徐浦、卢浦和杨浦的 Blender 渲染，按上游至下游排列](media/huangpu-six-bridges.jpg)](media/huangpu-six-bridges.jpg)

<sub>上图为六座新增桥的模型渲染。南浦可看[首发桌模全景](media/nanpu-preview.jpg)和下方匝道近景；卢浦最新版见实景重渲。</sub>

| 上游 → 下游 | 值得放大的地方 | 打开模型 |
| :--- | :--- | :--- |
| **01 闵浦三桥** · 昆阳路越江大桥 | 索落在桥面中央，两侧可以看慢行道、护栏和电梯。 | [BLEND](bridges/minpu3/minpu3.blend) · [GLB](bridges/minpu3/minpu3.glb) · [全景](bridges/minpu3/preview.jpg) · [桥下慢行道](bridges/minpu3/detail.jpg) · [说明](bridges/minpu3/README.md) |
| **02 闵浦二桥** | 上层走汽车，下层走地铁。放大钢桁架，可以看到轨道和六节 5 号线列车。 | [BLEND](bridges/minpu2/minpu2.blend) · [GLB](bridges/minpu2/minpu2.glb) · [全景](bridges/minpu2/preview.jpg) · [下层列车](bridges/minpu2/detail.jpg) · [说明](bridges/minpu2/README.md) |
| **03 闵浦大桥** | 同为双层桥，两层都走汽车。侧看是连续的 N 形钢桁架，底下还能找到横梁和加劲肋。 | [BLEND](bridges/minpu/minpu.blend) · [GLB](bridges/minpu/minpu.glb) · [全景](bridges/minpu/preview.jpg) · [双层钢桁](bridges/minpu/detail.jpg) · [说明](bridges/minpu/README.md) |
| **04 徐浦大桥** | 从 A 形塔沿斜拉索往下看，可以找到索接入桥面的锚套。 | [BLEND](bridges/xupu/xupu.blend) · [GLB](bridges/xupu/xupu.glb) · [全景](bridges/xupu/preview.jpg) · [过桥视角](bridges/xupu/detail.jpg) · [塔间题字](bridges/xupu/portal.jpg) · [说明](bridges/xupu/README.md) |
| **05 卢浦大桥** | 两片拱肋向内倾斜，吊杆从拱上挂住桥面。拱顶的步道和平台也单独建了。 | [BLEND](bridges/lupu/lupu.blend) · [GLB](bridges/lupu/lupu.glb) · [江面全景](bridges/lupu/preview.jpg) · [拱肋近景](bridges/lupu/detail.jpg) |
| **06 南浦大桥** | 浦西匝道一边转弯一边爬升，接上两座 H 形塔之间的主桥。 | [BLEND](bridges/nanpu/nanpu.blend) · [GLB](bridges/nanpu/nanpu.glb) · [全景](bridges/nanpu/preview.jpg) · [题字与索面](bridges/nanpu/detail.jpg) · [浦西盘旋引桥](bridges/nanpu/spiral.jpg) · [说明](bridges/nanpu/README.md) |
| **07 杨浦大桥** | 菱形塔脚向上合拢；再往上能看到独立的塔冠、塔侧检修细节和成扇展开的斜拉索。 | [BLEND](bridges/yangpu/yangpu.blend) · [GLB](bridges/yangpu/yangpu.glb) · [全景](bridges/yangpu/hero.jpg) · [桥名与锚具](bridges/yangpu/detail.jpg) · [说明](bridges/yangpu/README.md) |

**怎么选格式？** 想在 Blender 里编辑网格和材质，下载 **BLEND**。想导进自己的场景，选 **GLB**；它不含摄影棚灯光或展示底座。

**拼到同一个场景时先统一比例。** 南浦、卢浦、徐浦的公开文件是 **1:100** 桌模；杨浦和闵浦三座桥的 GLB 是 **米制实尺**。统一成实尺场景时，把前三座 GLB 放大 100 倍。仓库提供单桥模型，不包含河道底图、桥位坐标或完整沙盘。

## 卢浦实景重渲

<div align="center">
<a href="bridges/lupu/preview.jpg"><img src="bridges/lupu/preview.jpg" width="46%" alt="卢浦大桥江面视角，带钢拱、两岸和船"></a>
<a href="bridges/lupu/detail.jpg"><img src="bridges/lupu/detail.jpg" width="46%" alt="卢浦大桥斜向桥面近景，展示题字、钢拱和吊杆"></a>
</div>

从水面看主跨，顺着近船的吃水线看船身和尾流。云来自同一张天光 HDR，水面的倒影也由它照亮。公开 Blender 工程含桥、船与可编辑的展示场景；GLB 只保留桥和接线。渲染所用私人地理场景未公开。

[船身与水线近景](bridges/lupu/waterline.jpg) · [上一轮同机位对照](media/lupu-bank-comparison.jpg) · [实拍参考与重渲命令](bridges/lupu/README.md)

## 走近看

<div align="center">
<a href="media/readme/nanpu-spiral.jpg"><img src="media/readme/nanpu-spiral.jpg" width="46%" alt="南浦大桥浦西螺旋引桥近景"></a>
<a href="bridges/yangpu/detail.jpg"><img src="bridges/yangpu/detail.jpg" width="46%" alt="杨浦大桥桥塔、斜拉索和桥面近景"></a>
<br>
<sub>左：南浦 · 浦西盘旋引桥　｜　右：杨浦 · 桥塔与索面</sub>
</div>

<div align="center">
<a href="bridges/minpu/detail.jpg"><img src="bridges/minpu/detail.jpg" width="46%" alt="闵浦大桥上下层公路和钢桁架近景"></a>
<a href="bridges/minpu2/detail.jpg"><img src="bridges/minpu2/detail.jpg" width="46%" alt="闵浦二桥下层轨道与列车近景"></a>
<br>
<sub>左：闵浦大桥 · 两层都走汽车　｜　右：闵浦二桥 · 列车从下层穿过</sub>
</div>

点图可看原尺寸。当前卢浦封面和这里的近景是 Blender 渲染。

## 重建与校验

桥体从参数化脚本生成：桥面、塔、拱肋、拉索和桁架按部件建模。主跨等结构尺寸有资料可查，周边场景、部分连接件和车辆做了展示性简化。

在仓库根目录运行。以下用 **Blender 4.3.2** 验证过：

```sh
# 读取同目录中的主桥种子网格，生成南浦 BLEND 和 GLB
blender -b --factory-startup --python-exit-code 1 \
  --python bridges/nanpu/build.py -- build/nanpu

# 检查七个 GLB 的封装，再实际导入 Blender
python3 scripts/verify_glb.py
blender -b --python-exit-code 1 --python scripts/reimport_glb.py -- bridges/*/*.glb
```

[其余六座桥的重建命令与结构资料](bridges/DETAILS.md) · [七桥回读记录](bridges/validation.json) · [文件校验值](SHA256SUMS) · [南浦首发 v0.1.0](https://github.com/Jay1023CN/huangpu-bridges/releases/tag/v0.1.0)

<sub>七个 GLB 均已重新导入 Blender。记录含网格数、三角面数和模型尺寸范围；模型不作测绘、施工或结构分析依据。</sub>

## 许可与引用

代码采用 [MIT](LICENSE)。自制模型和模型渲染的原创部分采用 [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)，使用时请署名 **Jay**，改作请注明修改。详见[素材与许可范围](ASSETS.md)；仓库不附参考照片、Hi3D 导出或 OpenStreetMap 底图。

> Huangpu Bridges / 把黄浦江搬上桌 · Jay · CC BY 4.0

**English:** Seven independently downloadable 3D models of bridges over Shanghai’s Huangpu River. The [upstream-to-downstream index](#沿江索引) links to editable Blender projects and GLBs. The files use two different scales, as noted above. The full river atlas is not included.

<div align="center">
<sub>HUANGPU BRIDGES　/　SHANGHAI　/　JAY</sub>
</div>
