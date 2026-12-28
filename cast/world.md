# 全境版　DIFU / WORLD

[在线放映](https://mangooding.github.io/DIFU/?edition=world) · [成片与场景包](https://github.com/mangooding/DIFU/releases/tag/v5.0.0) · [播放器与源码](../README.md)

雨滴穿过一圈铜钉。向下看，它们是井沿。回过头，上一层的井沿已经悬在这座城的上空。

全境版保留片头十镜与尾声六镜。在 00:36 到 02:24 之间，每六秒下降一层。驻层者、职司和机关是影片的创作设定。名称及文献差异见[十八层考据](../research/十八层考据.md)，人物与动作见[上一版的章节表](bronze.md)。

## 井道与视线

场景以米为单位，Y 轴朝上。每一层单独建模，下一层的局部原点沿 Y 轴下移 18 米。摄影机穿过两层共同的井壁时切换坐标系。竖井中段的滚转和下降速度相接，雾光遮住更深处的场景切换。相机在井中每秒下降 24 米，出井后分成高位俯览与低位掠行两类轨迹。夜叉一场在杵的侧面看手，白无常一场在镜缘旁看眼睛。崔判官推开的门连到尾声。

十八层的地面、井壁、人物、法器、建筑与山体都用网格生成。三重山脊的基准半径为 48、73、111 米。天空、光雾和粒子由着色器绘制。这十八场没有把原画投在远景或人物背后。原画仍可在逐镜图录里查阅。

| 层 | 近景与远景 | 层 | 近景与远景 |
| --- | --- | --- | --- |
| 01 拔舌 | 红绸越过栈桥，远近的铜钟摆动 | 10 牛坑 | 鼻环对着日轮，远处双角随之转动 |
| 02 剪刀 | 一双手剪牵着空中的线阵和巨剪 | 11 石压 | 人物负碑时，外圈的碑石向下坠 |
| 03 铁树 | 铃声传向铁林的末枝 | 12 舂臼 | 两次落杵带动远处成排的杵头 |
| 04 孽镜 | 掌中的小镜与环城镜阵先后倾转 | 13 血池 | 莲灯从指间漂向远处的船队 |
| 05 蒸笼 | 蒸屉在前后两重空间抬起 | 14 枉死 | 钟馗提灯，长街的灯罩逐一掀起 |
| 06 铜柱 | 两行近柱后还有旋转的围城铜柱 | 15 磔刑 | 玉轮分瓣，远方的玉璧反向转动 |
| 07 刀山 | 刀锋从低处依次抬到山脊 | 16 火山 | 掌中莲瓣舒展，后方火柱喷起 |
| 08 冰山 | 链条从手心收紧，冰壁翻转 | 17 石磨 | 指间的铜钱和磨盘沿不同轴线旋转 |
| 09 油锅 | 盏上明火映着锅中升起的气泡 | 18 刀锯 | 剖开的案卷与外城巨门一同让路 |

## 角色与材质

演员保留彩塑造型。袖口、袍摆、头发等曲面先细分，再加入真实起伏。手指围绕关节转动，支撑脚在换重心时锁定，须发和衣料稍迟于躯干回落。眼睑、眉弓和视线与发力时刻错开。光照采用 GGX 高光、近景投影、脚底接触阴影和法器局部光。冰、熔岩、水、金属、漆木分别处理表面与反光。

| 可改内容 | 源文件 |
| --- | --- |
| 身体、动作、关节、服装细节 | [actors5.py](../src/actors5.py) · [blocking4.py](../src/blocking4.py) |
| 法器、地面、井道、相机 | [implements4.py](../src/implements4.py) · [court5.py](../src/court5.py) · [descent5.py](../src/descent5.py) |
| 建筑群、机关阵列、山体 | [realm5.py](../src/realm5.py) |
| 布料与水波、着色、天空、调色 | [顶点](../src/sculpt5.vert) · [表面](../src/sculpt5.frag) · [天光](../src/horizon5.frag) · [后期](../src/grade5.frag) |
| 电影渲染、封装、场景导出 | [cinema5.py](../src/cinema5.py) · [extended.py](../src/extended.py) · [glb5.py](../src/glb5.py) |

## 重建与续作

在仓库根目录安装 [Python 依赖](../requirements.txt)，使用桌面 OpenGL 3.3 与可从 PATH 调用的 FFmpeg、ffprobe。已有 `work/extended/score.wav` 时可跳过配乐重建。女声吟唱与拟音沿用三维版的混音，见[声音署名](../audio/CREDITS.md)。

```powershell
python -m pip install --target .lib -r requirements.txt
$env:OPENBLAS_NUM_THREADS='1'
$env:OMP_NUM_THREADS='1'
python -B src/extended_score.py
python -B src/extended.py --world proof
foreach ($a in 1,3,5,7,9,11,13,15,17) {
    $b=$a+1
    python -B src/extended.py --world render --layers $a $b
    if ($LASTEXITCODE -ne 0) { throw "Render failed $a $b" }
}
python -B src/extended.py --world mux hd verify
python -B src/glb5.py
```

样帧与分层视频默认写入 `work/world/`。已完成的分层视频会被复用。成片默认写入 `output/`。如需把全境版渲染缓存和两份成片都放在另一块盘，可先把环境变量 `DIFU_CACHE` 设为该目录。高清转码完成后，程序会生成本机专用的 `output/world.local.js`，供直接打开根目录的 `index.html` 时定位视频。该映射不会提交或发布。若把文件移回默认位置，可移除这份映射。

修改镜头后，可运行 `python -B src/extended.py --world render --layers 14 --replace` 单独重做一层，再运行 `python -B src/extended.py --world mux hd verify --replace`。验证环节检查 4K 视频每帧时间戳、十八层内的相邻重复帧、两份成片的声道、帧数、章节及色彩参数。不同显卡和编解码器可能导致哈希差异。

## 在三维软件中打开

解压 `DIFU_World_Scenes.zip`，按层号导入相应 GLB，时间轴设为每秒 24 帧。每个文件只装载本层，接缝处用相邻层的井壁对齐。导出命令默认将压缩包写入 `work/world/`。用 `--out 目录/models` 可修改 GLB 目录，压缩包放在它的上一级。

通用 glTF 相机使用垂直视角中位数，精确到每帧的弧度值保存在 `cameras[0].extras.yfov`。材质采用可移植的近似值。电影天空、光雾、颗粒、字幕、动态灯光与调色在渲染器中完成。
