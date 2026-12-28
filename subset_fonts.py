#!/usr/bin/env python3
"""按站点当前用字裁剪中文字体，减小页面加载体积。

完整字体保存在 *.full.woff2，页面实际加载的是同名子集文件。
新增作品后重新运行：python3 subset_fonts.py
依赖：pip install fonttools brotli
"""
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parent
FONTS = ("lxgw-wenkai.woff2", "zcool-xiaowei.woff2")


def site_chars():
    files = list(ROOT.glob("*.html"))
    files += list(ROOT.glob("*.css"))
    files += list((ROOT / "content").glob("*.md"))
    files += list((ROOT / "templates").glob("*.html"))
    files += [ROOT / "works.json", ROOT / "site.js", ROOT / "build.py"]
    chars = set()
    for p in files:
        if p.exists():
            chars.update(p.read_text(encoding="utf-8"))
    chars.update(chr(c) for c in range(0x20, 0x7f))
    chars.update("　·—…“”‘’《》〈〉「」『』【】※→←↑↓©°×÷±•")
    return {c for c in chars if ord(c) >= 0x20 and c not in "\r\n\t"}


def main():
    try:
        from fontTools import subset
    except ImportError:
        print("缺少 fonttools，请先安装：pip install fonttools brotli")
        return 1
    chars = site_chars()
    unicodes = "--unicodes=" + ",".join(f"U+{ord(c):04X}" for c in sorted(chars))
    print(f"站点用字：{len(chars)} 个字符")
    for name in FONTS:
        full = ROOT / (name[:-6] + ".full.woff2")
        out = ROOT / name
        if not full.exists():
            print(f"缺少完整字体：{full.name}，跳过 {name}")
            continue
        tmp = out.with_suffix(".tmp.woff2")
        subset.main([str(full), unicodes, "--flavor=woff2", "--layout-features=*", "--output-file=" + str(tmp)])
        tmp.replace(out)
        print(f"{name}: {full.stat().st_size} -> {out.stat().st_size} bytes")
    return 0


if __name__ == "__main__":
    sys.exit(main())
