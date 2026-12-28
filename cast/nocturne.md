# 幽明版　DIFU / NOCTURNE

[放映厅](https://mangooding.github.io/DIFU/?edition=nocturne) · [进入第十三层](https://mangooding.github.io/DIFU/?edition=nocturne#depth-13) · [下载影片和十八层 GLB](https://github.com/mangooding/DIFU/releases/tag/v6.0.0)

冰山之上，提灯人走过一座石拱桥。镜头跟住他的脚步，再落脚时，寒光已经换成油锅上方的火星。

## 看哪里

幽明版沿用全境版 174 秒、34 章的剪辑和女声《渡声》。第 11 至 28 章重新渲染，片头十章和尾声六章继续使用原片。驻层者与职司均为艺术设定，文献源流见[十八层考据](../research/十八层考据.md)。

- **00:36 至 02:24**　十八位驻层者每人六秒。近处可见眨眼时的睑缘、随头部转动的发丝、握持器物时各指的屈伸，以及第一层从口边抽出的整幅绯色长绸。
- **00:48、01:24、02:00 前后**　镜头三次离开主角，转去看桥上提灯的队伍。灯笼保持在画面中部，脚下的桥和身后的城市换了。石拱、木栈、悬索和城墙分别由弧长参数生成。行人共用路面的局部坐标，鞋底着地后相对桥面保持静止。
- **00:54、01:12、01:30、01:48、02:06**　五处铜井连接六组场景。在井心切换坐标系，上下相差 18 米。其余切换利用相近的人像尺度、动作方向和视线，也保留拉远时的广角全景。
- **01:48**　水鬼在拱桥前捧起一盏纸灯。水面倒影使用另一台镜像摄影机。镜头转向时，灯、桥和身后的楼阁会在倒影里相对移动。

## 编辑

| 环节 | 源文件 |
| --- | --- |
| 镜位、跟拍、俯冲和镜头切点 | [route6.py](../src/route6.py) |
| 眼睑、发丝、衣甲和动作 | [portrait6.py](../src/portrait6.py) · [actors5.py](../src/actors5.py) |
| 院落、绯绸、渡桥与队伍 | [court6.py](../src/court6.py) · [procession6.py](../src/procession6.py) |
| 原有山体、城市、器物和机关 | [realm5.py](../src/realm5.py) · [implements4.py](../src/implements4.py) |
| 镜面相机、投影与雾中光照 | [cinema6.py](../src/cinema6.py) · [mirror6.frag](../src/mirror6.frag) · [medium6.frag](../src/medium6.frag) |
| 材质、骨骼速度、景深与运动模糊 | [顶点](../src/sculpt6.vert) · [表面](../src/sculpt6.frag) · [后期](../src/grade6.frag) |
| 剪辑封装、模型导出与声音 | [extended.py](../src/extended.py) · [glb5.py](../src/glb5.py) · [人声来源与署名](../audio/CREDITS.md) |

## 从工程重建

在项目根目录运行。需要桌面 OpenGL 3.3、Python、FFmpeg 和 ffprobe。已有 `work/extended/score.wav` 时可略过配乐重建。使用前版缓存的片头、尾声时，程序会核对分辨率、帧数和帧率。

```powershell
python -m pip install --target .lib -r requirements.txt
$env:OPENBLAS_NUM_THREADS='1'
$env:OMP_NUM_THREADS='1'
python -B src/extended_score.py
python -B src/extended.py --nocturne proof
foreach ($a in 1,3,5,7,9,11,13,15,17) {
    $b=$a+1
    python -B src/extended.py --nocturne render --layers $a $b
    if ($LASTEXITCODE -ne 0) { throw "Render failed $a $b" }
}
python -B src/extended.py --nocturne mux hd verify
python -B src/glb5.py --nocturne
```

分层视频和样片默认放在 `work/nocturne/`，两个 MP4 在 `output/`。可用 `DIFU_CACHE` 指定幽明版专用的工作目录，此时分层视频和两份成片都存入该目录。请为不同版次准备独立目录，防止误用同名分层视频。若要在本地放映页播放，将成片放回 `output/` 即可。

单独重做第十三层时，先执行 `python -B src/extended.py --nocturne render --layers 13 --replace`，然后执行 `python -B src/extended.py --nocturne mux hd verify --replace`。验收覆盖时间戳、帧数、章节、编码、声道和十八层内相邻重复帧。不同显卡与编解码器会影响最后的字节校验值。

场景包默认生成在 `work/nocturne/DIFU_Nocturne_Scenes.zip`。可用 `--out 目录/models` 指定导出位置。解压后每层一个 GLB，单位为米，Y 轴向上，动画按 24 fps 采样。通用相机使用固定的垂直视角中位数，逐帧弧度值保留在 `cameras[0].extras.yfov`。编排机位时建议按整数帧查看桥面切镜，避免软件对切点两侧进行插值。灯光、倒影、光雾、运动模糊、粒子与字版由电影渲染器完成。
