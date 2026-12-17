#!/bin/bash
# 发布到 GitHub Pages
# 用法: ./mk-publish.sh "提交信息"
#       ./mk-publish.sh --dry-run     # 只跑生成目录 + 构建校验，不提交不推送
#
# 流程: 生成目录 → 本地构建校验 → 提交 → 推送 master → 等待 CI 部署完成
set -e

DIR="$(cd "$(dirname "$0")" && pwd)"
cd "$DIR"

MDBOOK="$(command -v mdbook || echo "$HOME/.cargo/bin/mdbook")"
SUMMARY_TOOL="$(command -v mdbook-summary-tools || echo "$HOME/.cargo/bin/mdbook-summary-tools")"
URL="https://www6v.github.io/www6vPatternMkBook/"

if [ ! -x "$SUMMARY_TOOL" ]; then
    echo "错误：找不到 mdbook-summary-tools，请先执行 cargo install mdbook-summary-tools" >&2
    exit 1
fi

DRY=0
if [ "$1" = "--dry-run" ]; then
    DRY=1
    shift
fi
MSG="${1:-docs: 更新内容}"

if [ -n "$(git status --porcelain)" ]; then
    echo "==> 1/5 生成目录"
    "$SUMMARY_TOOL" --book . --config tools/summary-tools.toml generate

    echo "==> 2/5 本地构建校验"
    "$MDBOOK" build

    if [ "$DRY" = "1" ]; then
        echo
        echo "==> dry-run：将提交的改动"
        git status --short
        echo
        echo "未提交、未推送。去掉 --dry-run 即可真正发布。"
        exit 0
    fi

    echo "==> 3/5 提交"
    git add -A
    git commit -m "$MSG"
else
    echo "==> 1/5 跳过（工作区无改动）"
    echo "==> 2/5 跳过"
    echo "==> 3/5 跳过"
fi

echo "==> 4/5 推送"
if [ -n "$(git log origin/master..master --oneline 2>/dev/null)" ]; then
    git push origin master || {
        echo "    推送被拒，先 rebase 再试"
        git pull --rebase origin master
        git push origin master
    }
else
    echo "    本地与远端一致，无需推送"
fi

SHA=$(git rev-parse HEAD)

echo "==> 5/5 等待部署"
RUN=""
for _ in $(seq 1 30); do
    RUN=$(gh run list --workflow=deploy.yml --limit 1 --json databaseId,headSha \
          --jq ".[] | select(.headSha == \"$SHA\") | .databaseId" 2>/dev/null)
    [ -n "$RUN" ] && break
    sleep 2
done

if [ -z "$RUN" ]; then
    echo "    没找到 CI 运行记录，去 GitHub 页面确认: gh run list"
    exit 1
fi

if gh run watch "$RUN" --exit-status; then
    echo
    echo "已上线: $URL"
else
    echo
    echo "部署失败，查看日志: gh run view $RUN --log-failed"
    exit 1
fi
