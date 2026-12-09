<div align="center">

![把黄浦江搬上桌：南浦大桥 Blender 微缩模型，可见斜拉主桥与浦西盘旋引桥](media/readme/jiang-hero.jpg)

# 把黄浦江搬上桌

**HUANGPU BRIDGES · 上海桥梁微缩模型系列**

从黄浦江上的七座桥，到一张能打开、拆看、重新渲染的 Blender 桌模。<br>
第一件公开模型是南浦大桥。

**[下载 v0.1.0](https://github.com/Jay1023CN/huangpu-bridges/releases/tag/v0.1.0)** &nbsp;·&nbsp; [沿江索引](#沿江索引) &nbsp;·&nbsp; [从零生成](#从零生成) &nbsp;·&nbsp; [许可与引用](#许可与引用)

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

<div align="center">

<img src="media/readme/jiang-index.jpg" width="450" alt="自上游至下游：闵浦三桥、闵浦二桥、闵浦大桥、徐浦大桥、卢浦大桥、南浦大桥、杨浦大桥。南浦是当前唯一开放下载的模型。顺序示意，不是实测地图。">

</div>

**上游 → 下游：** 闵浦三桥 → 闵浦二桥 → 闵浦大桥 → 徐浦大桥 → 卢浦大桥 → **[南浦大桥](bridges/nanpu/)** → 杨浦大桥。

七座桥都属于展示系列。**当前发行包只开放南浦**，不含其余六座和完整七桥沙盘。桌模对引桥和周边做了简化，不作测绘、施工依据；本版未验证 3D 打印。

## 从零生成

用 **Blender 4.3.2** 验证过，可在仓库根目录执行：

```sh
blender -b --factory-startup --python-exit-code 1 \
  --python bridges/nanpu/build.py -- build/nanpu --export-only
```

将 `--export-only` 换为 `--preview`，可额外渲染全景和匝道近景。GLB 保留便携基础材质，不包含 Blender 程序纹理、灯光或底座。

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

代码使用 [MIT](LICENSE)；首发包内自制模型和预览按 [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) 授权。改作请标注修改，范围见 [ASSETS.md](ASSETS.md)。

```text
Nanpu Bridge / Huangpu Bridges — Jay (CC BY 4.0)
```

造型参考：[上海市档案馆](https://www.shda.gov.cn/dawh/csjy/202509/t20250919_75916.html) · [同济桥梁技术资料](https://ptmc.tongji.edu.cn/yyljsen/article/pdf/200505005)。首发包未附参考照片、外部纹理、Hi3D 导出或 OpenStreetMap 数据；也不包含完整七桥视频。

<div align="center">
<sub>HUANGPU BRIDGES &nbsp; / &nbsp; SHANGHAI &nbsp; / &nbsp; JAY</sub>
</div>
