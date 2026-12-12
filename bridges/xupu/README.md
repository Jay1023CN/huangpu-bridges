# 徐浦大桥 · 从华泾望向三林

[江面全景](preview.jpg) · [西向东过桥](detail.jpg) · [塔间题字特写](portal.jpg) · [Blender 工程](xupu.blend) · [独立桥体 GLB](xupu.glb)

两座 A 形塔在江面侧看像两条窄线，转到 S20 桥面，塔腿之间的两个开口才显出来。对照[西塔向东实拍](https://commons.wikimedia.org/wiki/File:Xupu20200428.jpg)，模型把中横梁上的红色题名、顶部横梁和浅坡白顶分开制作，四个字用独立笔画构成。

[王祺明，《徐浦大桥结构健康监测系统设计概述》](https://csdqyfh.ijournals.cn/csdqyfh/article/html/250527)记载主桥长 1,074 米、主跨 590 米，桥宽 35.95 米，过渡孔宽 33.95 米，主塔高 221 米，双向八车道。模型按 1:100 制作，共 240 根斜拉索，每根都有单独的锚套。塔柱轮廓、横梁位置、题字笔形和接线是视觉复原。

## 打开和渲染

BLEND 中有桥、车、船、岸线、天光和四个机位。GLB 仅含主桥、交通和两端接线，适合单独导入。脚本使用 Blender 4.3.2，在本目录执行：

```sh
blender -b --factory-startup --python-exit-code 1 -P build.py -- out --export-only
blender -b out/xupu.blend --python-exit-code 1 -P render_views.py -- out/renders
```

如需使用图版的天光，下载 [Wasteland Clouds (Pure Sky)](https://polyhaven.com/a/wasteland_clouds_puresky)（Poly Haven，CC0），将 HDR 路径追加在 `out/renders` 后面。脚本依次生成江面、桥面和题名三个视角，末尾再加 `50` 可先做半尺寸试渲。

图版采用 [© OpenStreetMap contributors](https://www.openstreetmap.org/copyright)（ODbL）的岸线参考，城市、植被和船只为程序化布景，成图做了轻度降噪。公开工程用独立生成的示意岸线；不含原始地图、HDR 或实拍照片。
