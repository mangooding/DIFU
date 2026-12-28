# 绘卷版　DIFU / INK

[放映厅](https://mangooding.github.io/DIFU/?edition=ink) · [孽镜](https://mangooding.github.io/DIFU/?edition=ink#depth-04) · [枉死](https://mangooding.github.io/DIFU/?edition=ink#depth-14) · [下载](https://github.com/mangooding/DIFU/releases/tag/v7.0.0)

第四层，白无常略一转腕，掌中镜和天边的巨镜短暂相合。第十三层，纸船照亮水鬼的双手。那团亮色留在画上，等下一笔墨散去，钟馗已经提起了灯。

![白无常举镜](../art/ink.jpg)

## 画中人

绘卷版沿用《渡声》女声吟唱、原片头十章与尾声六章。00:36 至 02:24 的十八层重绘为平面动画，每层六秒，一共 2,592 帧。每位鬼神的身份与职责都是影片设定，参见[考据](../research/十八层考据.md)和[逐层动作](extended.md)。

- **画底**　每层取一幅画，使用 `art/11.png` 至 `art/28.png`，第十层改用 `cast/court.png`。镜头在一张画上平移或改变取景范围。山体、街道和天际线随画面一起移动。渲染这版无需三维场景、角色模型或 GLB。
- **人物**　`cast/01.png` 至 `cast/18.png` 是透明人物原画。[动作节拍](../src/ritual.py)控制提腕、落杵、转颈等阶段。[平面关节](../src/ink7.py)在画上移动头、肩、手、袖与下摆，坐标深度恒为零。人物限于原画画幅与视角，特写镜头只呈现画中的可见部位。眼睑、饰物和光效用[人物着色器](../src/skin.frag)绘制。
- **回应**　法器和脸部各有一个随动作移动的定位点。[场景着色器](../src/response.frag)据此计算镜光、裂冰、蒸汽和水纹。[粒子](../src/relics.py)从同一位置发出。改动人物构图时，回应会随之移动。
- **过场**　[墨迹着色器](../src/ink7.frag)读取相邻两张活动画面，按纸纹、明暗和笔锋方向洇开。17 处衔接各用 10 至 16 帧。转场落在后一层开头，前一层的末段舒缓延长，保持击打时间、唱声和章节起点不动。第二幅画显现后才上字。

## 重建

Windows 下使用 Python 3.14、桌面 OpenGL 3.3 和 PATH 中的 FFmpeg、ffprobe。在仓库根目录执行。建议预留 6 GB 磁盘空间。若已安装本项目依赖，可略过第一条命令。

```powershell
python -m pip install --target .lib -r requirements.txt
$env:OPENBLAS_NUM_THREADS='1'
python -B src/extended_score.py
python -B src/extended.py --ink proof
python -B src/extended.py --ink render hd verify
```

`proof` 生成三张分镜检查图。`render` 自动沿用已完成的分层视频，片头与尾声缓存缺失时从原画重算。默认工作目录为 `work/ink/`，成片保存在 `output/`。如需换盘，请将 `DIFU_CACHE` 设为本版独用的空目录，分层视频与成片都输出到该目录。女声混音仍在 `work/extended/score.wav`。

编辑某一层的动作或构图后，也要重算相邻下一层开头的过场。以第四层为例，以下命令会覆盖本版相应片段和两份成片。

```powershell
python -B src/extended.py --ink render --layers 4 5 --replace
python -B src/extended.py --ink mux hd verify --replace
```

`verify` 核对两份文件的规格、章节和时长，逐帧解码 4K，检查时间戳和十八层连续画面，生成 `master.jpg` 和[文件校验值](../web/v7.0.0.sha256)。每帧在 3840 × 2160 合成，原始绘画的细节受素材分辨率限制。显卡和编码器版本可能影响输出字节。1080p 由母版缩制，复制同一条 AAC 音轨。人声来源与许可见[录音署名](../audio/CREDITS.md)。
