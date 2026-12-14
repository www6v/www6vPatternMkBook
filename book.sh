#!/bin/bash
# mdBook 启动/停止脚本
# 用法: ./book.sh start | stop | restart | status

DIR="$(cd "$(dirname "$0")" && pwd)"
PID_FILE="$DIR/.mdbook.pid"
LOG="$DIR/mdbook.log"
PORT=3000
MDBOOK="$(command -v mdbook || echo "$HOME/.cargo/bin/mdbook")"

running() {
    [ -f "$PID_FILE" ] && kill -0 "$(cat "$PID_FILE")" 2>/dev/null
}

start() {
    if running; then
        echo "已在运行 (PID $(cat "$PID_FILE"))"
        return
    fi
    cd "$DIR" || exit 1
    nohup "$MDBOOK" serve --hostname 127.0.0.1 --port "$PORT" > "$LOG" 2>&1 &
    echo $! > "$PID_FILE"
    sleep 1
    echo "已启动 (PID $(cat "$PID_FILE"))  http://127.0.0.1:$PORT"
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
        echo "运行中 (PID $(cat "$PID_FILE"))  http://127.0.0.1:$PORT"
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
