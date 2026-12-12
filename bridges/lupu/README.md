# 卢浦大桥 · 江面视角

这轮在保留双拱、成对吊杆和桥面结构的基础上，调整滨江场景：

- 树冠用分枝和分层叶簇建模，让边缘、明暗和枝间空隙从同机位能看出来。
- 补砌石拼缝、岸壁水位痕迹和步道细部；远处楼群有不同的楼顶退台和窗格。
- 江面的微波与船后尾涡由材质生成。空气散射和桥、船、岸线处在同一个三维场景，没有用实拍照片做背景。

[全景](preview.jpg) · [拱肋及桥名](detail.jpg) · [同机位对照](../../media/lupu-bank-comparison.jpg)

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

参考：[浦东侧卢浦实拍](https://commons.wikimedia.org/wiki/File:View_of_Lupu_Bridge_from_Pudong_in_Shanghai,_China_20260711_01.jpg) · [上海市政府：世博文化公园与滨江](https://www.shanghai.gov.cn/pdwl/index.html) · [卢浦结构资料](https://ptmc.tongji.edu.cn/yyljsen/article/pdf/200706003)
