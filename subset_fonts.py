#!/usr/bin/env python3
"""按站点当前用字裁剪字体，减小页面加载体积。

完整字体保存在 *.full.woff2，页面实际加载的是同名子集文件。
不同字体按用途裁剪：中文正文字体覆盖全站文字，标题字体只保留标题用字，西文字体只保留当前站点出现的拉丁字符。
新增作品后重新运行：python3 subset_fonts.py
依赖：pip install fonttools brotli
"""
from pathlib import Path
import html
import re
import sys

ROOT = Path(__file__).resolve().parent
CJK_FONTS = {"lxgw-wenkai.woff2": "all", "zcool-xiaowei.woff2": "display"}
LATIN_FONTS = ("cormorant-400.woff2", "cormorant-400-italic.woff2", "cormorant-600.woff2", "jetbrains-mono-400.woff2", "jetbrains-mono-500.woff2")
PUNCT = "　·—…“”‘’《》〈〉「」『』【】※→←↑↓©°×÷±•"


def read(p):
    return p.read_text(encoding="utf-8")


def base_chars():
    chars = set(chr(c) for c in range(0x20, 0x7f))
    chars.update(PUNCT)
    return chars


def all_site_chars():
    files = list(ROOT.glob("*.html")) + list(ROOT.glob("*.css"))
    files += list((ROOT / "content").glob("*.md"))
    files += list((ROOT / "templates").glob("*.html"))
    files += [ROOT / "works.json", ROOT / "site.js", ROOT / "build.py"]
    chars = base_chars()
    for p in files:
        if p.exists():
            chars.update(read(p))
    return {c for c in chars if ord(c) >= 0x20 and c not in "\r\n\t"}


def strip_tags(fragment):
    return html.unescape(re.sub(r"<[^>]+>", " ", fragment))


def display_chars():
    chars = base_chars()
    display_classes = ("brand__zh", "section-title", "cover__title", "hero__title", "work__title", "page-head__title", "reader-title", "lost__code", "keeper-name")
    for p in ROOT.glob("*.html"):
        s = read(p)
        for m in re.finditer(r"<([a-zA-Z0-9]+)[^>]*class=\"([^\"]*)\"[^>]*>(.*?)</\1>", s, re.S):
            if any(c in m.group(2).split() for c in display_classes):
                chars.update(strip_tags(m.group(3)))
        for m in re.finditer(r"<h[1-4](?:\s[^>]*)?>(.*?)</h[1-4]>", s, re.S):
            chars.update(strip_tags(m.group(1)))
        for m in re.finditer(r"<article class=\"prose[^\"]*\">(.*?)</article>", s, re.S):
            p1 = re.search(r"<p[^>]*>(.*?)</p>", m.group(1), re.S)
            if p1:
                t = strip_tags(p1.group(1)).strip()
                if t:
                    chars.update(t[:3])
    return {c for c in chars if ord(c) >= 0x20 and c not in "\r\n\t"}


def subset_font(name, mode, chars):
    from fontTools import subset
    full = ROOT / (name[:-6] + ".full.woff2")
    out = ROOT / name
    if not full.exists():
        print(f"缺少完整字体：{full.name}，跳过 {name}")
        return
    unicodes = "--unicodes=" + ",".join(f"U+{ord(c):04X}" for c in sorted(chars))
    tmp = out.with_suffix(".tmp.woff2")
    subset.main([str(full), unicodes, "--flavor=woff2", "--layout-features=*", "--output-file=" + str(tmp)])
    tmp.replace(out)
    print(f"{name}: {full.stat().st_size} -> {out.stat().st_size} bytes")


def main():
    try:
        import fontTools  # noqa: F401
    except ImportError:
        print("缺少 fonttools，请先安装：pip install fonttools brotli")
        return 1
    all_chars = all_site_chars()
    disp_chars = display_chars()
    print(f"全站用字：{len(all_chars)} 个字符；标题用字：{len(disp_chars)} 个字符")
    for name, mode in CJK_FONTS.items():
        subset_font(name, mode, all_chars if mode == "all" else disp_chars)
    for name in LATIN_FONTS:
        subset_font(name, "latin", all_chars)
    return 0


if __name__ == "__main__":
    sys.exit(main())
