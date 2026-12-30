#!/usr/bin/env python3
"""鸠之巢 · 站点生成器

内容源只有一处：content/*.md（front matter + Markdown 正文）

运行：
    python3 build.py

自动生成：
  · 正文页（<slug>.html，或 works/<slug>.html）
  · works.json
  · 卷宗目录的卡片与筛选标签
  · 首页精选与篇数
  · 每篇正文页的上一篇 / 下一篇

只依赖 Python 标准库。不加内容也能安全地反复运行。
"""
from pathlib import Path
import html
import json
import re
import sys

ROOT = Path(__file__).resolve().parent
NESTED = (ROOT / "works").is_dir() and (ROOT / "works" / "index.html").exists()
CONTENT = ROOT / "content"
TEMPLATE = ROOT / "templates" / "reader.html"
DATA = ROOT / "assets" / "data" / "works.json" if (ROOT / "assets" / "data").is_dir() else ROOT / "works.json"
WORKS_PAGE = ROOT / "works" / "index.html" if NESTED else ROOT / "works.html"
INDEX_PAGE = ROOT / "index.html"
BASE = "/works/" if NESTED else "/"
INDEX_URL = "/works/" if NESTED else "/works.html"
DEFAULT_AUTHOR = "南朝启华"


def esc(s):
    return html.escape(str(s or ""), quote=True)


# ---------- front matter ----------

def parse_doc(text):
    meta = {}
    body = text
    m = re.match(r"^---\n(.*?)\n---\n?", text, re.S)
    if m:
        body = text[m.end():]
        for line in m.group(1).splitlines():
            line = line.strip()
            if not line or line.startswith("#") or ":" not in line:
                continue
            k, v = line.split(":", 1)
            k, v = k.strip(), v.strip()
            if v.startswith("[") and v.endswith("]"):
                v = [x.strip().strip("'\"") for x in v[1:-1].split(",") if x.strip()]
            elif v.lower() in ("true", "false"):
                v = v.lower() == "true"
            meta[k] = v
    return meta, body.strip()


# ---------- markdown（只支持正文常用的几种） ----------

def md_inline(s):
    s = html.escape(s, quote=False)
    s = re.sub(r"`([^`]+)`", r"<code>\1</code>", s)
    s = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", s)
    s = re.sub(r"(?<!\*)\*(?!\*)(.+?)(?<!\*)\*(?!\*)", r"<em>\1</em>", s)
    s = re.sub(r"\[([^\]]+)\]\(([^)\s]+)\)", r'<a href="\2">\1</a>', s)
    return s


def md_to_html(md):
    blocks = re.split(r"\n\s*\n", md.strip())
    out = []
    for b in blocks:
        lines = [l.strip() for l in b.splitlines() if l.strip()]
        if not lines:
            continue
        if all(l.startswith(">") for l in lines):
            inner = "".join(l.lstrip(">").strip() + "" for l in lines)
            out.append("<blockquote><p>" + md_inline(inner) + "</p></blockquote>")
            continue
        if len(lines) == 1 and re.fullmatch(r"-{3,}", lines[0]):
            out.append("<hr>")
            continue
        m = re.match(r"^(#{1,3})\s+(.*)$", lines[0])
        if m:
            level = len(m.group(1)) + 1  # # -> h2, ## -> h3, ### -> h4
            out.append(f"<h{level}>{md_inline(m.group(2))}</h{level}>")
            continue
        if all(re.match(r"^[-*]\s+", l) for l in lines):
            items = "".join(f"<li>{md_inline(re.sub(r'^[-*]\s+', '', l))}</li>" for l in lines)
            out.append("<ul>" + items + "</ul>")
            continue
        if all(re.match(r"^\d+\.\s+", l) for l in lines):
            items = "".join(f"<li>{md_inline(re.sub(r'^\d+\.\s+', '', l))}</li>" for l in lines)
            out.append("<ol>" + items + "</ol>")
            continue
        # 普通段落：保留单行换行（诗行/分行文本）
        out.append("<p>" + "<br>".join(md_inline(l) for l in lines) + "</p>")
    return "\n".join(out)


# ---------- 读内容 ----------

def plain_text(md):
    t = re.sub(r"[#>*`\[\]()!-]", "", md)
    t = re.sub(r"\s+", " ", t).strip()
    return t


def load_works():
    if not CONTENT.is_dir():
        return []
    items = []
    for p in sorted(CONTENT.glob("*.md")):
        meta, body = parse_doc(p.read_text(encoding="utf-8"))
        if not meta.get("title"):
            print(f"跳过（缺 title）：{p.name}")
            continue
        slug = p.stem
        summary = meta.get("summary") or (plain_text(body)[:60])
        items.append({
            "slug": slug,
            "title": str(meta.get("title", slug)),
            "subtitle": str(meta.get("subtitle", "")),
            "author": str(meta.get("author", "") or DEFAULT_AUTHOR),
            "date": str(meta.get("date", "")),
            "type": str(meta.get("type", "")),
            "tags": meta.get("tags", []) if isinstance(meta.get("tags"), list) else [],
            "meta": str(meta.get("meta", "")),
            "summary": summary,
            "featured": bool(meta.get("featured", False)),
            "frontispiece": bool(meta.get("frontispiece", False)),
            "poem": bool(meta.get("poem", False)),
            "note": str(meta.get("note", "")),
            "order": int(meta.get("order", 0) or 0),
            "_body": body,
        })
    items.sort(key=lambda w: (0 if w.get("frontispiece") else 1, -(int(w["date"].replace("-", "")) if w["date"] else 0), w["order"] or 9999, w["slug"]))
    n = 0
    for w in items:
        if w.get("frontispiece"):
            w["id"] = "卷首"
        else:
            n += 1
            w["id"] = f"{n:03d}"
    return items


# ---------- 渲染 ----------

def render_reader(tpl, w, content_html):
    out = tpl
    out = out.replace("{{title}}", esc(w["title"]))
    out = out.replace("{{description}}", esc(w["summary"]))
    out = out.replace("{{id}}", esc(w["id"]))
    out = out.replace("{{type}}", esc(w["type"]))
    out = out.replace("{{date}}", esc(w["date"]))
    sub = f'        <p class="reader-sub">{esc(w["subtitle"])}</p>' if w["subtitle"] else ""
    author = f'        <p class="reader-author">作者 · {esc(w["author"])}</p>' if w["author"] else ""
    meta_txt = w["meta"] or " · ".join(w["tags"])
    meta = f'          <span>{esc(meta_txt)}</span>' if meta_txt else ""
    note = f'        <span class="reader-note">{esc(w["note"])}</span>' if w["note"] else ""
    prose_class = " prose--poem" if w.get("poem") else ""
    indent = "\n".join("        " + line for line in content_html.splitlines())
    out = out.replace("{{subtitle}}", sub)
    out = out.replace("{{author}}", author)
    out = out.replace("{{meta}}", meta)
    out = out.replace("{{note}}", note)
    out = out.replace("{{prose_class}}", prose_class)
    out = out.replace("{{content}}", indent)
    return out


def card(w, indent=8, reveal=False):
    pad = " " * indent
    tags = ",".join(w.get("tags") or [])
    author = f'\n{pad}  <p class="work__author">作者 · {esc(w.get("author", ""))}</p>' if w.get("author") else ""
    sub = ""
    if w.get("subtitle"):
        sub = f'\n{pad}  <p class="work__sub">{esc(w["subtitle"])}</p>'
    rel = " data-reveal" if reveal else ""
    return (
        f'{pad}<a class="work" href="{BASE}{esc(w["slug"])}.html" data-tags="{esc(tags)}"{rel}>'
        f'\n{pad}  <div class="work__top"><span>{esc(w.get("id", ""))} / {esc(w.get("date", ""))}</span>'
        f'<span class="work__tag">{esc(w.get("type", ""))}</span></div>'
        f'\n{pad}  <h2 class="work__title">{esc(w.get("title", ""))}</h2>{author}{sub}'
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
    return True


def main():
    works = load_works()
    if not works:
        print("content/ 下没有可用文章，跳过"); return 1

    # 删掉已不存在的旧正文页（content 里删掉或改名后清理）
    old_slugs = set()
    if DATA.exists():
        try:
            old = json.loads(DATA.read_text(encoding="utf-8"))
            old_slugs = {w.get("slug") for w in old.get("works", []) if w.get("slug")}
        except Exception:
            pass
    for s in old_slugs - {w["slug"] for w in works}:
        page = (ROOT / "works" / f"{s}.html") if NESTED else (ROOT / f"{s}.html")
        if page.exists():
            page.unlink()
            print(f"删除旧页：{page.name}")

    tpl = TEMPLATE.read_text(encoding="utf-8")
    for w in works:
        body = w.pop("_body")
        page_html = render_reader(tpl, w, md_to_html(body))
        page = (ROOT / "works" / f'{w["slug"]}.html') if NESTED else (ROOT / f'{w["slug"]}.html')
        page.write_text(page_html, encoding="utf-8")

    # works.json
    data = {
        "updated": max((w["date"] for w in works), default=""),
        "works": [{k: w[k] for k in ("id", "slug", "title", "subtitle", "author", "type", "date", "tags", "summary", "featured", "frontispiece", "poem")} for w in works],
    }
    DATA.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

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

    # 首页：篇数与精选
    put_block(INDEX_PAGE, "COUNT", f'{len(works):03d}')
    featured = [w for w in works if w.get("featured")] or works[:2]
    put_block(INDEX_PAGE, "FEATURED", "\n".join(card(w, indent=10, reveal=True) for w in featured))

    # 正文页：上一篇 / 下一篇
    for i, w in enumerate(works):
        page = (ROOT / "works" / f'{w["slug"]}.html') if NESTED else (ROOT / f'{w["slug"]}.html')
        prev = works[i - 1] if i > 0 else None
        nxt = works[i + 1] if i < len(works) - 1 else None
        left = f'<a href="{BASE}{esc(prev["slug"])}.html">← 上一篇：{esc(prev["title"])}</a>' if prev else f'<a href="{INDEX_URL}">← 目录</a>'
        right = f'<a href="{BASE}{esc(nxt["slug"])}.html">下一篇：{esc(nxt["title"])} →</a>' if nxt else f'<a href="{INDEX_URL}">目录 →</a>'
        put_block(page, "PREVNEXT", f"        {left}\n        {right}")

    print(f"完成：{len(works)} 篇")
    return 0


if __name__ == "__main__":
    sys.exit(main())
