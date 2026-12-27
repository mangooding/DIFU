# 地府·十八层　DIFU / THE EIGHTEEN DEPTHS

**[▶ 在线放映 · Watch now](https://mangooding.github.io/DIFU/)**　点击画面中央的播放键即可观看，支持 1080p、4K 和逐镜选播。

**84 秒　·　24 帧/秒　·　2,016 帧　·　SDR BT.709　·　48 kHz 立体声**

> 人间的一滴雨还悬在瓦当下，酆都已开了一次城门。

[下载 1080p 成片](https://github.com/mangooding/DIFU/releases/download/v1.0.0/DIFU_HD.mp4) · [下载 4K 成片](https://github.com/mangooding/DIFU/releases/download/v1.0.0/DIFU_4K.mp4) · [配乐与人声署名](audio/CREDITS.md) · [十八层考据](research/十八层考据.md)

[![酆都，倒悬于同一片天空的两座城](art/04.png)](https://mangooding.github.io/DIFU/)

跟随一滴雨穿过鬼门、酆都和十八层，回到人间的掌心。影片取材于中国幽冥文化。34 张独立生成的静帧构成了这座地下城市，Python 与 GLSL 负责运镜、透视、光影、飞纸、粒子和转场。全片没有使用视频生成模型。《渡声》由三位女歌者的元音采样编成。

**DIFU / The Eighteen Depths** is an 84-second journey through the Chinese underworld. This repository includes the Python and OpenGL renderer, all 34 input plates, the wordless vocal score, an offline player and production notes. [Download the films](https://github.com/mangooding/DIFU/releases/latest) and place the MP4 files in `output/` before opening `index.html`.

## 观看与图录

**[鬼神驻籍录 · 72 张鬼神卡](https://mangooding.github.io/DIFU/registry/)**　[十殿阎罗](https://mangooding.github.io/DIFU/registry/#kings) · [判官](https://mangooding.github.io/DIFU/registry/#judges) · [阴差](https://mangooding.github.io/DIFU/registry/#guards) · [十八层](https://mangooding.github.io/DIFU/registry/#floors) · [制版说明](registry/)

点进一殿或一层，可查同驻者；也能按姓名、别称和信物查找。用方向键或横滑卡面翻页，点卡面可放大和切换无字画稿。点回看会停在正片对应的一镜，按播放键继续。十位殿主共用「十王」一镜。放映厅与逐镜图录均有通向人物卡的入口。

角色取意于民间传说，驻层、职司、器物和故事均为本片虚构。十八张卡按正片第 11 至 28 镜编排，卡面和原画可独立查看。原有 MP4 保持不变。

[在线放映厅](https://mangooding.github.io/DIFU/)默认播放 1080p。右上角可切换清晰度，点“逐镜图录”可以选中任意一层、查看原图或从该镜播放。按空格播放与暂停，左右键切镜，F 全屏。网页版由 [GitHub Actions](.github/workflows/pages.yml) 在部署时生成适合在线播放的 MP4，下载按钮保留原版成片。

离线观看时，从 [Releases](https://github.com/mangooding/DIFU/releases/latest) 下载影片，放入 `output/`，再用浏览器打开 [index.html](index.html)。如需在图录里查看无字 4K 静帧，可将[静帧包](https://github.com/mangooding/DIFU/releases/download/v1.0.0/DIFU_UHD.zip)解压至工程根目录，或运行 `python -B src/render.py stills` 在本地生成。

| 文件 | 用途 |
| --- | --- |
| [DIFU_4K.mp4](https://github.com/mangooding/DIFU/releases/download/v1.0.0/DIFU_4K.mp4) | 3840 × 2160 放映母版，H.264 / AAC |
| [DIFU_HD.mp4](https://github.com/mangooding/DIFU/releases/download/v1.0.0/DIFU_HD.mp4) | 1920 × 1080 完整放映版，保留同一音轨 |
| [art](art/) · [提示词](art/prompts.md) | 34 张独立生成的 1672 × 941 PNG 原图。文件名是镜号 |
| [UHD](UHD/) | 34 张 3840 × 2160 的 PNG。取每镜中间一帧，包含空间光效与粒子，关闭字版 |
| [type](type/) | 可直接复用的 4K 透明中文标注及片名字版 |
| [audio/score.wav](audio/score.wav) | 无词女声吟唱《渡声》与拟音，48 kHz、24 位、双声道 PCM。附 [VocalSet 人声署名与改编说明](audio/CREDITS.md) |
| [src/chant.py](src/chant.py) | 三位女歌者的元音采样、逐周期变调、连音、滑音与颤音处理。九段原始录音位于 audio 目录，乐谱见 score.py 的 voices 函数 |
| [创作札记](research/创作札记.md) · [十八层考据](research/十八层考据.md) | 幽冥城志、参考片研究和逐层出处 |

## 从素材重建

仓库随附静帧、透明字版、女声采样和混音母带。渲染无需生成模型、API 密钥或联网。已在 Windows、Python 3.14.2、桌面 OpenGL 3.3 和 FFmpeg 9.0.1 上验证。请先将 FFmpeg 和 ffprobe 加入 PATH，预留 3 GB 以上磁盘空间，在仓库根目录执行以下命令。

```powershell
python -m pip install --target .lib -r requirements.txt
python -B src/render.py proof
python -B src/render.py master
python -B src/finish.py
python -B src/finish.py --check
```

`master` 在 3840 × 2160 离屏渲染，每一帧都从镜头参数与静态底图计算。该命令也会生成 UHD 目录。原图经过插值重建和细节增强，空间运动、粒子、文字与合成在目标尺寸计算。底图没有原生 4K 采样精度。HD 由母版经 Lanczos 缩小并复制声音轨。重建时不会调用任何生成模型，画面随机种子和声音随机种子已固定。不同显卡的浮点运算和不同编码器版本可能带来像素差异。

两个成片命令会保护已存在的成片。在确认要替换自己导出的文件时加 `--replace`。重新生成静帧、字版或配乐会改写对应文件，编辑前可复制工程或从源包恢复。

## 如何改片

| 想修改 | 文件和入口 |
| --- | --- |
| 镜头顺序、时长、镜心、变焦、滚转 | [src/edit.py](src/edit.py) 的 names、拍数及 paths。每拍 18 帧。镜号还决定了材质效果，换顺序时保留画面和效果的对应关系 |
| 物理运动和光线 | [src/camera.frag](src/camera.frag) 中的 rain、world 和各镜号分支。左上角为坐标原点 |
| 飞纸、雨线、花瓣、轮回星流与溅水 | [src/particles.py](src/particles.py) 调度 [flight.vert](src/flight.vert) 与 [flight.frag](src/flight.frag) |
| 中文和英文排字 | [src/typeplates.py](src/typeplates.py) 与 [src/letters.frag](src/letters.frag)。修改文案后执行 `python -B src/typeplates.py`。仅重排文字需要华文中宋与 Times New Roman 字体，已有字版可直接用 |
| 配乐、混响、拟音、混音 | [src/score.py](src/score.py)。执行 `python -B src/score.py` 后用 `python -B src/finish.py --rescore` 替换两部已导出影片的音轨，保留视频流。若更改总时长，也应同步改总帧校验、音频时长及页面时间表 |
| 输出采样、编码和音画同步 | [src/render.py](src/render.py) 和 [src/finish.py](src/finish.py) |
| 缩略图验收 | `python -B src/atlas.py work/proof preview 360 4` 输出 work/preview.jpg |

调镜时可以只看少数关键帧。以下两个命令分别检查第 1、5、31 镜的多个时点，并单独重建第 29 镜无字版。第 11–28 镜依次对应十八层。

```powershell
python -B src/render.py samples --width 960 --only 1 5 31
python -B src/render.py stills --only 29
```

## 许可与署名

- [MIT 许可](LICENSE)适用于 `src/` 里的程序、着色器及 `index.html` 的播放器代码。
- 女声采样来自 Wilkins、Seetharaman、Wahl 与 Pardo 的 [VocalSet](https://zenodo.org/records/1442513)，按 [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) 提供。详见[录音来源和改编说明](audio/CREDITS.md)。
- 影片、图像、字版、音乐混音和文字资料随项目公开，供观看、研究和复现。上述 MIT 代码许可不延伸至这些内容。第三方素材沿用各自的许可，其他用途请联系 [mangooding](https://github.com/mangooding)。
