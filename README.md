<div align="center">

![把黄浦江搬上桌：南浦大桥 Blender 微缩模型，可见斜拉主桥与浦西盘旋引桥](media/readme/jiang-hero.jpg)

# 把黄浦江搬上桌

**HUANGPU BRIDGES · 上海桥梁微缩模型系列**

从黄浦江上的七座桥，到一张能打开、拆看、重新渲染的 Blender 桌模。<br>
七座桥的独立模型都可以下载；完整黄浦江沙盘不在公开包里。

**[下载七座桥](#沿江索引)** &nbsp;·&nbsp; [南浦首发 v0.1.0](https://github.com/Jay1023CN/huangpu-bridges/releases/tag/v0.1.0) &nbsp;·&nbsp; [从零生成](#从零生成) &nbsp;·&nbsp; [许可与引用](#许可与引用)

</div>

## 先从南浦开始

<div align="center">
<a href="bridges/nanpu/nanpu.blend"><img src="media/readme/jiang-blend.jpg" width="360" alt="01 Blender 工程：打开完整桌模，编辑灯光、材质和机位"></a>
<a href="bridges/nanpu/nanpu.glb"><img src="media/readme/jiang-glb.jpg" width="360" alt="02 GLB 单桥：导入 Blender 或 glTF 查看器，不含底座和灯光"></a>
</div>

浦西的引桥绕出一圈，桥面再抬升至主跨。打开工程，可以分别查看 **H 形桥塔与斜拉索、盘旋引桥、浦东接桥**。江面底座和摄影棚单独分组，可一键隐藏。

[![南浦大桥完整桌模实渲染：左侧是浦西盘旋引桥，中间为斜拉主桥，右侧为浦东接桥](media/nanpu-preview.jpg)](media/nanpu-preview.jpg)

<sub>南浦大桥 · 来自发行版 Blender 工程的实际渲染。点图看原图。</sub>

## 换三个角度看南浦

**浦西盘旋引桥**｜从斜上方看匝道绕行、抬升，再接上主桥。

![南浦大桥微缩模型的浦西盘旋引桥近景](media/readme/nanpu-spiral.jpg)

**主桥侧影**｜从低机位看两座桥塔、斜拉索和桥面之间的关系。

![南浦大桥微缩模型的低机位侧影](media/readme/nanpu-span.jpg)

**桌模俯视**｜看浦西匝道、江面和浦东接桥如何落在同一块底座上。

![从顶部俯视南浦大桥微缩模型和江面底座](media/readme/nanpu-plan.jpg)

<sub>这三帧均从 v0.1.0 的 Blender 工程重新出图。封面的江面氛围图为 AI 生成，桥体来自同一工程。</sub>

## 沿江索引

[![黄浦江六座新增桥梁模型：从闵浦三桥到杨浦大桥](media/huangpu-six-bridges.jpg)](media/huangpu-six-bridges.jpg)

从上游往下游看。点击桥名进模型目录，GLB 用于导入 Blender 或 glTF 工具。主要结构分成独立网格，放大时可以分别查看桥面、拱肋、桁架或拉索。

| 上游 → 下游 | 近看什么 | 模型 |
| :--- | :--- | :--- |
| 闵浦三桥 · 昆阳路越江大桥 | 中央索面、塔座与两侧慢行设施 | [目录](bridges/minpu3/) · [GLB](bridges/minpu3/minpu3.glb) |
| 闵浦二桥 | 上层公路、下层轨道与桁架间的 5 号线列车 | [目录](bridges/minpu2/) · [GLB](bridges/minpu2/minpu2.glb) |
| 闵浦大桥 | 上下层均为车道，近看 N 形腹杆和横向联结撑 | [目录](bridges/minpu/) · [GLB](bridges/minpu/minpu.glb) |
| 徐浦大桥 | A 形塔、塔顶构件、斜拉索与桥面锚点 | [目录](bridges/xupu/) · [GLB](bridges/xupu/xupu.glb) |
| 卢浦大桥 | 向内倾斜的双拱肋、吊杆、横撑和拱顶步道 | [目录](bridges/lupu/) · [GLB](bridges/lupu/lupu.glb) |
| 南浦大桥 | 浦西盘旋引桥、H 形塔及浦东引桥 | [目录](bridges/nanpu/) · [GLB](bridges/nanpu/nanpu.glb) |
| 杨浦大桥 | 菱形塔脚、塔冠与扇形斜拉索 | [目录](bridges/yangpu/) · [GLB](bridges/yangpu/yangpu.glb) |

**导入比例：**南浦、卢浦、徐浦是 1:100 桌模。杨浦、闵浦、闵浦二桥和闵浦三桥的 GLB 则用米制实尺。放入同一场景前，先将比例统一。桥头和周边是展示性重建；不用于测绘、施工或结构分析。

## 从零生成

用 **Blender 4.3.2** 验证过，可在仓库根目录执行：

```sh
blender -b --factory-startup --python-exit-code 1 \
  --python bridges/nanpu/build.py -- build/nanpu --export-only
```

南浦可把 `--export-only` 换成 `--preview`。其余桥的构建命令见 [六桥说明](bridges/DETAILS.md)。GLB 保留便携材质，不含 Blender 的摄影棚；可编辑的各桥构建脚本在仓库内。

对七个 GLB 做封装和外部依赖校验：

```sh
python3 scripts/verify_glb.py
blender -b --python-exit-code 1 --python scripts/reimport_glb.py -- bridges/*/*.glb
```

[质量核对记录](bridges/validation.json)含七桥的回读网格数和尺寸范围。

<details>
<summary><strong>查看文件与验证记录</strong></summary>

| 文件 | 内容 |
| :--- | :--- |
| [nanpu.blend](bridges/nanpu/nanpu.blend) | 可编辑工程，含展示底座、材质、机位和灯光 |
| [nanpu.glb](bridges/nanpu/nanpu.glb) | 单桥资产，可导入支持 glTF 的工具 |
| [build.py](bridges/nanpu/build.py) | 从空场景重建两个格式 |
| [geometry-audit.json](bridges/nanpu/geometry-audit.json) | 桥体网格检查 |
| [verification.json](bridges/nanpu/verification.json) | BLEND 回读、GLB 重新导入与外部依赖检查 |

</details>

## 许可与引用

代码使用 [MIT](LICENSE)；仓库中的自制模型和预览按 [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) 授权。改作请标注修改，范围见 [ASSETS.md](ASSETS.md)。

```text
Nanpu Bridge / Huangpu Bridges — Jay (CC BY 4.0)
```

造型参考：[上海市档案馆](https://www.shda.gov.cn/dawh/csjy/202509/t20250919_75916.html) · [同济桥梁技术资料](https://ptmc.tongji.edu.cn/yyljsen/article/pdf/200505005)。其余桥的结构参考见 [六桥说明](bridges/DETAILS.md)。仓库不附第三方参考照片、Hi3D 导出或 OpenStreetMap 底图，也不包含完整七桥沙盘或视频。

<div align="center">
<sub>HUANGPU BRIDGES &nbsp; / &nbsp; SHANGHAI &nbsp; / &nbsp; JAY</sub>
</div>
