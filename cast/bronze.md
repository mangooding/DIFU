# 三维版　DIFU / BRONZE

[观看三维版](https://mangooding.github.io/DIFU/?edition=bronze) · [4K 与高清成片](https://github.com/mangooding/DIFU/releases/tag/v4.0.0) · [十八位动画角色 GLB](https://github.com/mangooding/DIFU/releases/download/v4.0.0/DIFU_Bronze_Characters.zip)

白无常转过身时，先看见他背上的衣纹，再看见从袖子里探出的手。转到正面，掌中的小镜已经接住了日光。

三维版把十八位驻层者塑成一组矿彩、金饰和漆面的神像。每位保留六秒。第 36 秒至 144 秒使用新的三维镜头，片头十章和尾声六章复用原电影画面。女声吟唱《渡声》和拟音沿用加长版混音，34 章的时间点与[加长版](extended.md)一致。新机位在章节内部剪切。

## 模型

每层各有一个 GLB。可在支持 glTF 2.0 动画的软件里查看，或在 Blender 中导入。模型单位为米，Y 轴朝上，正面沿 +Z。切换到动画时间轴，按 24 fps 查看六秒表演。角色的眼睑、眉弓、眼珠、口部、下颌与头饰有独立控制。GLB 保留人物、道具和主要机关，使用通用材质。电影中的远景、灯光、烟尘、光晕与字幕由渲染器另行制作。

| 时间 | 层 · 驻层者 | 机位与动作 |
| --- | --- | --- |
| 00:36 | 拔舌 · 长舌鬼 | 绕过背纹，左掌抬起，口边的绯色长绸向钟身扬起。 |
| 00:42 | 剪刀 · 红线娘 | 持剪的手从侧面转到镜头前，身后巨剪同时合拢。 |
| 00:48 | 铁树 · 山魈 | 从面部撤到全身。左腕两次摇铃，右手握住木杖。 |
| 00:54 | 孽镜 · 白无常 | 沿帽翅绕到镜面，手镜与大镜先后见光。 |
| 01:00 | 蒸笼 · 掌甑婆 | 右手托笼，左手掀盖。机位沿着向上敞开的甑口移动。 |
| 01:06 | 铜柱 · 旱魃 | 自眉心的金纹退向柱阵，伸指向上引火。 |
| 01:12 | 刀山 · 马面 | 高举刀背，沉膝挥斩。近景跟到刀身落定。 |
| 01:18 | 冰山 · 黑无常 | 双手牵住铁链两端，提起、急拽，冰壁开裂。 |
| 01:24 | 油锅 · 饿鬼 | 合掌捧火，俯首，再向油面托举。 |
| 01:30 | 牛坑 · 牛头 | 压低双角再仰首，日轮在角后升起。 |
| 01:36 | 石压 · 负碑鬼 | 从背碑一侧看到肩背下沉，再沿手臂抬升。 |
| 01:42 | 舂臼 · 夜叉 | 两手同执一杵，在第 1.5 秒与 4.5 秒击入石臼。 |
| 01:48 | 血池 · 水鬼 | 掌心轻倾，舟灯随水纹远去。 |
| 01:54 | 枉死 · 钟馗 | 由背面绕到提灯一侧，两排灯罩依次升起。 |
| 02:00 | 磔刑 · 缀玉鬼 | 抬针、引线、拉紧，身后的玉盘随腕转动。 |
| 02:06 | 火山 · 罗刹 | 从面部退到火山口，掌上火莲逐瓣展开。 |
| 02:12 | 石磨 · 磨鬼 | 拈钱转指，对应背后内外磨盘的逆转。 |
| 02:18 | 刀锯 · 崔判官 | 一手执笔，一手持册。朱笔收锋，巨册翻开，接回地藏。 |

## 从源码渲染

使用项目根目录的 Python 依赖、桌面 OpenGL 3.3、FFmpeg 与 ffprobe。在项目根目录运行以下命令。

```powershell
$env:OPENBLAS_NUM_THREADS='1'
$env:OMP_NUM_THREADS='1'
python -B src/extended_score.py
python -B src/cinema4.py
python -B src/extended.py --bronze render hd verify
python -B src/glb4.py
```

如果已有 `work/extended/score.wav`，可跳过配乐生成。第二条 Python 命令为每位角色取四帧机位样本，结果保存在 `work/bronze`。第三条命令渲染到 `output/DIFU_Bronze_4K.mp4`、`output/DIFU_Bronze_HD.mp4`，检查时间戳、帧数、重复帧、色彩、声道和章节，再生成校验值。最后一条命令把角色包写入 `work/bronze/DIFU_Bronze_Characters.zip`。

设置 `DIFU_CACHE` 可将三维版的中间视频片段放在另一块盘。逐层落盘后可以续作。重做某层时例如执行 `python -B src/extended.py --bronze render --layers 14 --replace`，随后执行 `python -B src/extended.py --bronze mux hd verify --replace`。不带 `--bronze` 的原命令仍用于鬼神加长版。

| 制作环节 | 可编辑文件 |
| --- | --- |
| 网格、法线、局部坐标 | [bronze4.py](../src/bronze4.py) |
| 面部与发冠、衣装与肢体 | [masks4.py](../src/masks4.py) · [vestments4.py](../src/vestments4.py) |
| 步伐、逆向运动学、器物与机关 | [blocking4.py](../src/blocking4.py) · [implements4.py](../src/implements4.py) |
| 场地、相机与透视 | [dais4.py](../src/dais4.py) |
| 投影、阴影、粒子、景深与调色 | [cinema4.py](../src/cinema4.py) · [表面材质](../src/sculpt4.frag) · [后期](../src/grade4.frag) |
| 素材导出与动画校验 | [glb4.py](../src/glb4.py) |
| 配乐、音色与署名 | [extended_score.py](../src/extended_score.py) · [CREDITS](../audio/CREDITS.md) |

人物、器物、台面与机关是三维网格。远处的山河与城市沿用原版绘景，通过相机射线投影。人物为风格化彩塑，背面与衣纹是根据角色身份新设计的造型。
