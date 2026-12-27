# 鬼神驻籍录

[翻阅人物册](https://mangooding.github.io/DIFU/registry/) · [放大总图](registry.jpg) · [单张卡面](cards/) · [无字原画](plates/) · [正片](https://mangooding.github.io/DIFU/)

[![鬼神驻籍录，按第一至第十八层排列](registry.jpg)](registry.jpg)

本册共 72 位。上方总图保留最初的 18 张驻层卡。新入册的 54 位包含十王、26 位殿内人物和 18 位同驻者。各层均有两位驻守者，兼驻的鬼神可从两处查阅，只计一张卡。

[十殿阎罗](https://mangooding.github.io/DIFU/registry/#kings)的名次据[《玉历宝钞》](https://zh.wikisource.org/wiki/玉曆寶鈔)，殿与层分列。十位殿主对应正片第 7 镜「十王」，十八层依次对应第 11 到 28 镜。人物造型、职司、驻地、兼驻、信物与故事均属影片创作。有关十八层次序的取舍见[考据](../research/十八层考据.md)。

打开本目录的 `index.html`，可按殿、层、职司浏览，也可输入「谢必安」「牛头马面」等名字查找。用方向键或横滑换卡，点击卡面可切换无字原画。在线版可直接下载，离线版选择“打开卡图”后右键或长按保存。地址末尾加 `#14` 可找到钟馗，`#h5` 可查看第五殿，`#f8` 可查看第八层。点击回看会定位到放映厅对应的镜头，按播放键继续。离线回看需按[工程说明](../README.md)准备影片。

## 编辑与制版

- `roll.js` 保存角色、层名、故事和卡面短句。顺序与正片里十八层的顺序一致。
- `courts.js` 收录十殿人物 19–54，`layer-guests.js` 收录驻层人物 55–72。`register.js` 维护驻地和对应镜头，旧卡 01–18 的地址不变。
- `plates/` 收录由 ImageGen 绘制的 18 张原版 PNG 和 54 张从新图集分切的 WebP。原版提示词见 `portraits.json`。复用现有画稿即可重新排版。
- `print.html` 与 `marks.js` 分别控制卡面和 18 枚矢量纹章。`sheet.html` 控制总图。`view.js` 与 `registry.css` 控制交互和放映页跳转。
- 制版需要 Node.js、Playwright 和浏览器。Windows 默认使用 Edge，其他系统默认使用 Playwright Chromium，也可设置 `BROWSER_CHANNEL`。原版使用华文行楷、华文楷体、华文中宋和 Georgia。字体缺失时字形可能变化，仓库不打包字体文件。

在项目根目录运行以下命令。仅浏览成品无需安装依赖。

```sh
npm install --no-save --package-lock=false playwright
# 没有本机 Edge 时，可安装 Playwright Chromium
npx playwright install chromium
node registry/export.cjs
```

运行 `node registry/export.cjs 4 8` 可只重排编号 04、08 的卡，`node registry/export.cjs --sheet` 会以现有卡面重做原版十八层总图。网页只读取本地静态资源，更新后可直接刷新。许可见[项目说明](../README.md#许可与署名)。
