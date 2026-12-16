#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Generate src/SUMMARY.md from the content tree.

Run after adding or removing pages:  python3 tools/gen_summary.py
Also creates/fills section pages (_index.md) where needed.

Port the Hugo Book content tree to mdBook.

Idempotent: safe to re-run after the source tree changes.
"""
import os, re
from collections import Counter

ROOT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "src")

# placeholder / typo titles -> corrected
TITLE_FIX = {
    "0.Harness/tools":                      "Tools",
    "10.Context/0.context enginering":      "Context Engineering",
}


def read_fm(path):
    try:
        text = open(path, encoding="utf-8", errors="replace").read()
    except OSError:
        return {}, ""
    if not text.startswith("---"):
        return {}, text
    parts = text.split("---", 2)
    if len(parts) < 3:
        return {}, text
    fm, body = {}, parts[2]
    for line in parts[1].strip().splitlines():
        if ":" in line and not line.startswith((" ", "\t", "-")):
            k, v = line.split(":", 1)
            fm[k.strip()] = v.strip().strip('"').strip("'")
    return fm, body


def h1_of(body):
    for line in body.splitlines():
        m = re.match(r"^\s{0,3}#\s+(.+?)\s*$", line)
        if m:
            return m.group(1)
    return None


def clean_title(t):
    t = re.sub(r"\s+", " ", t or "").strip()
    t = re.sub(r"\s*\+\s*$", "", t)
    t = t.replace("[", "(").replace("]", ")")
    return t


def safe_label(t):
    """mdBook's SUMMARY parser only accepts a plain hyperlink as the label
    text; ASCII parens / pipes / asterisks break it.  Use full-width
    equivalents so the Chinese titles stay readable."""
    t = t.replace("(", "\uff08").replace(")", "\uff09")
    t = t.replace("|", "\u00b7")
    t = t.replace("*", "\uff0a")
    return t


def num_prefix(name):
    m = re.match(r"^(\d+)[.\-_]", name)
    return int(m.group(1)) if m else None


def sort_key(name, weight):
    p = num_prefix(name)
    w = weight if isinstance(weight, int) else 10 ** 9
    return (p if p is not None else 10 ** 9, w, name.lower())


def title_for(rel, fm, body, fallback):
    if rel in TITLE_FIX:
        return TITLE_FIX[rel]
    t = clean_title(fm.get("title"))
    if t:
        return t
    t = clean_title(h1_of(body))
    if t:
        return t
    return fallback


def collect(dirpath, rel=""):
    entries = []
    try:
        names = sorted(os.listdir(dirpath))
    except OSError:
        return entries

    for name in names:
        full = os.path.join(dirpath, name)
        child_rel = os.path.join(rel, name) if rel else name
        if os.path.isdir(full):
            if name.startswith("."):
                continue
            subs = collect(full, child_rel)
            idx = os.path.join(full, "_index.md")
            has_idx = os.path.exists(idx)
            fm, body = read_fm(idx) if has_idx else ({}, "")
            if not subs and not body.strip():
                continue
            weight = fm.get("weight")
            weight = int(weight) if weight and weight.isdigit() else None
            title = title_for(child_rel, fm, body, name)
            if not has_idx and len(subs) == 1 and subs[0]["kind"] == "file":
                entries.append(subs[0])           # promote single-article dir
                continue
            entries.append(dict(kind="dir", name=name, path=full, rel=child_rel,
                                title=title, weight=weight, children=subs,
                                fm=fm, body=body, has_idx=has_idx,
                                h1=clean_title(h1_of(body))))
        elif name.endswith(".md") and name != "_index.md":
            if not rel and name == "README.md":
                continue                        # the book index, listed separately
            if name == "SUMMARY.md":
                continue                        # the table of contents itself
            fm, body = read_fm(full)
            if fm.get("bookHidden", "").lower() == "true":
                continue
            weight = fm.get("weight")
            weight = int(weight) if weight and weight.isdigit() else None
            title = title_for(child_rel, fm, body, os.path.splitext(name)[0])
            entries.append(dict(kind="file", name=name, path=full, rel=child_rel,
                                title=title, weight=weight, children=[],
                                fm=fm, body=body, has_idx=True,
                                h1=clean_title(h1_of(body))))

    entries.sort(key=lambda e: sort_key(e["name"], e["weight"]))
    return entries


def write_index(path, title, weight, body, fm=None):
    fm = dict(fm or {})
    fm.setdefault("type", "docs")
    fm["title"] = title
    if weight is not None:
        fm["weight"] = weight
    out = ["---"] + [f"{k}: {v}" for k, v in fm.items()] + ["---", ""]
    out.append(body.rstrip())
    out.append("")
    open(path, "w", encoding="utf-8").write("\n".join(out))


def section_body(title, kids):
    lines = [f"# {title}", ""]
    if kids:
        lines += ["本节收录：", ""] + [f"- {k}" for k in kids]
    else:
        lines.append("本节内容。")
    lines.append("")
    return "\n".join(lines)


def pretty_dir(name):
    """目录名 -> 展示用标题：去掉数字前缀，替换分隔符。"""
    name = re.sub(r"^\d+[.\-_]\s*", "", name)
    name = name.replace("_", " ").strip()
    return name


def render(entries, lines, depth=0, top=False):
    counts = Counter(e["title"] for e in entries)
    for e in entries:
        if e["kind"] == "dir" and not e["has_idx"]:
            # 没有索引页的目录：不新建文件。
            # 顶层用 mdBook 的 part 标题保留分组，中间层把子项提升到上一层。
            if top:
                lines.append(f"# {pretty_dir(e['name'])}")
                lines.append("")
            render(e["children"], lines, depth)
            continue
        label = e["title"]
        if counts[label] > 1:                  # disambiguate duplicate siblings
            h1 = e.get("h1")
            label = h1 if h1 and h1 != label else f"{label} ({e['name']})"
        if e["kind"] == "dir":
            rel = os.path.join(e["rel"], "_index.md")
        else:
            rel = e["rel"]
        # mdBook's SUMMARY parser cannot cope with spaces in nested link paths
        rel = rel.replace(" ", "%20")
        lines.append(f"{'  ' * depth}- [{safe_label(label)}]({rel})")
        if e["children"]:
            render(e["children"], lines, depth + 1)


def chapter_map(lines):
    """SUMMARY 行 -> {键: 原始行}。键用链接路径 / 分卷标题，便于忽略缩进差异。"""
    out = {}
    for l in lines:
        s = l.strip()
        m = re.match(r"^- \[.*?\]\((.*?)\)$", s)
        if m:
            out[m.group(1)] = s
        elif s.startswith("# "):
            out["part:" + s[2:].strip()] = s
    return out


def main():
    top = collect(ROOT)
    filled, fixed = [], []

    def walk(entries):
        for e in entries:
            if e["kind"] != "dir":
                continue
            if not e["has_idx"]:
                continue                         # 不自动创建 section 页面
            idx = os.path.join(e["path"], "_index.md")
            title = TITLE_FIX.get(e["rel"], e["title"])
            if title != e["title"]:              # placeholder title -> corrected
                write_index(idx, title, e["weight"],
                            section_body(title, [c["title"] for c in e["children"]]), e["fm"])
                e["title"] = title
                fixed.append(e["rel"])
            elif not e["body"].strip():          # blank section page -> give it a body
                write_index(idx, e["title"], e["weight"],
                            section_body(e["title"], [c["title"] for c in e["children"]]), e["fm"])
                filled.append(e["rel"])
            walk(e["children"])

    walk(top)

    lines = ["# Summary", "", "- [首页](README.md)", ""]
    render(top, lines, 0, top=True)
    lines.append("")
    path = os.path.join(ROOT, "SUMMARY.md")
    new = "\n".join(lines)
    try:
        old = open(path, encoding="utf-8").read()
    except OSError:
        old = ""
    n_chapters = sum(1 for l in lines if l.lstrip().startswith("- ["))

    # 内容没变就不写文件：避免 mtime 变化触发 mdbook serve 的无谓重建
    if old == new:
        print(f"SUMMARY.md 无变化（{n_chapters} 个章节）")
    else:
        open(path, "w", encoding="utf-8").write(new)
        old_map, new_map = chapter_map(old.splitlines()), chapter_map(lines)
        # 忽略缩进变化：改名/升降级的条目不算新增或删除
        removed = [v for k, v in old_map.items() if k not in new_map]
        added = [v for k, v in new_map.items() if k not in old_map]
        print(f"SUMMARY.md 已更新（{n_chapters} 个章节）")
        for tag, items in (("-", removed), ("+", added)):
            for l in items[:20]:
                print(f"  {tag} {l}")
            if len(items) > 20:
                print(f"  {tag} ...（共 {len(items)} 条）")

    for label, items in (("修正标题", fixed), ("补充正文", filled)):
        print(f"{label}: {len(items)}")
        for c in items:
            print("   ", c)


if __name__ == "__main__":
    main()
