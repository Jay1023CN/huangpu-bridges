# 把黄浦江搬上桌 · Huangpu Bridges

用 Blender 做的一套上海桥梁微缩模型。每座桥有独立目录，能单独打开、修改、渲染；七桥同场景沙盘是这个项目的展示作品。

![南浦大桥桌模](media/nanpu-preview.jpg)

## 首版 v0.1.0：南浦大桥

首发包含南浦大桥的折线 H 形桥塔、斜拉索与浦西盘旋引桥。**仓库属于整个黄浦江桥梁系列，本次仅收录南浦。** 这版是用于展示的桌模，盘旋引桥和周边做了简化，不能当作实测或施工图，也未验证 3D 打印。

| 文件 | 用途 |
|---|---|
| `bridges/nanpu/nanpu.blend` | Blender 可编辑工程，含桥身、展示底座、材质、机位与灯光 |
| `bridges/nanpu/nanpu.glb` | 单桥资产，不含底座和灯光，可导入 Blender 或其他 glTF 查看器 |
| `bridges/nanpu/build.py` | Blender Python 建模脚本，可从空场景生成两种格式 |
| `bridges/nanpu/geometry-audit.json` | 脚本报告的桥体网格检查 |
| `bridges/nanpu/verification.json` | 独立回读验证：文件可打开、材质与相机、无外部图像依赖 |

### 系列目录

七桥展示包括闵浦三桥、闵浦二桥、闵浦大桥、徐浦大桥、卢浦大桥、南浦大桥和杨浦大桥。已整理进仓库：南浦；其余六座尚未纳入发行包。后续单桥可使用 `bridges/<bridge-id>/` 独立收录，无需重排仓库。

### 打开和重新生成

以 Blender 4.3.2 验证。打开 `nanpu.blend` 后，场景内可分别开关主桥、盘旋匝道、浦东接桥和展示底座。GLB 使用便携的基础色和材质，不含 Blender 程序纹理及灯光。模型尺度用于桌模展示。

```sh
blender -b --factory-startup --python-exit-code 1 \
  --python bridges/nanpu/build.py -- build/nanpu --export-only
```

把 `--export-only` 换为 `--preview` 可额外渲染全景和匝道近景。已附带一张由发行工程重新渲染的预览。

### 来源与许可

- 作者：Jay。程序代码采用 [MIT](LICENSE)；本包中的自制模型和预览采用 [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)，署名建议：`Nanpu Bridge / Huangpu Bridges — Jay (CC BY 4.0)`。授权范围见 [ASSETS.md](ASSETS.md)。
- 造型参考：[上海市档案馆南浦大桥资料](https://www.shda.gov.cn/dawh/csjy/202509/t20250919_75916.html)、[同济桥梁技术资料](https://ptmc.tongji.edu.cn/yyljsen/article/pdf/200505005)。引用链接，不分发原图或文档。
- 此发行版由程序几何和 Blender 内置节点生成，未随包附带参考照片、外部纹理、Hi3D 导出资产或 OpenStreetMap 数据。完整七桥视频展示的授权范围不在本包内。
