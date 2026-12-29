# 真形版　DIFU / EMBODIED

[放映厅](https://mangooding.github.io/DIFU/?edition=embodied) · [白无常举镜](https://mangooding.github.io/DIFU/?edition=embodied#depth-04) · [钟馗提灯](https://mangooding.github.io/DIFU/?edition=embodied#depth-14) · [绘卷版对照](https://mangooding.github.io/DIFU/?edition=ink#depth-14) · [影片与角色包](https://github.com/mangooding/DIFU/releases/tag/v8.0.0)

![钟馗与画中的灯市](../art/embodied.jpg)

画里的街道一直延伸到雨幕深处。钟馗举起灯后，灯光顺着衣袖爬上眉骨，远处的街灯才相继亮起。镜头走近时，可以看见他握住灯环的手指。

## 画面与表演

真形版沿用[绘卷版](ink.md)的二维场景、女声吟唱《渡声》、原片头十章与尾声六章。第 11 至 28 章重新渲染，00:36 至 02:24 每六秒一层。人物与职司属于本片的创作设定。传统文献和宗教体系的区别见[十八层考据](../research/十八层考据.md)。

- **场景**　底图来自 `art/11.png` 至 `art/28.png`，第十层沿用 `cast/court.png`。每层使用一张平面原画。远景随取景框平移和缩放。三维渲染只处理人物、衣饰与随身器物。没有三维建筑、地形、底座或穿井摄影机。
- **角色**　[全身动作](../src/actors5.py)处理落脚、重心、臂肘与指节。[眼睑与衣发](../src/portrait6.py)和[面部细节](../src/portrait8.py)控制视线、眉弓、鼻翼、唇角与下颌。十八位各用一组动作和[独立法器](../src/props8.py)，合计每套约 16.3 万至 24.1 万个三角面。造型取自本片彩塑风格的三维角色，有别于二维人物肖像。
- **机位**　[分镜参数](../src/embodied8.py)中的 `SHOTS` 逐层指定角色横向位置、弧线机位、远近取景高度和表演重拍。先看见全身，再推近眼神和手势。饿鬼捧灯时让出眼睛，夜叉落杵时从下手一侧看过去。第十二层单独翻转角色镜头的水平投影，以保留画中落点和左边的题字。
- **光影**　[材质着色器](../src/body8.frag)从原画采样环境色，让金属、织物与皮肤承接不同的光。衣纹在关节局部坐标生成，人物单独投射自阴影。[画面合成](../src/bond8.frag)把脚下阴影与局部倒影绘到平面上，按相邻帧动作计算运动模糊。水面倒影只用于相应段落。
- **动作落点**　将手中镜、刀尖、笔锋等位置投到原画，在[场景着色器](../src/response.frag)中驱动光线、水波、冰裂和蒸汽。[绘卷转场](../src/ink7.frag)在相邻两帧活动画面间按纸纹洇开。十七处转场占用后一层开头的 10 至 16 帧，上一位的收势继续留在墨里。

## 重建影片

在项目根目录运行，使用 Python 3.14、桌面 OpenGL 3.3、FFmpeg 和 ffprobe。建议工作盘留出 8 GB 可用空间。依赖已安装、`work/extended/score.wav` 已存在时可略过安装和混音。

```powershell
python -m pip install --target .lib -r requirements.txt
$env:OPENBLAS_NUM_THREADS='1'
$env:OMP_NUM_THREADS='1'
python -B src/extended_score.py
python -B src/extended.py --embodied proof
python -B src/compact8.py
python -B src/extended.py --embodied mux hd verify
```

`proof` 输出三张抽帧检查图。[分步渲染器](../src/compact8.py)是本次发行使用的路径。它在 3840 × 2160 合成 144 帧，暂存为 YUV 4:2:0，释放绘图进程后再用 H.264 编码。前后层重叠的画面用临时 RGBA 文件传递。渲染中断后，重跑同一命令即可跳过已完成的片段，完整的 YUV 也会复用。片头与尾声缺少缓存时自动从原画计算。

默认片段在 `work/embodied/`，成片在 `output/`。设置 `DIFU_CACHE` 可把片段、成片和模型包放入另一个独立目录。若修改某层动作，下一层开头也要更新。清理相关缓存时只移走该层和下一层对应的 `layerNN.mp4`、`layerNN.yuv`，然后重跑分步渲染与封装。经确认需要覆盖成片时给封装命令追加 `--replace`。

[封装与检查](../src/extended.py)核对两份影片的章节和规格，完整解码 4K，检查时间戳、十八层连续画面与[文件校验值](../web/v8.0.0.sha256)。1080p 由母版缩制并复制同一条 AAC 音轨。画面按 4K 合成，二维底图细节受原画分辨率限制。不同显卡和编码器版本会带来像素或文件差异。人声来源见[录音署名](../audio/CREDITS.md)。

## 单独编辑角色

```powershell
python -B src/glb8.py
```

[导出器](../src/glb8.py)生成 `DIFU_Embodied_Characters.zip`，包含十八个带动画的 GLB。默认每位保留 144 个取样，最后一个姿势保持至六秒整。加 `--tails` 可包含伸入下一层墨迹的收势。GLB 使用通用材质和自发光属性，适合在 Blender 等工具里检查形体、关节与动作。二维场景、影片机位、光影、转场及音轨由渲染工程生成，单独打开模型时不会显示。
