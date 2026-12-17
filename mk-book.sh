#!/bin/bash
# mdBook 启动/停止脚本
# 用法: ./mk-book.sh start | stop | restart | status
#
# start 会等待构建完成并验证站点可访问；构建失败时打印日志尾部并以非 0 退出，
# 不再"假装启动成功"（例如 SUMMARY.md 引用了已删除的章节）。

DIR="$(cd "$(dirname "$0")" && pwd)"
PID_FILE="$DIR/.mdbook.pid"
LOG="$DIR/mdbook.log"
PORT=3000
HOST=127.0.0.1
MDBOOK="$(command -v mdbook || echo "$HOME/.cargo/bin/mdbook")"
READY_TRIES="${READY_TRIES:-40}"   # 每次 0.5s，默认最多等 20s

running() {
    [ -f "$PID_FILE" ] && kill -0 "$(cat "$PID_FILE")" 2>/dev/null
}

http_ok() {
    if command -v curl >/dev/null 2>&1; then
        curl -fsS -o /dev/null --max-time 1 "http://$HOST:$PORT/" 2>/dev/null
    else
        (exec 3<>"/dev/tcp/$HOST/$PORT") 2>/dev/null
    fi
}

# 就绪判定：进程活着 + 日志出现 "Serving on" + 端口能返回 200
wait_ready() {
    local pid="$1" i
    for ((i = 0; i < READY_TRIES; i++)); do
        kill -0 "$pid" 2>/dev/null || return 1
        if grep -q "Serving on:" "$LOG" 2>/dev/null && http_ok; then
            return 0
        fi
        sleep 0.5
    done
    return 1
}

start() {
    if running; then
        echo "已在运行 (PID $(cat "$PID_FILE"))"
        return 0
    fi
    if [ ! -x "$MDBOOK" ]; then
        echo "错误：找不到 mdbook（$MDBOOK）" >&2
        return 1
    fi
    cd "$DIR" || return 1
    : > "$LOG"
    nohup "$MDBOOK" serve --hostname "$HOST" --port "$PORT" > "$LOG" 2>&1 &
    PID=$!
    echo "$PID" > "$PID_FILE"

    if wait_ready "$PID"; then
        echo "已启动 (PID $PID)  http://$HOST:$PORT"
        return 0
    fi

    if kill -0 "$PID" 2>/dev/null; then
        echo "启动失败：进程仍在，但 ${READY_TRIES}/2 秒内站点未就绪" >&2
    else
        echo "启动失败：mdbook 进程已退出" >&2
    fi
    echo "---- $LOG（最后 20 行）----" >&2
    tail -n 20 "$LOG" >&2
    echo "-----------------------------" >&2
    stop >/dev/null 2>&1
    return 1
}

stop() {
    if running; then
        PID="$(cat "$PID_FILE")"
        pkill -P "$PID" 2>/dev/null   # 先结束子进程
        kill "$PID" 2>/dev/null
    fi
    rm -f "$PID_FILE"
    echo "已停止"
}

status() {
    if running; then
        if http_ok; then
            echo "运行中 (PID $(cat "$PID_FILE"))  http://$HOST:$PORT"
        else
            echo "进程存活 (PID $(cat "$PID_FILE"))，但 http://$HOST:$PORT 无响应"
        fi
    else
        echo "未运行"
    fi
}

case "$1" in
    start)   start ;;
    stop)    stop ;;
    restart) stop; start ;;
    status)  status ;;
    *)       echo "用法: $0 {start|stop|restart|status}"; exit 1 ;;
esac