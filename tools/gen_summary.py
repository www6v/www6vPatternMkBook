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

# section pages we have to create:  dir -> (title, weight)
NEW_INDEX = {
    "0.Harness/long-terms":           ("Long Terms", 20),
    "10.Context":                      ("Context", 10),
    "10.Context/0.context enginering": ("Context Engineering", 5),
    "10.Context/10.skill":             ("Skill", 10),
    "10.Context/10.skill/route":       ("Route", 10),
    "50. Governance":                  ("Governance", 50),
    "50. Governance/eval":             ("Eval", 10),
    "50. Governance/eval/LLL-as-judge/llm-as-judge---openclaw/figures": ("Figures", 10),
}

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


def render(entries, lines, depth=0):
    counts = Counter(e["title"] for e in entries)
    for e in entries:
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


def main():
    top = collect(ROOT)
    created, filled, fixed = [], [], []

    def walk(entries):
        for e in entries:
            if e["kind"] != "dir":
                continue
            idx = os.path.join(e["path"], "_index.md")
            if not e["has_idx"]:
                title, weight = NEW_INDEX.get(e["rel"], (e["title"], None))
                e["title"], e["weight"] = title, weight
                write_index(idx, title, weight,
                            section_body(title, [c["title"] for c in e["children"]]))
                created.append(e["rel"])
            else:
                title = TITLE_FIX.get(e["rel"], e["title"])
                if title != e["title"]:         # placeholder title -> corrected
                    write_index(idx, title, e["weight"],
                                section_body(title, [c["title"] for c in e["children"]]), e["fm"])
                    e["title"] = title
                    fixed.append(e["rel"])
                elif not e["body"].strip():     # blank section page -> give it a body
                    write_index(idx, e["title"], e["weight"],
                                section_body(e["title"], [c["title"] for c in e["children"]]), e["fm"])
                    filled.append(e["rel"])
            walk(e["children"])

    walk(top)

    lines = ["# Summary", "", "- [首页](README.md)", ""]
    render(top, lines, 0)
    lines.append("")
    open(os.path.join(ROOT, "SUMMARY.md"), "w", encoding="utf-8").write("\n".join(lines))

    for label, items in (("新建 section 页面", created), ("修正标题", fixed), ("补充正文", filled)):
        print(f"{label}: {len(items)}")
        for c in items:
            print("   ", c)


if __name__ == "__main__":
    main()
