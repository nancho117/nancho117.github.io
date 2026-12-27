#!/usr/bin/env python3
"""鸠之巢 · 内容生成器

只维护 works.json，然后运行：

    python3 build.py

会自动同步生成：
  · 首页「卷宗精选」与卷宗篇数
  · 卷宗目录的卡片与筛选标签
  · 每篇卷宗页脚的前后篇链接

生成内容只会写入 HTML 里 <!-- XXX:START --> 与 <!-- XXX:END --> 之间的区域，
标记外的手写内容不受影响。无论扁平根目录还是 works/ 子目录结构都能识别。
"""
from pathlib import Path
import html
import json
import re
import sys

ROOT = Path(__file__).resolve().parent
NESTED = (ROOT / "works").is_dir() and (ROOT / "works" / "index.html").exists()
DATA = ROOT / "assets" / "data" / "works.json" if (ROOT / "assets" / "data" / "works.json").exists() else ROOT / "works.json"
WORKS_PAGE = ROOT / "works" / "index.html" if NESTED else ROOT / "works.html"
INDEX_PAGE = ROOT / "index.html"
BASE = "/works/" if NESTED else "/"
INDEX_URL = "/works/" if NESTED else "/works.html"


def esc(s):
    return html.escape(str(s or ""), quote=True)


def card(w, indent=8, reveal=False):
    pad = " " * indent
    tags = ",".join(w.get("tags") or [])
    sub = ""
    if w.get("subtitle"):
        sub = f'\n{pad}  <p class="work__sub">{esc(w["subtitle"])}</p>'
    rel = " data-reveal" if reveal else ""
    return (
        f'{pad}<a class="work" href="{BASE}{esc(w["slug"])}" data-tags="{esc(tags)}"{rel}>'
        f'\n{pad}  <div class="work__top"><span>{esc(w.get("id", ""))} / {esc(w.get("date", ""))}</span>'
        f'<span class="work__tag">{esc(w.get("type", ""))}</span></div>'
        f'\n{pad}  <h2 class="work__title">{esc(w.get("title", ""))}</h2>{sub}'
        f'\n{pad}  <p class="work__summary">{esc(w.get("summary", ""))}</p>'
        f'\n{pad}  <span class="work__more">阅读全文 →</span>'
        f'\n{pad}</a>'
    )


def put_block(path, marker, content):
    if not path.exists():
        print(f"跳过，文件不存在：{path}")
        return False
    t = path.read_text(encoding="utf-8")
    pat = re.compile(
        r"(<!--\s*" + re.escape(marker) + r":START\s*-->)(.*?)(<!--\s*" + re.escape(marker) + r":END\s*-->)",
        re.S,
    )
    if not pat.search(t):
        print(f"跳过，找不到 {marker} 标记：{path}")
        return False
    t2 = pat.sub(lambda m: m.group(1) + "\n" + content + "\n" + m.group(3), t, count=1)
    if t2 != t:
        path.write_text(t2, encoding="utf-8")
        print(f"已更新 {path.relative_to(ROOT)} · {marker}")
    else:
        print(f"无变化 {path.relative_to(ROOT)} · {marker}")
    return True


def main():
    if not DATA.exists():
        print(f"找不到 {DATA}"); return 1
    data = json.loads(DATA.read_text(encoding="utf-8"))
    works = data.get("works", [])

    # 卷宗目录：筛选标签
    tags = ["全部"]
    for w in works:
        for t in w.get("tags") or []:
            if t not in tags:
                tags.append(t)
    chip_html = "\n".join(
        f'        <button class="chip" type="button" aria-pressed="{"true" if i == 0 else "false"}">{esc(t)}</button>'
        for i, t in enumerate(tags)
    )
    put_block(WORKS_PAGE, "CHIPS", chip_html)

    # 卷宗目录：卡片
    put_block(WORKS_PAGE, "WORKS", "\n".join(card(w, indent=8) for w in works))

    # 首页：篇数
    put_block(INDEX_PAGE, "COUNT", f'{len(works):03d}')

    # 首页：精选
    featured = [w for w in works if w.get("featured")] or works[:2]
    put_block(INDEX_PAGE, "FEATURED", "\n".join(card(w, indent=10, reveal=True) for w in featured))

    # 每篇：前后链接
    for i, w in enumerate(works):
        page = (ROOT / "works" / w["slug"]) if NESTED else (ROOT / w["slug"])
        if not page.exists():
            print(f"跳过，正文页不存在：{page}")
            continue
        prev = works[i - 1] if i > 0 else None
        nxt = works[i + 1] if i < len(works) - 1 else None
        left = f'<a href="{BASE}{esc(prev["slug"])}">← 上一篇：{esc(prev["title"])}</a>' if prev else f'<a href="{INDEX_URL}">← 目录</a>'
        right = f'<a href="{BASE}{esc(nxt["slug"])}">下一篇：{esc(nxt["title"])} →</a>' if nxt else f'<a href="{INDEX_URL}">目录 →</a>'
        put_block(page, "PREVNEXT", f"        {left}\n        {right}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
