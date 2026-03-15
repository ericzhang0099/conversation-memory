#!/bin/bash
# 对话记忆系统 - 每日启动脚本
# 每天早上运行，生成回顾报告

echo "🧠 对话记忆系统 - 每日启动"
echo "=============================="

# 获取日期
TODAY=$(date +%Y-%m-%d)
YESTERDAY=$(date -d "yesterday" +%Y-%m-%d 2>/dev/null || date -v-1d +%Y-%m-%d)

echo "今天: $TODAY"
echo "昨天: $YESTERDAY"
echo ""

# 1. 快速回忆昨天关键词
echo "📖 昨日关键词回顾..."
python3 scripts/conversation_memory.py keyword recall "$YESTERDAY" "$TODAY" 2>/dev/null | head -50
echo ""

# 2. 检查1/2/3/7天事件回顾提醒
echo "💊 事件回顾提醒..."
python3 scripts/conversation_memory.py event review "$TODAY" 2>/dev/null | head -50
echo ""

# 3. 生成昨日日报（如果还没生成）
if [ ! -f "memory/reports/daily_report_$YESTERDAY.md" ]; then
    echo "📊 生成昨日日报..."
    python3 scripts/conversation_memory.py report daily "$YESTERDAY" 2>/dev/null
    echo "✅ 日报已生成: memory/reports/daily_report_$YESTERDAY.md"
fi

echo ""
echo "=============================="
echo "🚀 今日工作准备就绪"
echo ""
echo "使用提示:"
echo "  - 对话时自动提取关键词"
echo "  - 完成重要任务后: python3 scripts/conversation_memory.py event create $TODAY '{...}'"
echo "  - 每日结束时: python3 scripts/conversation_memory.py report daily $TODAY"
echo "  - 搜索经验: python3 scripts/conversation_memory.py search \"关键词\""