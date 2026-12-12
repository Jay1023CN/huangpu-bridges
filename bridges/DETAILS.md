# 七座桥 · 建模说明

每座桥可单独编辑或重新导出。桥体使用真实结构作为参考；构件截面、引桥末端和日常车辆不是竣工记录。

| 桥名 | 这轮细化的结构 | 核对资料 |
| --- | --- | --- |
| 南浦大桥 | 423 m 主跨；双 H 形塔、180 根斜拉索和盘旋引桥 | [桥体与图版说明](nanpu/README.md) |
| 卢浦大桥 | 550 m 主跨；内倾双拱、横撑、双吊杆和拱顶步道 | [同济《桥梁技术》资料](https://ptmc.tongji.edu.cn/yyljsen/article/pdf/200706003) |
| 徐浦大桥 | 590 m 主跨；A 形塔、斜拉索、锚套和桥面细部 | [既有桥结构监测论文](https://csdqyfh.ijournals.cn/csdqyfh/article/html/250527) |
| 杨浦大桥 | 602 m 主跨；主塔和 12 m 塔冠分开，补塔脚合拢段、塔侧检修结构和索锚 | [设计单位项目页](https://www.sucdri.com/case/casedetails-160.html) · [桥塔检测资料](https://www.tunnelling.cn/PLibrary/PLibraryTechnicalDetail.aspx?Tech=7082) |
| 闵浦大桥 | 两层都是车道；补双层焊接 N 形钢桁、横梁和梁底加劲肋 | [结构工程记录](https://www.cnssce.org/52/201102/1161.html) · [桁架技术资料](https://www.tunnelling.cn/PLibrary/PLibraryTechnicalDetail.aspx?Tech=133) |
| 闵浦二桥 | 上层四车道，下层轨道；补轨扣、转向架和列车细节 | [设计单位项目页](https://www.sucdri.com/case/casedetails-157.html) |
| 闵浦三桥 | 昆阳路越江大桥；补中央索面、慢行道护栏及电梯等构件 | [桥梁结构论文](https://csdqyfh.ijournals.cn/csdqyfh/article/pdf/240488) |

## 用 Blender 4.3.2 重建

从仓库根目录运行。南浦同目录的 `main-source.blend` 是构建输入：

```sh
blender -b --factory-startup --python-exit-code 1 \
  -P bridges/nanpu/build.py -- build/nanpu
for bridge in lupu xupu; do
  blender -b --factory-startup --python-exit-code 1 \
    -P "bridges/$bridge/build.py" -- "build/$bridge" --export-only
done
blender -b --factory-startup --python-exit-code 1 \
  -P bridges/yangpu/build.py -- build/yangpu
for bridge in minpu minpu2 minpu3; do
  blender -b --factory-startup --python-exit-code 1 \
    -P bridges/build_minpu.py -- "build/$bridge" "$bridge"
done
```

[杨浦滨江图版](yangpu/README.md)使用独立的城市灯光场景；闵浦组可加 `--preview` 输出独立桥体预览。没指定本地中文字体时，部分小尺寸桥名会省略；发布文件中已转为网格。没有外链纹理依赖。

**实际导入比例：**卢浦、徐浦（与原南浦桌模一样）采用 1:100；杨浦与闵浦组采用米制实尺。可按用途统一缩放，再放进自己的场景。公开包不含全线底图和位置校准。
