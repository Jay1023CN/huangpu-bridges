# 南浦大桥 · Nanpu Bridge

![南浦大桥，货船经过浦西桥塔与浦东桥塔之间](preview.jpg)

**从江上看，先是两道索面；走到桥上，才读得出桥名。**

主桥按 **846 m** 长、**423 m** 主跨、**30.35 m** 桥面宽建模。两道主梁中心相距 24.55 m，横梁按 4.5 m 节距布置。两座折线形 H 塔合计引出 180 根斜拉索。模型采用 1:100 比例，1 个场景单位对应实景 100 m。

![从浦西侧望向桥塔，横梁上的南浦大桥四字及双排索面](detail.jpg)

![浦西桥头：盘旋引桥与公交站场](spiral.jpg)

俯看浦西桥头，盘旋匝道环绕陆家浜路旁的公交站场，外侧连接内环高架及地面道路。匝道标高、车道分流细节和周边建筑按视觉参考重建。

## 选用哪个文件

| 文件 | 用途 |
|---|---|
| [nanpu.blend](nanpu.blend) | Blender 工程。包含主桥、示意引桥、车辆、内河货船、水面材质和三个机位。 |
| [nanpu.glb](nanpu.glb) | 主桥、桥塔细部和示意引桥，可独立导入。省去水面、货船、车辆和相机。 |
| [main-source.blend](main-source.blend) + [build.py](build.py) | 主桥原始网格与生成脚本。一起下载，两份文件需放在同一目录。 |
| [geometry-audit.json](geometry-audit.json) | 导出时核对的网格统计。 |

以 Blender 4.3.2 在文件所在目录运行：

```bash
blender -b -t 2 --python-exit-code 1 -P build.py -- ./out
```

脚本从主桥种子网格构建塔顶、索套、匝道、交通和水面，生成 BLEND、GLB 和几何检查结果。可在 Blender 的相机列表切换 **Main**（全桥）、**Approach**（桥面）与 **Puxi**（西引桥）。

## 画面与模型的区别

三张图均为 Blender Cycles 渲染。实景版使用单独的城市环境，江岸及周边轮廓参考 [© OpenStreetMap contributors](https://www.openstreetmap.org/copyright)（ODbL）；建筑高度、天际线、绿化、船舶与小型构件为艺术重建。天空及环境光来自 [Poly Haven · Wasteland Clouds (Pure Sky)](https://polyhaven.com/a/wasteland_clouds_puresky)（Sergej Majboroda、Jarod Guest，CC0）。塔名为 Noto Sans CJK SC 转成的立体字，不是原题字拓印。

公开版保留主桥，采用程序生成的盘旋引桥和简化岸线，使用 Blender 自带的物理天空，不需要外部贴图。它适合编辑和搭建场景，不会直接复现本页城市背景。
