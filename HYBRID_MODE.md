# 对话记忆系统 - 混合模式配置方案

## 运行架构

```
┌─────────────────────────────────────────────────────────────┐
│                    混合模式运行架构                          │
├─────────────────────────────────────────────────────────────┤
│                                                             │
│  【实时层】对话进行中                                        │
│   ├── 自动提取关键词（检测频率：每5分钟）                    │
│   └── 高频词提醒（达到3次阈值时）                           │
│                                                             │
│  【触发层】对话结束                                          │
│   ├── 用户说"结束/再见/bye"                                 │
│   └── 或会话超时（30分钟无消息）                            │
│       └── 自动生成本次对话摘要                              │
│                                                             │
│  【定时层】Cron 任务                                         │
│   ├── 每天 23:00 → 生成完整日报                             │
│   ├── 每天 08:00 → 推送昨日回顾                             │
│   └── 每周日 09:00 → 生成周报                               │
│                                                             │
└─────────────────────────────────────────────────────────────┘
```

## OpenClaw 配置

### 1. 创建 Skill 配置文件

```yaml
# ~/.openclaw/skills/conversation-memory/config.yaml
skill:
  name: conversation-memory
  version: 1.0.0

# 实时层配置
realtime:
  enabled: true
  check_interval: 5m           # 每5分钟检查一次新对话
  keyword_threshold: 3          # 关键词阈值（达到3次提醒）
  auto_extract: true            # 自动提取

# 触发层配置
trigger:
  on_session_end: true          # 对话结束时触发
  session_timeout: 30m          # 30分钟无消息视为结束
  end_keywords:                 # 结束关键词
    - "结束"
    - "再见"
    - "bye"
    - "goodbye"
    - "今天就到这里"

# 定时层配置
scheduled:
  daily_summary:
    enabled: true
    time: "23:00"              # 每天晚上11点
    timezone: "Asia/Shanghai"
    
  morning_recall:
    enabled: true
    time: "08:00"              # 每天早上8点
    timezone: "Asia/Shanghai"
    
  weekly_report:
    enabled: true
    time: "09:00"              # 每周日上午9点
    day: "sunday"
    timezone: "Asia/Shanghai"

# 存储配置
storage:
  memory_dir: "~/.openclaw/workspace/memory"
  backup_enabled: true
  backup_interval: "7d"         # 每周备份一次
```

### 2. Cron 定时任务配置

```bash
# 使用 OpenClaw 的 cron 功能添加定时任务

# 任务1: 每天晚上11点生成日报
openclaw cron add \
  --name "memory-daily-summary" \
  --schedule "0 23 * * *" \
  --command "python3 ~/.openclaw/skills/conversation-memory/scripts/conversation_memory.py report daily $(date +\%Y-\%m-\%d)" \
  --timezone "Asia/Shanghai"

# 任务2: 每天早上8点回顾昨天
openclaw cron add \
  --name "memory-morning-recall" \
  --schedule "0 8 * * *" \
  --command "~/.openclaw/skills/conversation-memory/scripts/daily_start.sh" \
  --timezone "Asia/Shanghai"

# 任务3: 每周日上午9点生成周报
openclaw cron add \
  --name "memory-weekly-report" \
  --schedule "0 9 * * 0" \
  --command "python3 ~/.openclaw/skills/conversation-memory/scripts/conversation_memory.py report weekly" \
  --timezone "Asia/Shanghai"

# 任务4: 每小时检查一次（实时提取）
openclaw cron add \
  --name "memory-hourly-check" \
  --schedule "0 * * * *" \
  --command "python3 ~/.openclaw/skills/conversation-memory/scripts/conversation_memory.py keyword extract $(date +\%Y-\%m-\%d) --auto" \
  --timezone "Asia/Shanghai"
```

### 3. 触发器配置（会话结束检测）

```json
// ~/.openclaw/skills/conversation-memory/triggers.json
{
  "triggers": [
    {
      "name": "session_end_summary",
      "type": "message_pattern",
      "patterns": [
        "结束",
        "再见",
        "bye",
        "goodbye",
        "今天就到这里",
        "先这样",
        "下次再聊"
      ],
      "action": "generate_session_summary",
      "command": "python3 scripts/conversation_memory.py session-summary --date {date}"
    },
    {
      "name": "keyword_reminder",
      "type": "keyword_threshold",
      "threshold": 3,
      "action": "notify_user",
      "message": "💡 注意到 '{keyword}' 已经提及3次，需要记录为记忆锚点吗？"
    }
  ]
}
```

## 工作流程详解

### 实时层（进行中）

```
对话进行中
    ↓
每5分钟扫描一次
    ↓
发现新关键词 → 记录频次+位置
    ↓
达到3次阈值 → 标记为"记忆锚点"
    ↓
可选：提醒用户确认
```

### 触发层（结束时）

```
用户说"结束"
    ↓
触发会话结束事件
    ↓
自动执行：
  1. 提取本次对话所有关键词
  2. 生成会话摘要
  3. 询问是否需要创建事件胶囊
    ↓
保存到临时存储
```

### 定时层（每日/每周）

```
晚上11:00（Cron触发）
    ↓
执行 daily_start.sh 的夜间模式
    ↓
  1. 汇总今日所有关键词
  2. 统计高频词Top10
  3. 生成今日事件回顾
  4. 生成工具使用统计
  5. 创建日报文件
    ↓
保存到 memory/reports/daily_report_YYYY-MM-DD.md

早上8:00（Cron触发）
    ↓
执行 daily_start.sh 的早晨模式
    ↓
  1. 读取昨日日报
  2. 提取待追问的高频词
  3. 推送给用户：
     "早上好！昨天你们讨论了 [高频词1]、[高频词2]...
      这些词的具体含义是什么？"
```

## 通知方式

### Feishu 推送示例

```python
# 在 daily_start.sh 中集成 Feishu 推送

# 早晨回顾推送
feishu_message = """
🌅 昨日记忆回顾（2026-03-15）

🔑 高频关键词：
• 对话记忆系统（提及12次）
• 记忆胶囊（提及8次）
• GitHub上传（提及5次）

💊 完成的事件：
✅ 完成对话记忆系统v1.0.0开发
⏳ 待上传GitHub

🤔 待澄清：
• "混合模式"具体指什么？

查看完整日报 → [链接]
"""
```

## 启动命令

```bash
# 启动混合模式
~/.openclaw/skills/conversation-memory/scripts/hybrid-mode.sh start

# 查看运行状态
~/.openclaw/skills/conversation-memory/scripts/hybrid-mode.sh status

# 手动触发日报生成
~/.openclaw/skills/conversation-memory/scripts/hybrid-mode.sh daily-now

# 停止混合模式
~/.openclaw/skills/conversation-memory/scripts/hybrid-mode.sh stop
```

## 文件结构

```
~/.openclaw/skills/conversation-memory/
├── config.yaml                    # 配置文件
├── triggers.json                  # 触发器配置
├── scripts/
│   ├── conversation_memory.py    # 统一入口
│   ├── hybrid_mode.py            # 混合模式主控 ⭐新增
│   ├── realtime_extractor.py     # 实时提取器 ⭐新增
│   ├── session_monitor.py        # 会话监控器 ⭐新增
│   └── daily_start.sh            # 定时启动脚本
├── memory/                        # 记忆存储
│   ├── keywords/                 # 关键词数据
│   ├── capsules/                 # 事件胶囊
│   ├── tool_capsules/            # 工具胶囊
│   ├── reports/                  # 日报
│   │   ├── daily_2026-03-15.md
│   │   └── weekly_2026-W11.md
│   └── pending_questions.json    # 待追问问题
└── logs/                          # 运行日志
    └── hybrid-mode.log
```

## 下一步行动

1. **配置 Cron 任务** - 添加上述4个定时任务
2. **测试实时提取** - 开启自动关键词提取
3. **验证日报生成** - 等待今晚11点或手动触发
4. **调整参数** - 根据实际使用情况调整频率和阈值

需要我帮你实现 `hybrid_mode.py` 主控脚本吗？