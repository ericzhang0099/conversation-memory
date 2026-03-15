# 对话记忆系统 (Conversation Memory System)

> **学术名称**: 对话驱动的主动记忆锚点系统 (Conversation-Driven Active Memory Anchoring System)  
> **简称**: 对话记忆  
> **版本**: 1.0.0

## 🎯 项目简介

对话记忆系统是一个创新的记忆管理工具，通过三种"记忆胶囊"帮助 AI 和人建立长期、连贯的对话记忆：

- **关键词胶囊** - 自动追踪对话高频词，次日主动追问澄清
- **事件胶囊** - 记录完整任务流程（目的→方法→结果→影响），按1/2/3/7天复盘
- **工具胶囊** - 记录情景→工具→工作流映射，支持流程复用

## ✨ 核心特性

| 特性 | 说明 |
|------|------|
| 🔑 **关键词自动提取** | 自动识别对话中的重要词汇，按频次排序 |
| 📍 **精确位置追踪** | 记录关键词在文件中的精确位置（行号:列号）|
| 🧠 **次日主动回忆** | 每天早上自动生成昨日回顾报告 |
| 💊 **三种记忆胶囊** | 关键词/事件/工具，覆盖"说了什么/做了什么/用什么做"|
| 🔄 **1/2/3/7天回顾** | 科学间隔重复，形成长期记忆 |
| 🔍 **统一搜索** | 跨胶囊搜索历史记忆 |
| 📦 **独立记忆库** | 完全独立，可备份迁移 |

## 📦 安装

### 方式1：作为 OpenClaw Skill 安装

```bash
# 克隆到 OpenClaw skills 目录
cd ~/.openclaw/workspace/skills
git clone https://github.com/yourusername/conversation-memory.git

# 初始化记忆库
cd conversation-memory
python3 scripts/conversation_memory.py init
```

### 方式2：独立使用

```bash
git clone https://github.com/yourusername/conversation-memory.git
cd conversation-memory
pip install -r requirements.txt
python3 scripts/conversation_memory.py init
```

## 🚀 快速开始

### 1. 初始化记忆库

```bash
python3 scripts/conversation_memory.py init
```

### 2. 提取关键词

```python
from scripts.conversation_memory import ConversationMemory

memory = ConversationMemory("memory")

# 从对话中提取关键词
keywords = memory.extract_keywords(
    date="2026-03-15",
    text="今天讨论了OpenClaw架构和Skill开发",
    file_path="chat.log",
    line_offset=1
)
```

### 3. 创建事件胶囊

```bash
python3 scripts/conversation_memory.py event create 2026-03-15 '{
  "title": "完成对话记忆系统",
  "purpose": "解决跨天记忆丢失问题",
  "method": "设计三种记忆胶囊",
  "process": "1.分析需求 2.设计 3.实现",
  "result": "success",
  "impact": "大幅提升记忆连贯性",
  "keywords": ["对话记忆", "记忆胶囊"]
}'
```

### 4. 创建工具胶囊

```bash
python3 scripts/conversation_memory.py tool create 2026-03-15 '{
  "title": "自动化部署流程",
  "trigger": {
    "scenario": "代码合并到main分支",
    "keywords": ["deploy"]
  },
  "tools": [
    {"name": "GitHub Actions", "type": "CI/CD"}
  ],
  "workflow": [
    {"step": 1, "action": "触发构建", "tool": "GitHub Actions"}
  ],
  "result": "success"
}'
```

### 5. 生成日报

```bash
python3 scripts/conversation_memory.py report daily 2026-03-15
```

### 6. 次日回顾

```bash
# 每天早上运行
python3 scripts/daily_start.sh
```

## 📚 完整文档

- [SKILL.md](SKILL.md) - 详细使用指南
- [references/memory_format.md](references/memory_format.md) - 存储格式规范

## 🗂️ 项目结构

```
conversation-memory/
├── SKILL.md                      # Skill 定义文档
├── README.md                     # 本文件
├── scripts/                      # 核心脚本
│   ├── conversation_memory.py   # 统一入口
│   ├── keyword_tracker.py       # 关键词胶囊
│   ├── task_retrospective.py    # 事件胶囊
│   ├── tool_capsule.py          # 工具胶囊
│   └── daily_start.sh           # 每日启动脚本
├── references/                   # 参考文档
│   └── memory_format.md         # 存储格式规范
├── memory/                       # 记忆库（自动生成）
│   ├── keywords/                # 关键词数据
│   ├── capsules/                # 事件胶囊
│   ├── tool_capsules/           # 工具胶囊
│   ├── retrospectives/          # 复盘报告
│   └── reports/                 # 统一日报
└── import_today.py              # 今日记忆导入示例
```

## 🔧 命令行接口

```bash
# 关键词胶囊
python3 scripts/conversation_memory.py keyword extract <date> <text>
python3 scripts/conversation_memory.py keyword summary <date>
python3 scripts/conversation_memory.py keyword recall <yesterday> <today>

# 事件胶囊
python3 scripts/conversation_memory.py event create <date> '<json>'
python3 scripts/conversation_memory.py event summary <date>
python3 scripts/conversation_memory.py event review <date>

# 工具胶囊
python3 scripts/conversation_memory.py tool create <date> '<json>'
python3 scripts/conversation_memory.py tool search <scenario>
python3 scripts/conversation_memory.py tool get <capsule_id>

# 报告与搜索
python3 scripts/conversation_memory.py report daily <date>
python3 scripts/conversation_memory.py search <keyword>
```

## 🧪 测试

```bash
# 运行示例导入
python3 import_today.py

# 检查记忆库
ls -la memory/
cat memory/daily_report_$(date +%Y-%m-%d).md
```

## 📝 工作原理

### 1. 关键词胶囊

```
对话 → 提取词汇 → 频次统计 → 位置记录 → 次日追问
                    ↓
              达到3次阈值
                    ↓
            建立记忆锚点
```

### 2. 事件胶囊

```
任务完成 → 记录目的/方法/结果/影响 → 独立存储
                                         ↓
                              1/2/3/7天后回顾提醒
```

### 3. 工具胶囊

```
标准化流程 → 记录情景+工具+工作流 → 模板化存储
                                         ↓
                              按情景搜索复用
```

## 🔄 每日工作流程

```bash
# 每天早上（自动）
./scripts/daily_start.sh

# 工作时（手动/自动）
- 完成重要任务 → 创建事件胶囊
- 标准化流程 → 创建工具胶囊
- 对话内容 → 自动提取关键词

# 每日结束（手动）
python3 scripts/conversation_memory.py report daily $(date +%Y-%m-%d)
```

## 📊 三种胶囊对比

| 胶囊类型 | 记录内容 | 使用场景 | 回顾方式 |
|----------|----------|----------|----------|
| **关键词胶囊** | 高频词汇+频次+位置 | 追踪对话重点 | 次日追问 |
| **事件胶囊** | 目的→方法→结果→影响 | 任务复盘 | 1/2/3/7天回顾 |
| **工具胶囊** | 情景→工具→工作流 | 流程标准化 | 效率评估+复用 |

## 🤝 贡献

欢迎提交 Issue 和 PR！

## 📄 许可证

MIT License

## 🙏 致谢

感谢 OpenClaw 社区提供的 Skill 框架支持。

---

**对话记忆系统** - 让每一次对话都留下痕迹，让记忆不再丢失。