#!/bin/bash
# 生成 / 校验 mdBook 目录（src/SUMMARY.md）
#
# 用法:
#   ./mk-summary.sh           # 生成/更新目录
#   ./mk-summary.sh check     # 校验目录是否过期（过期返回非 0，可用于 CI）
#
# 配置在 tools/summary-tools.toml（mdBook 0.5 不接受 book.toml 里的 [tool.*]）。
set -e

DIR="$(cd "$(dirname "$0")" && pwd)"
cd "$DIR"

TOOL="$(command -v mdbook-summary-tools || echo "$HOME/.cargo/bin/mdbook-summary-tools")"
CONFIG="tools/summary-tools.toml"

if [ ! -x "$TOOL" ]; then
    echo "错误：找不到 mdbook-summary-tools，请先执行 cargo install mdbook-summary-tools" >&2
    exit 1
fi

case "${1:-generate}" in
    gen|generate)
        "$TOOL" --book . --config "$CONFIG" generate
        ;;
    check)
        "$TOOL" --book . --config "$CONFIG" check --diff
        ;;
    *)
        echo "用法: $0 [generate|check]" >&2
        exit 1
        ;;
esac