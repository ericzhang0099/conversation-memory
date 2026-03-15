#!/bin/bash
# 混合模式管理脚本

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
HYBRID_PY="$SCRIPT_DIR/hybrid_mode.py"

show_help() {
    echo "混合模式管理"
    echo ""
    echo "用法: $0 {start|stop|status|restart|log}"
    echo ""
    echo "命令:"
    echo "  start    启动混合模式"
    echo "  stop     停止混合模式"
    echo "  status   查看运行状态"
    echo "  restart  重启混合模式"
    echo "  log      查看运行日志"
    echo ""
    echo "混合模式包含三层运行架构:"
    echo "  1. 实时层 - 每5分钟提取关键词"
    echo "  2. 触发层 - 会话结束时自动生成摘要"
    echo "  3. 定时层 - 每天23:00日报/08:00回顾"
}

case "${1:-}" in
    start)
        echo "🚀 启动混合模式..."
        nohup python3 "$HYBRID_PY" start > /dev/null 2>&1 &
        sleep 2
        python3 "$HYBRID_PY" status
        ;;
    stop)
        echo "🛑 停止混合模式..."
        python3 "$HYBRID_PY" stop
        ;;
    status)
        python3 "$HYBRID_PY" status
        ;;
    restart)
        echo "🔄 重启混合模式..."
        python3 "$HYBRID_PY" stop 2>/dev/null
        sleep 1
        nohup python3 "$HYBRID_PY" start > /dev/null 2>&1 &
        sleep 2
        python3 "$HYBRID_PY" status
        ;;
    log)
        MEMORY_DIR="$(dirname "$SCRIPT_DIR")/memory"
        LOG_FILE="$MEMORY_DIR/hybrid-mode.log"
        if [ -f "$LOG_FILE" ]; then
            tail -f "$LOG_FILE"
        else
            echo "日志文件不存在: $LOG_FILE"
        fi
        ;;
    *)
        show_help
        exit 1
        ;;
esac