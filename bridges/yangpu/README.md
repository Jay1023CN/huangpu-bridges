# 杨浦大桥 | Yangpu Bridge

从桥侧可以看出钻石形塔腿如何在桥面上方收拢，近镜则看得到每根斜拉索在红色塔柱上的连接套筒和竖排桥名。

[滨江全景](hero.jpg) · [桥名及锚具](detail.jpg) · [BLEND](yangpu.blend) · [GLB](yangpu.glb)

## 独立桥体

使用 Blender 4.3.2，单位为米。以主跨中心为原点，X 轴沿桥，Z 轴向上。模型保留主桥的 1,172 米长度、602 米主跨、30.35 米桥宽、双向六车道、双塔与 256 根斜拉索；塔身 208 米，塔顶构筑物 12 米。塔下横梁与桥面主梁分开。引桥接头按场景对称处理，索位、锚具、伸缩缝、题字字形和检修构件为展示近似。

- [上海市城市建设设计研究总院：杨浦大桥](https://www.sucdri.com/case/casedetails-160.html)
- [主塔检查车设计：塔梁分离、塔柱分区与环形抱箍](https://www.tunnelling.cn/PLibrary/PLibraryTechnicalDetail.aspx?Tech=7082)

`yangpu.blend` 保留可编辑的分类部件、倒角与程序材质。`yangpu.glb` 带基础 PBR 材质，可单独加载。两者均不含外部贴图、字体文件或地理数据库。

```sh
YANGPU_FONT=/usr/share/fonts/opentype/noto/NotoSerifCJK-Bold.ttc \
  blender -b --factory-startup --python-exit-code 1 -P build.py -- ./out
```

桥名由 [Noto Serif CJK Bold](https://github.com/notofonts/noto-cjk/tree/main/Serif) 转为网格。换用其他字体可能改变字形和面数；若无字体则跳过题字。脚本重建桥体，不包含展示场景。

## 预览取景与许可

- 岸线、道路和建筑轮廓参考 [© OpenStreetMap contributors](https://www.openstreetmap.org/copyright)（ODbL）。背景建筑高度、远处天际线、绿化和航行船舶为场景补绘，不代表实时地貌。
- 滨江环境参考：[杨浦滨江 5.5 公里岸线](https://wenhui.whb.cn/zhuzhan/hsttupian/20190924/291288.html) · [永安栈房双楼与立面](https://wenhui.whb.cn/zhuzhan/xinwen/20220304/452664.html)。
- 场景照明与铺装：[Wasteland Clouds (Pure Sky)](https://polyhaven.com/a/wasteland_clouds_puresky) 和 [Concrete Pavement 02](https://polyhaven.com/a/concrete_pavement_02)，均来自 Poly Haven，CC0。预览是 Blender Cycles 渲染，不是实拍。
