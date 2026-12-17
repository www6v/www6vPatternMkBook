#!/bin/bash
# 部署运维
# 用法: ./mk-deploy-check.sh {status|logs|rebuild|url}
set -e

DIR="$(cd "$(dirname "$0")" && pwd)"
cd "$DIR"

URL="https://www6v.github.io/www6vPatternMkBook/"

case "$1" in
    status)
        # 最近几次部署
        gh run list --workflow=deploy.yml --limit 5
        ;;
    logs)
        # 最近一次失败的详细日志
        gh run view --log-failed
        ;;
    rebuild)
        # 不改代码，手动重新触发一次部署
        gh workflow run deploy.yml
        echo "已触发，去看进度: gh run list"
        ;;
    url)
        echo "$URL"
        ;;
    *)
        echo "用法: $0 {status|logs|rebuild|url}"
        exit 1
        ;;
esac
