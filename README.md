# 鸠之巢 · The nest of Streptopelia

倦鸟的归栖地 —— 纯文字、纯静态的个人档案馆（扁平结构，方便网页一次上传）。

## 文件

- `index.html` 首页（文字开屏 + 首屏）
- `works.html` 卷宗目录（由 `build.py` 生成卡片与筛选标签）
- `juan-qi.html` / `jie-yue-zhe.html` 两篇示例卷宗
- `about.html` 关于；`404.html` 找不到页面
- `style.css` 全部样式（含字体声明）
- `site.js` 开屏 / 筛选 / 阅读工具 / 留声机
- `works.json` 卷宗清单（**唯一需要维护的数据**）
- `build.py` 内容生成器
- `lxgw-wenkai.woff2` `zcool-xiaowei.woff2` `cormorant-*.woff2` `jetbrains-mono-*.woff2` 自托管开源字体
- `FONT-LICENSES.txt` 字体许可

## 添加一篇新卷宗

1. 复制 `juan-qi.html`，改名为新文件名（如 `xin-pian.html`）
2. 改标题、日期、标签、正文
3. 在 `works.json` 的 `works` 数组里加一条，`slug` 写文件名；想上首页精选就写 `"featured": true`
4. 运行：

```bash
python3 build.py
```

脚本会自动更新卷宗目录卡片、筛选标签、首页精选和篇数、以及每篇前后的「上一篇/下一篇」

HTML 里 `<!-- XXX:START -->` 与 `<!-- XXX:END -->` 之间的内容都是生成的，不用手改

## 添加图片（以后）

图片放根目录，正文里写 `<img src="/xxx.jpg" alt="说明">`。目前站点按纯文字版运行，未放图片。

## 添加背景音乐

音频命名为 `bgm.mp3` 放根目录，刷新后右下角自动出现留声机；没有文件时整条隐藏。

## 本地预览

```bash
python3 -m http.server 8000
```
访问 `http://127.0.0.1:8000/`。
