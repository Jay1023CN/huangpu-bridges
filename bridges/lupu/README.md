# 卢浦大桥 · 江面视角

这轮重做了镜头里的货船、江水和云，不改主拱的几何。

- 全景和近景换用独立建模的散货船：加高船艏，补舱盖、驾驶台窗、舷梯和甲板系泊细节。吃水、反射和尾流在渲染场景中计算；没有使用照片贴片。
- 实景版使用参考岸线和分层的江面波纹。云与环境光来自同一个 CC0 天光 HDR；岸边使用扫描地砖材质，光和倒影由场景计算。
- 公共工程包含可编辑的桥和原示范场景。新版渲染所用船体另附[独立 BLEND 与 GLB](freighter/)。首页渲染使用了未打包的滨江场景，并非由公开 GLB 单独生成。

[江面全景](preview.jpg) · [货船与水线近景](waterline.jpg) · [桥名及拱肋](detail.jpg) · [上一轮同机位对照](../../media/lupu-bank-comparison.jpg)

从仓库根目录，使用 Blender 4.3.2：

```sh
# 重新生成包含河岸、日光和机位的 Blender 工程，以及独立桥体 GLB
blender -b --factory-startup --python-exit-code 1 \
  -P bridges/lupu/build.py -- build/lupu --export-only

# 输出江面和拱肋两张渲染
blender -b build/lupu/lupu.blend --python-exit-code 1 \
  -P bridges/lupu/render_views.py -- build/lupu/renders
```

图版有轻量降噪；工程和脚本保留原始渲染流程。BLEND、GLB 均按 1:100 建模，周边为展示性场景。

参考：[浦东侧卢浦实拍](https://commons.wikimedia.org/wiki/File:View_of_Lupu_Bridge_from_Pudong_in_Shanghai,_China_20260711_01.jpg) · [上海市政府：世博文化公园与滨江](https://www.shanghai.gov.cn/pdwl/index.html) · [卢浦桥下货轮实拍对照（Anderson Wei）](https://www.pexels.com/photo/shanghai-lupu-bridge-with-cargo-ship-on-huangpu-river-34808344/) · [卢浦结构资料](https://ptmc.tongji.edu.cn/yyljsen/article/pdf/200706003)

实景渲染资源：[Wasteland Clouds (Pure Sky)](https://polyhaven.com/a/wasteland_clouds_puresky)（Sergej Majboroda、Jarod Guest，CC0）；[Concrete Pavement 02](https://polyhaven.com/a/concrete_pavement_02)（Charlotte Baglioni，CC0）；场景地理参考 [© OpenStreetMap contributors](https://www.openstreetmap.org/copyright)（ODbL）。素材和原始地理数据未打包。图像是三维重建渲染。
