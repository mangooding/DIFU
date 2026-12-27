# 鬼神驻籍录

[翻阅人物册](https://mangooding.github.io/DIFU/registry/) · [放大总图](registry.jpg) · [单张卡面](cards/) · [无字原画](plates/) · [正片](https://mangooding.github.io/DIFU/)

[![鬼神驻籍录，按第一至第十八层排列](registry.jpg)](registry.jpg)

第 11 至 28 镜各有一位驻层者。钟馗在枉死城掌灯，白无常让镜子转向旁人的位置。角色取意于中国民间传说，驻层、职司、信物与故事均为影片设定。有关十八层次序的取舍见[考据](../research/十八层考据.md)。

打开本目录的 `index.html`，点击总览，或用方向键、指尖横滑换层。点击卡面可切换无字原画。在线版可直接下载，离线版选择“打开卡图”后右键或长按保存。地址末尾加 `#14` 可直接找到钟馗。点击“回看此层”会定位到放映厅对应的镜头，按播放键继续。离线回看需按[工程说明](../README.md)准备影片。

## 编辑与制版

- `roll.js` 保存角色、层名、故事和卡面短句。顺序与正片里十八层的顺序一致。
- `plates/` 收录 18 张由 ImageGen 逐张生成的无字 PNG。`portraits.json` 记录统一美术说明与每张原画的独立提示词。复用原画即可重新排版。
- `print.html` 与 `marks.js` 分别控制卡面和 18 枚矢量纹章。`sheet.html` 控制总图。`view.js` 与 `registry.css` 控制交互和放映页跳转。
- 制版需要 Node.js、Playwright 和浏览器。Windows 默认使用 Edge，其他系统默认使用 Playwright Chromium，也可设置 `BROWSER_CHANNEL`。原版使用华文行楷、华文楷体、华文中宋和 Georgia。字体缺失时字形可能变化，仓库不打包字体文件。

在项目根目录运行以下命令。仅浏览成品无需安装依赖。

```sh
npm install --no-save --package-lock=false playwright
# 没有本机 Edge 时，可安装 Playwright Chromium
npx playwright install chromium
node registry/export.cjs
```

运行 `node registry/export.cjs 4 8` 可只重排第四、八层，`node registry/export.cjs --sheet` 会以现有卡面重做总图。网页只读取本地静态资源，更新后可直接刷新。许可见[项目说明](../README.md#许可与署名)。
