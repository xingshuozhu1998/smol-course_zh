# /// script
# requires-python = ">=3.10"
# dependencies = ["markdown-it-py==3.0.0", "PyYAML==6.0.2", "Pygments==2.19.2", "latex2mathml==3.78.1"]
# ///
"""运行 uv run reader/build.py，从中文课程源文件生成 GitHub Pages 的 docs 目录。"""
import posixpath
import re
import shutil
from collections import Counter
from html import escape
from pathlib import Path
from urllib.parse import urlsplit, urlunsplit

import yaml
from latex2mathml.converter import convert
from markdown_it import MarkdownIt
from pygments import highlight
from pygments.formatters import HtmlFormatter
from pygments.lexers import get_lexer_by_name
from pygments.util import ClassNotFound

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "units/zh"
OUT = ROOT / "docs"
REPO = "https://github.com/xingshuozhu1998/smol-course_zh"
GROUPS = yaml.safe_load((SOURCE / "_toctree.yml").read_text())
PAGES = {s["local"]: s["title"] for g in GROUPS for s in g["sections"]}
FORMATTER = HtmlFormatter(nowrap=True, style="friendly")


def code_html(code, language, attrs):
    try:
        return (
            highlight(
                code,
                get_lexer_by_name(language, stripnl=False, ensurenl=False),
                FORMATTER,
            )
            if language
            else escape(code)
        )
    except ClassNotFound:
        return escape(code)


def prepare(text):
    # 只在围栏外转换上游专用组件。notebook 中的代码和示例输出保留原样。
    def banner(match):
        url = re.search(r'value: "([^"]+)"', match[0])[1]
        notebook = url.split("/notebooks/")[1]
        local = f"notebooks/zh/{notebook}"
        links = f'<a href="{escape(url)}">Google Colab · 英文原版</a>'
        if (ROOT / local).exists():
            links += f' <a href="https://colab.research.google.com/github/xingshuozhu1998/smol-course_zh/blob/main/{local}">Google Colab · 中文 notebook</a>'
        else:
            links += " <span>上游仓库尚未提供此 notebook，可按本节正文练习。</span>"
        return f'<aside class="notebooks">{links}</aside>'

    def prose(fragment):
        fragment = re.sub(
            r"<CourseFloatingBanner\b.*?\]\}\s*/>", banner, fragment, flags=re.S
        )
        fragment = re.sub(
            r"^> \[!(TIP|NOTE|WARNING|IMPORTANT|CAUTION)\]",
            lambda m: "> **"
            + {
                "TIP": "提示",
                "NOTE": "说明",
                "WARNING": "注意",
                "IMPORTANT": "重要",
                "CAUTION": "注意",
            }[m[1]]
            + "**\n>",
            fragment,
            flags=re.M,
        )
        fragment = re.sub(
            r"\(\[dataset_formats\]\((https://huggingface\.co/docs/trl/dataset_formats)\)(#[a-z-]+)\)",
            r"(\1\2)",
            fragment,
        )
        fragment = fragment.replace(
            '<hfoptions id="first_fine_tune">', '<section class="examples">'
        )
        fragment = re.sub(
            r'<hfoption id="(python|cli)">',
            lambda m: '<div class="option"><strong>'
            + {"python": "Python", "cli": "CLI"}[m[1]]
            + "</strong></div>\n",
            fragment,
        )
        fragment = fragment.replace("</hfoption>", "").replace(
            "</hfoptions>", "</section>"
        )
        # MathML 由构建阶段生成，浏览器离线也能显示公式。
        fragment = re.sub(
            r"\$\$(.*?)\$\$",
            lambda m: '\n<div class="formula">\n'
            + convert(m[1].strip(), display="block")
            + "\n</div>\n",
            fragment,
            flags=re.S,
        )
        fragment = re.sub(
            r"\\{1,2}\(\s*(.*?)\s*\\{1,2}\)", lambda m: convert(m[1]), fragment
        )
        return fragment

    pieces = re.split(
        r"(^[ \t]*`{3,}[^\n]*\n.*?^[ \t]*`{3,}[ \t]*$)", text, flags=re.S | re.M
    )
    return "".join(piece if i % 2 else prose(piece) for i, piece in enumerate(pieces))


def render(page, base):
    (path,) = SOURCE.glob(page + ".md*")
    md = MarkdownIt("commonmark", {"html": True, "highlight": code_html}).enable(
        ["table", "strikethrough"]
    )
    env = {}
    tokens = md.parse(prepare(path.read_text()), env)
    # 上游正文中有跨节的英文锚点。两种语言沿用英文标题 ID，使原链接仍可定位。
    english = ROOT / "units/en" / path.relative_to(SOURCE)
    english_tokens = md.parse(prepare(english.read_text()))
    english_headings = [
        english_tokens[i + 1]
        for i, token in enumerate(english_tokens)
        if token.type == "heading_open"
    ]
    translated_headings = [
        token.tag for token in tokens if token.type == "heading_open"
    ]
    if translated_headings != [
        token.tag for token in english_tokens if token.type == "heading_open"
    ]:
        raise ValueError(f"{page} 的标题层级与英文版不同")
    source_headings = iter(english_headings)
    headings, ids = [], Counter()
    title = PAGES[page]
    for i, t in enumerate(tokens):
        if t.type == "heading_open":
            inline = tokens[i + 1]
            label = "".join(
                c.content for c in inline.children if c.type in {"text", "code_inline"}
            )
            original = "".join(
                c.content
                for c in next(source_headings).children
                if c.type in {"text", "code_inline"}
            )
            slug = (
                re.sub(r"[^\w\-\u4e00-\u9fff]+", "-", original.lower()).strip("-")
                or "heading"
            )
            ids[slug] += 1
            anchor = slug if ids[slug] == 1 else f"{slug}-{ids[slug]}"
            t.attrSet("id", anchor)
            if t.tag == "h1" and not headings:
                title = label
            if t.tag in ("h2", "h3"):
                headings.append((t.tag, anchor, label))
        for child in t.children or []:
            if child.type == "image":
                src = child.attrGet("src")
                for name in ("banner.png", "schedule.png"):
                    if src.startswith(
                        "https://github.com/huggingface/smol-course/blob/"
                    ) and src.endswith("/" + name + "?raw=true"):
                        child.attrSet("src", base + "assets/" + name)
            if child.type == "link_open":
                url = urlsplit(child.attrGet("href"))
                if url.scheme or url.netloc or not url.path:
                    continue
                target = posixpath.normpath(
                    posixpath.join(posixpath.dirname(page), url.path)
                )
                # 上游也使用从课程根目录出发的 unit1/5 写法。
                if target not in PAGES and url.path in PAGES:
                    target = url.path
                if target in PAGES:
                    child.attrSet(
                        "href",
                        urlunsplit(
                            ("", "", base + target + "/", url.query, url.fragment)
                        ),
                    )
    return path, title, headings, md.renderer.render(tokens, md.options, env)


def page_html(page, base):
    path, title, headings, article = render(page, base)
    navigation, group = [], ""
    for g in GROUPS:
        links = []
        active = any(s["local"] == page for s in g["sections"])
        if active:
            group = g["title"]
        for s in g["sections"]:
            current = ' aria-current="page"' if s["local"] == page else ""
            links.append(
                f'<a data-lesson href="{base}{s["local"]}/"{current}>{escape(s["title"])}</a>'
            )
        navigation.append(
            f'<details{" open" if active else ""}><summary>{escape(g["title"])}</summary>{"".join(links)}</details>'
        )
    toc = "".join(
        f'<a class="{level}" href="#{anchor}">{escape(label)}</a>'
        for level, anchor, label in headings
    )
    keys = list(PAGES)
    idx = keys.index(page)
    neighbors = []
    for n, direction in ((idx - 1, "上一节"), (idx + 1, "下一节")):
        if 0 <= n < len(keys):
            route = keys[n]
            neighbors.append(
                f'<a href="{base}{route}/"><small>{direction}</small>{escape(PAGES[route])}</a>'
            )
    return f"""<!doctype html>
<html lang="zh-CN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{escape(title)} · smol-course 中文版</title><link rel="canonical" href="https://xingshuozhu1998.github.io/smol-course_zh/{page}/"><link rel="stylesheet" href="{base}assets/reader.css"><link rel="stylesheet" href="{base}assets/code.css"><script defer src="{base}assets/reader.js"></script></head>
<body><a class="skip" href="#main">跳到正文</a><header><div class="top"><a class="brand" href="{base}"><img src="{base}assets/huggingface.svg" alt="" width="29" height="27"> smol-course <span>中文版</span></a><div class="toplinks"><a href="https://huggingface.co/learn/smol-course/{page}">英文原文</a><a href="{REPO}">GitHub</a><button id="menu" aria-controls="chapters" aria-expanded="false">课程目录</button></div></div></header>
<div class="layout"><nav id="chapters" aria-label="课程目录"><div class="nav-head">课程目录</div><label class="search"><span>搜索章节</span><input id="search" type="search" placeholder="搜索章节…" aria-label="搜索章节"></label><p id="empty" hidden>没有匹配的章节</p>{''.join(navigation)}</nav>
<main id="main"><div class="crumb">{escape(group)}</div><article>{article}</article><div class="source"><a href="{REPO}/blob/main/{path.relative_to(ROOT)}">查看本页译文源码</a></div><nav class="neighbors" aria-label="翻页">{''.join(neighbors)}</nav></main>
<aside class="outline" aria-label="本页目录">{'<div class="nav-head">本页目录</div>'+toc if toc else ''}</aside></div>
</body></html>"""


def main():
    assets = OUT / "assets"
    assets.mkdir(parents=True, exist_ok=True)
    (OUT / ".nojekyll").touch()
    for name in ("reader.css", "reader.js", "huggingface.svg"):
        shutil.copyfile(ROOT / "reader" / name, assets / name)
    for name in ("banner.png", "schedule.png"):
        shutil.copyfile(ROOT / name, assets / name)
    (assets / "code.css").write_text(FORMATTER.get_style_defs("pre") + "\n")
    for page in PAGES:
        dest = OUT / page / "index.html"
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_text(page_html(page, "../../"))
    (OUT / "index.html").write_text(page_html(next(iter(PAGES)), "./"))
    print(f"已生成 {len(PAGES)} 节课程和首页。")


if __name__ == "__main__":
    main()
