# 鬼神入境 · 108 秒版

本版从第 36 秒进入拔舌层，第 78 秒回到地藏。原片前十镜和末六镜沿用原来的光效、运镜和剪辑。电影中人物的出场顺序沿用人物册，出场时间由 `src/incarnate.py` 的帧表决定。MP4 内嵌 34 个章节。

`01.png` 到 `18.png` 是依据 `registry/plates/` 对应原画用 ImageGen 独立制作的透明人物素材。第十层沿用原片的牛首意象，改用 `court.png` 作为牛头背后的环形庭院。`letters/` 保存全分辨率中文字版。人物动作、器物、气流及镜头变化由代码生成。

在项目根目录使用原工程的 Python 环境、OpenGL 3.3 与 FFmpeg 执行以下命令。

```powershell
python -B src/passage.py
python -B src/incarnate.py court --width 960 --checks .15 .55 .85
python -B src/incarnate.py opening court return
python -B src/incarnate.py mux
ffmpeg -n -i output/DIFU_Incarnate_4K.mp4 -map 0:v:0 -map 0:a:0 -map_chapters 0 -vf "scale=1920:1080:flags=lanczos+accurate_rnd:in_color_matrix=bt709:out_color_matrix=bt709,format=yuv420p" -c:v libx264 -threads 6 -preset veryfast -crf 16.5 -x264-params "keyint=48:min-keyint=1:scenecut=32:aq-mode=3:aq-strength=0.84" -colorspace bt709 -color_trc bt709 -color_primaries bt709 -color_range tv -c:a copy -movflags +faststart output/DIFU_Incarnate_HD.mp4
```

第二行用于抽检，可加 `--layers 2 7 18` 筛选层号。三个部分可分别重渲。视频中间文件与女声混音位于 `work/incarnate/`。合成输出为 `output/DIFU_Incarnate_4K.mp4`。若要覆盖已生成的本版 4K 文件，在 `mux` 命令后加 `--replace`。最后一行从 4K 缩小生成 1080p，保留章节和原有 AAC 音轨。原版 `DIFU_4K.mp4` 不受影响。

- `src/puppet.py` 保存按 320 × 480 坐标标注的脸、肩、腕和器物位置，控制骨骼权重、动作节奏、景深方向与摄像机透视。人物是以原画为纹理的可变形曲面，视角限于原画可见一侧。
- `src/skin.vert`、`src/skin.frag` 负责曲面投影、局部快门、眼睑和受光。`src/players.py` 将人物和场景相机、前景粒子、体雾与字版合成。
- `src/relics.py` 和同名着色器从逐帧投影的器物位置发射丝线、火星、水珠、米粒和朱墨。`src/atmosphere.frag` 负责近景雾和光晕。
- `src/passage.py` 在第 36 秒处插入 8 个小节，延续《渡声》的三位女声和 80 BPM。人声采样许可及署名见 [audio/CREDITS.md](../audio/CREDITS.md)。
