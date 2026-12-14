#!/bin/bash
# 新建文章 / 章节，并登记到目录
#
# 用法:
#   ./newpage.sh "0.Harness/新章节"            "章节标题"   # 建章节页 (目录/_index.md)
#   ./newpage.sh "0.Harness/新章节/文章名.md"   "文章标题"   # 建文章
#
# 路径相对于 src/，目录不存在会自动创建。
set -e

DIR="$(cd "$(dirname "$0")" && pwd)"
cd "$DIR"

PATH_IN="${1:-}"
TITLE="${2:-}"

if [ -z "$PATH_IN" ] || [ -z "$TITLE" ]; then
    echo "用法: $0 <相对 src 的路径> <标题>"
    exit 1
fi

case "$PATH_IN" in
    *.md)
        FILE="src/$PATH_IN"
        ;;
    *)
        FILE="src/$PATH_IN/_index.md"
        ;;
esac

if [ -e "$FILE" ]; then
    echo "已存在，不覆盖: $FILE"
    exit 1
fi

mkdir -p "$(dirname "$FILE")"

cat > "$FILE" <<EOF
---
title: $TITLE
type: docs
---

# $TITLE

EOF

echo "已创建: $FILE"

python3 tools/gen_summary.py
echo "目录已更新"
