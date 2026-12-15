#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""mdBook 预处理器：剥掉章节文件开头的 YAML frontmatter。

mdBook 0.5 不解析 frontmatter，会把 `---\ntitle: …\n---` 当成正文渲染出来
（页面上会出现一条 "title: xxx" 的标题）。frontmatter 本身要保留
（tools/gen_summary.py 靠它取标题和排序，Hugo 也需要），
所以在构建阶段剥离，而不是删源文件。

mdBook 0.5 的预处理器协议：
  1) 先执行 `<cmd> supports <renderer>`，退出码 0 表示支持该渲染器
  2) 再执行 `<cmd>`，stdin 是 `[context, book]` 的 JSON，
     stdout 必须输出 **book 对象本身**（含 items 数组）

已在 book.toml 中配置：
    [preprocessor.strip-frontmatter]
    command = "python3 tools/strip_frontmatter.py"
"""
import json
import re
import sys

FRONTMATTER = re.compile(r"\A---[ \t]*\r?\n.*?\r?\n---[ \t]*\r?\n", re.S)

SUPPORTED_RENDERERS = ("html", "markdown")


def strip(content):
    if not content:
        return content
    m = FRONTMATTER.match(content)
    return content[m.end():] if m else content


def walk(items):
    for item in items or []:
        if not isinstance(item, dict):
            continue
        chapter = item.get("Chapter")
        if not chapter:
            continue
        if "content" in chapter:
            chapter["content"] = strip(chapter.get("content"))
        if chapter.get("sub_items"):
            walk(chapter["sub_items"])


def main():
    if len(sys.argv) > 1 and sys.argv[1] == "supports":
        renderer = sys.argv[2] if len(sys.argv) > 2 else ""
        sys.exit(0 if renderer in SUPPORTED_RENDERERS else 1)

    payload = json.load(sys.stdin)
    book = payload[1] if isinstance(payload, list) and len(payload) > 1 else payload
    walk(book.get("items", []))
    json.dump(book, sys.stdout, ensure_ascii=False)


if __name__ == "__main__":
    main()
