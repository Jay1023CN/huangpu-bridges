<div align="center">

[![把黄浦江搬上桌：南浦盘旋匝道、卢浦散货船、闵浦二桥下层轨道](media/readme/huangpu-cover.jpg)](#七桥相册)

# 把黄浦江搬上桌

**上海七座跨江桥梁 · 可编辑 Blender 工程与 GLB 模型**

从昆阳路的慢行道沿江往下走：经过两座双层桥，穿过徐浦的 A 形塔，看卢浦的双拱和南浦的盘旋引桥，最后到杨浦的红色菱形塔。

**[下载入门素材包](downloads/huangpu-starter-kit.zip)**　·　[七桥相册](#七桥相册)　·　[全部模型](#下载模型)　·　[English](README.en.md)

</div>

## 七桥相册

[![沿黄浦江自上游到下游的七座桥，每座均为三维渲染](media/seven-bridges-photo-gallery.jpg)](media/seven-bridges-photo-gallery.jpg)

| 上游 → 下游 | 画面里看什么 | 原尺寸 |
| :--- | :--- | :--- |
| **01 闵浦三桥** · 昆阳路越江大桥 | 中央索面与两侧慢行道 | [全景](bridges/minpu3/preview.jpg) · [近景](bridges/minpu3/detail.jpg) |
| **02 闵浦二桥** · 西渡 | 上层公路、下层 5 号线轨道 | [全景](bridges/minpu2/preview.jpg) · [近景](bridges/minpu2/detail.jpg) |
| **03 闵浦大桥** · 吴泾 | 两层公路与焊接钢桁架 | [全景](bridges/minpu/preview.jpg) · [近景](bridges/minpu/detail.jpg) |
| **04 徐浦大桥** · 三林与华泾 | A 形塔和斜拉索锚套 | [全景](bridges/xupu/preview.jpg) · [近景](bridges/xupu/detail.jpg) · [塔间题字](bridges/xupu/portal.jpg) |
| **05 卢浦大桥** · 世博滨江 | 内倾双拱，江上货船与两岸 | [全景](bridges/lupu/preview.jpg) · [近景](bridges/lupu/waterline.jpg) |
| **06 南浦大桥** · 浦西与浦东 | 双 H 形塔与浦西盘旋引桥 | [全景](bridges/nanpu/preview.jpg) · [近景](bridges/nanpu/detail.jpg) · [浦西盘旋引桥](bridges/nanpu/spiral.jpg) |
| **07 杨浦大桥** · 杨浦滨江 | 菱形塔、扇形斜拉索与永安栈房 | [全景](bridges/yangpu/hero.jpg) · [近景](bridges/yangpu/detail.jpg) |

**先看三处细节：** [南浦怎么盘旋接入城市](bridges/nanpu/spiral.jpg) · [闵浦二桥下层的地铁](bridges/minpu2/detail.jpg) · [徐浦 A 形塔的桥名](bridges/xupu/portal.jpg)

这些图是 Blender 三维重建。航行船舶、车辆、绿化和远景建筑为情景重建，不代表实地当时状态。

## 下载模型

第一次用？[下载南浦大桥＋货船 ZIP](downloads/huangpu-starter-kit.zip)，内含两个模型的 BLEND、GLB 和预览图。[三步导入](docs/QUICKSTART.md)说明比例和署名。

卢浦场景里的[黄浦江散货船](bridges/lupu/freighter/)也提供独立模型。

**BLEND** 用于编辑 Blender 场景；**GLB** 用于把单桥带进自己的场景。公开文件不含完整黄浦江沙盘或原始地理数据。

| 桥名 | 可编辑工程 | 单桥资产 |
| :--- | :--- | :--- |
| [闵浦三桥](bridges/minpu3/) | [BLEND](bridges/minpu3/minpu3.blend) | [GLB](bridges/minpu3/minpu3.glb) |
| [闵浦二桥](bridges/minpu2/) | [BLEND](bridges/minpu2/minpu2.blend) | [GLB](bridges/minpu2/minpu2.glb) |
| [闵浦大桥](bridges/minpu/) | [BLEND](bridges/minpu/minpu.blend) | [GLB](bridges/minpu/minpu.glb) |
| [徐浦大桥](bridges/xupu/) | [BLEND](bridges/xupu/xupu.blend) | [GLB](bridges/xupu/xupu.glb) |
| [卢浦大桥](bridges/lupu/) | [BLEND](bridges/lupu/lupu.blend) | [GLB](bridges/lupu/lupu.glb) |
| [南浦大桥](bridges/nanpu/) | [BLEND](bridges/nanpu/nanpu.blend) | [GLB](bridges/nanpu/nanpu.glb) |
| [杨浦大桥](bridges/yangpu/) | [BLEND](bridges/yangpu/yangpu.blend) | [GLB](bridges/yangpu/yangpu.glb) |

**导入比例：** 南浦、卢浦、徐浦采用 **1:100**，杨浦与闵浦三座采用**米制实尺**。导入同一个实尺场景，先把前三座放大 100 倍。

## 重建与校验

以 **Blender 4.3.2** 重开并回读。每座桥的构建说明与引用见对应目录；[七桥结构说明](bridges/DETAILS.md) 提供索引。

```sh
python3 scripts/verify_glb.py
blender -b --python-exit-code 1 -P scripts/reimport_glb.py -- bridges/*/*.glb
sha256sum -c SHA256SUMS
```

[回读记录](bridges/validation.json)记录网格、三角面和模型尺寸范围。模型供可视化和展示，不作为工程图纸使用。

## 许可与引用

代码采用 [MIT](LICENSE)。原创模型和渲染采用 [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)，请署名 **Jay**；地理参考和 CC0 材质列在[素材与许可](ASSETS.md)和各桥目录。

**English:** Seven Shanghai bridge reconstructions ordered upstream to downstream. Each has its own render, editable Blender scene, and GLB. Check scales before mixing the assets. The complete river atlas is not included.

<div align="center"><sub>HUANGPU BRIDGES　/　SHANGHAI　/　JAY</sub></div>

如果这些模型帮你省了时间，欢迎点个 Star。发现哪里和实景不一样，可以在 [Issues](https://github.com/Jay1023CN/huangpu-bridges/issues) 附上桥名、画面和参考资料。
