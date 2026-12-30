# 鸠之巢 · The nest of Streptopelia

倦鸟的归栖地 —— 纯文字、纯静态的个人档案馆。

**内容只维护 `content/*.md`，其余都会自动生成。**

## 发布一篇新作品

1. 打开 GitHub 仓库，点 **Add file → Create new file**
2. 文件名填 `content/你的文件名.md`（如 `content/xin-pian.md`）
3. 写下 front matter 与正文（见下）
4. 点 **Commit changes**

提交后 GitHub Actions 会自动运行 `build.py`，生成正文页、更新目录/首页/前后篇链接，
再由 GitHub Pages 发布。通常两三分钟后线上可见。

## 文件写法

```markdown
---
title: 新篇名
subtitle: English subtitle（可省）
author: 作者署名（可省；不写默认南朝启华）
date: 2026-12-30
type: 短篇
tags: [短篇, 夜]
summary: 列表里显示的一句话简介
featured: true        # 可选：是否上首页精选
note: 备注（可省，显示在标题下）
order: 1              # 可选：同日期时的排序，小的在前
frontispiece: true    # 可选：卷首作品，置顶并显示「卷首」编号
poem: true            # 可选：诗歌类正文，居中排列且取消首行缩进
---
正文用 Markdown 写。

段落之间空一行。

## 小标题

> 引用

**粗体**、*斜体*、`代码`、[链接](https://example.com)
```

支持：段落、`#`/`##`/`###` 标题、`>` 引用、`-` / `1.` 列表、`---` 分隔线、粗体、斜体、行内代码、链接。暂不支持图片语法，需要时用 `<img src="/xxx.jpg" alt="">`。

## 目录

```
content/                 内容源（只改这里）
templates/reader.html    正文页模板
build.py                 生成器（纯 Python 标准库）
.github/workflows/       自动构建
works.json               生成物
works.html / index.html  含生成区域
<slug>.html              由 content 生成的正文页
```

`works.json`、`works.html`、`index.html` 的生成区域、正文页，都不用手改。

## 本地预览

```bash
python3 build.py
python3 -m http.server 8000
```

访问 `http://127.0.0.1:8000/`。也可以 `git commit` 后让 Actions 重复生成。

## 其它

- 背景音乐：把 `bgm.mp3` 放根目录即可
- 字体：霞鹜文楷、站酷小薇、Cormorant Garamond、JetBrains Mono，均为 OFL
- 中文字体使用按当前站点用字生成的子集；新增作品后可运行 `python3 subset_fonts.py` 重新裁剪（GitHub Actions 会自动执行），需要 `fonttools` 与 `brotli`
- 许可：见 `FONT-LICENSES.txt`
