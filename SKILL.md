---
name: conversation-memory
description: 对话记忆系统 - 自动追踪对话中的高频关键词，统计提及频次，对提及3次以上的词汇建立记忆锚点，并在第二天主动检索澄清含义，形成跨天的记忆日志，帮助恢复记忆上下文。学术名称为"对话驱动的主动记忆锚点系统"(Conversation-Driven Active Memory Anchoring System)。当用户需要记录重要词汇、追踪关键词出现频率、建立记忆锚点、或需要跨天记忆关联时触发此Skill。
---

# 对话记忆 (Conversation Memory)

> **学术名称**: 对话驱动的主动记忆锚点系统 (Conversation-Driven Active Memory Anchoring System)  
> **简称**: 对话记忆  
> **核心理念**: 通过对话自动提取高频词汇 → 建立记忆锚点 → 次日主动追问澄清 → 形成连贯的长期记忆

## 核心功能

### 关键词胶囊系统 (Keyword Capsule)
1. **关键词提取** - 从对话中自动提取潜在重要词汇（密码、专有名词、关键概念）
2. **频次排序** - 按提及次数自动排序，频次越高越重要
3. **精确位置** - 记录关键词在memory文件中的精确位置（文件:行号:列号）
4. **记忆锚点** - 对提及3次以上的高频词建立记忆锚点，存入专用memory文件
5. **快速回忆** - 第二天早上通过高频词一键恢复昨日记忆，无需翻阅全部历史
6. **主动检索** - 第二天主动询问高频词的具体含义和上下文
7. **跨天关联** - 追踪跨天持续高频出现的词汇，形成记忆链条
8. **多时间维度分析** - 支持2天、3天、周等多时间尺度的关键词分析

### 事件胶囊系统 (Event Capsule) ⭐ 新增
9. **任务记录** - 记录每个任务的：目的→方法→过程→结果→影响
10. **独立存储** - 每个事件一个独立胶囊文件，不按天合并
11. **经验沉淀** - 按1/2/3/7天间隔回顾，形成知识库
12. **快速检索** - 通过关键词搜索历史任务和经验

### 工具胶囊系统 (Tool Capsule) ⭐ 新增
13. **情景记录** - 记录什么情景下触发工具调用
14. **工具链** - 记录调用的工具及参数
15. **工作流** - 记录完整的步骤流程（输入→工具→输出）
16. **效率评估** - 评估工作流效率，记录改进点
17. **复用机制** - 支持按情景搜索和复用工作流模板

## 工作流程

## 系统架构

```
对话记忆系统 (Conversation Memory)
├── 统一入口 (conversation_memory.py) ⭐
│   ├── 关键词胶囊接口
│   ├── 事件胶囊接口
│   ├── 工具胶囊接口 ⭐
│   ├── 统一日报生成
│   └── 统一搜索接口
│
├── 关键词胶囊子系统 (keyword_tracker.py)
│   ├── 自动提取高频词
│   ├── 频次排序与位置记录
│   ├── 次日快速回忆
│   └── 跨天关键词关联
│
├── 事件胶囊子系统 (task_retrospective.py)
│   ├── 事件胶囊创建 (目的/方法/结果/影响)
│   ├── 按事件独立存储
│   ├── 1/2/3/7天回顾提醒
│   └── 经验知识库检索
│
└── 工具胶囊子系统 (tool_capsule.py) ⭐
    ├── 情景→工具→工作流记录
    ├── 效率评估与改进
    ├── 工作流模板复用
    └── 使用频次统计
```

### 三种胶囊对比

| 特性 | 关键词胶囊 | 事件胶囊 | 工具胶囊 |
|------|------------|----------|----------|
| **记录内容** | 对话中的高频词汇 | 完成的任务/事件 | 情景→工具→工作流 |
| **触发方式** | 自动提取 | 手动创建 | 手动创建 |
| **存储单位** | 按词汇 | 按事件 | 按工具流 |
| **核心数据** | 频次+位置+上下文 | 目的+方法+结果+影响 | 情景+工具链+工作流 |
| **回顾方式** | 次日追问含义 | 1/2/3/7天复盘 | 1/2/3/7天复盘 |
| **文件格式** | keywords_*.json | capsules/CAP_*.json | tool_capsules/TOOL_*.json |

### 阶段1: 实时追踪（当天对话中）

```
用户对话 → 提取关键词 → 更新频次统计 → 按频次排序 → 检查是否≥3次 → 建立记忆锚点（含位置）
```

**触发条件:**
- 检测到可能是密码的字符串（字母数字混合、特殊字符）
- 检测到专有名词（大写字母开头、特定术语）
- 用户明确标记"记住这个词"
- 任何词汇被重复提及

**执行步骤:**
1. 读取当天的 `memory/keywords_YYYY-MM-DD.json`
2. 提取新关键词，更新计数
3. **按频次排序**所有词汇
4. 如果有词汇达到3次阈值，更新 `memory/keyword_anchors.md`
5. **记录精确位置**（文件路径、行号、列号）
6. 保存上下文片段和时间戳

**位置追踪:**
```json
{
  "word": "OpenClaw",
  "count": 8,
  "locations": [
    {"file": "memory/MEMORY.md", "line": 45, "column": 12},
    {"file": "memory/MEMORY.md", "line": 120, "column": 5}
  ]
}
```

### 阶段2: 每日总结（当天结束时）

```
汇总所有关键词 → 按频次排序生成排行榜 → 标记需澄清的高频词 → 准备次日追问清单
```

**输出文件:**
- `memory/keywords_YYYY-MM-DD.json` - 完整频次数据（含位置信息）
- `memory/keyword_daily_summary_YYYY-MM-DD.md` - 日报摘要（带排序和位置）

**日报内容:**
```markdown
## 关键词排行榜 (Top 10)
| 排名 | 关键词 | 频次 | 类型 | 状态 | 位置 |
|------|--------|------|------|------|------|
| 1 | **OpenClaw** | 8 | proper_noun | ? | MEMORY.md:45 |
| 2 | **CVE-2026-25253** | 5 | identifier | ✓ | MEMORY.md:120 |
```

### 阶段3: 次日快速回忆（第二天早上）⭐ 核心功能

**这是本系统的核心功能**——通过昨日高频词一键恢复记忆，无需翻阅全部历史。

```
读取昨日高频词 → 生成快速回忆报告 → 主动追问未澄清词汇 → 标记跨天重复
```

**生成报告:**
- `memory/quick_recall_YYYY-MM-DD.md` - 快速回忆报告

**报告内容:**
```markdown
# 🧠 昨日记忆快速恢复 - 2026-03-15

## 📊 昨日重点概览
昨天共讨论了 **25** 个不同话题，其中 **5** 个是重点：

### 🔥 昨日核心关键词 (Top 5)
1. **OpenClaw** (提及8次)
   - 上下文: 讨论OpenClaw架构设计...
   - 📍 位置: `MEMORY.md:45`, `MEMORY.md:120`

## ❓ 需要今天澄清的重点
### 1. OpenClaw (提及8次)
**上下文片段**: 讨论OpenClaw架构设计...
**出现位置**: `MEMORY.md:45` (时间: 09:15)
**建议追问**: "OpenClaw昨天你提到了好几次，能详细说说这是指什么吗？"

## 💡 今日对话建议
1. **澄清重点**: 主动询问'OpenClaw'的具体含义
2. **快速定位**: 如需回顾详情，可按位置直接跳转到记忆文件
```

**追问模板（带位置）:**
- "早上好！昨天你提到了8次'OpenClaw'，首次出现在 `MEMORY.md:45`，能详细说说这是指什么吗？"
- "昨天你提了5次'CVE-2026-25253'（位置：`MEMORY.md:120`），这是用于什么系统的？"
- "昨天的高频词'Skill'（`SKILL.md:23`），具体含义是？"

### 阶段4: 跨天关联与多时间维度分析（持续追踪）

```
对比昨日vs今日高频词 → 发现重复模式 → 建立记忆链条
├── 单日分析: 每日日报
├── 2天分析: 短期趋势
├── 3天分析: 中期趋势  
└── 周分析: 长期趋势
```

**关联规则:**
- 如果某词昨天≥3次且今天≥3次 → 标记为"持续关注"
- 如果某词昨天高频但今天消失 → 标记为"已解决/遗忘"
- 如果新词今天高频 → 标记为"新焦点"

**多时间维度分析:**

| 时间跨度 | 命令 | 用途 | 报告文件 |
|----------|------|------|----------|
| 2天 | `2day` | 短期趋势、快速回顾 | `keyword_period_report_2day.md` |
| 3天 | `3day` | 中期趋势、阶段总结 | `keyword_period_report_3day.md` |
| 7天(周) | `week` | 长期趋势、周回顾 | `keyword_period_report_week.md` |
| 自定义 | `period` | 任意时间段 | `keyword_period_report_*.md` |

**多时间维度报告内容:**
```markdown
# 📊 本周分析 (2026-03-09 至 2026-03-15)

## 统计概览
| 指标 | 数值 |
|------|------|
| 总天数 | 7 |
| 不同词汇总数 | 156 |
| 高频词汇数 | 12 |

## 🔥 关键词总排行榜 (Top 20)
| 排名 | 关键词 | 总频次 | 出现天数 | 日均频次 |
|------|--------|--------|----------|----------|
| 1 | **OpenClaw** | 45 | 7 | 6.4 |
| 2 | **Skill** | 32 | 6 | 5.3 |
| 3 | **CVE-2026-25253** | 18 | 3 | 6.0 |

## 💡 关键洞察
### 持续关注（7天全勤）
- **OpenClaw**: 45次/7天 - 本周绝对核心话题

### 单日爆发
- **CVE-2026-25253**: 在2026-03-12集中提及12次
```

## 文件结构

```
memory/
├── keywords_2026-03-15.json                    # 当日频次数据（含位置信息）
├── keywords_2026-03-16.json                    # 次日频次数据
├── keyword_anchors.md                          # 记忆锚点（3次以上词汇，含位置）
├── keyword_daily_summary_2026-03-15.md         # 日报（带排序和位置）
├── keyword_chains.md                           # 跨天记忆链条
├── quick_recall_2026-03-15.md                  # 快速回忆报告（次日早上生成）
│
├── keyword_period_report_2026-03-14_to_2026-03-15.md  # 2天分析报告
├── keyword_period_report_2026-03-13_to_2026-03-15.md  # 3天分析报告
└── keyword_period_report_2026-03-09_to_2026-03-15.md  # 本周分析报告
```

## 数据格式

### 每日频次数据 (keywords_YYYY-MM-DD.json)

```json
{
  "date": "2026-03-15",
  "total_words": 25,
  "high_frequency_words": [
    {
      "word": "OpenClaw",
      "count": 5,
      "first_seen": "09:15",
      "last_seen": "17:30",
      "contexts": [
        "讨论OpenClaw架构",
        "OpenClaw安全配置",
        "OpenClaw Skill开发"
      ],
      "type": "proper_noun",
      "clarified": false
    },
    {
      "word": "CVE-2026-25253",
      "count": 3,
      "first_seen": "10:20",
      "last_seen": "14:15",
      "contexts": [
        "安全漏洞CVE-2026-25253",
        "CVE-2026-25253已修复"
      ],
      "type": "identifier",
      "clarified": true,
      "clarification": "OpenClaw的安全漏洞编号"
    }
  ],
  "new_words_today": ["CVE-2026-25253", "Skill"],
  "carried_from_yesterday": ["OpenClaw"]
}
```

### 记忆锚点 (keyword_anchors.md)

```markdown
# 关键词记忆锚点

## 2026-03-15

### OpenClaw (5次)
- **首次提及**: 09:15
- **最后提及**: 17:30
- **上下文**: AI Agent框架、安全讨论、Skill开发
- **状态**: 待澄清
- **追问**: "OpenClaw在你当前工作中具体指什么项目？"

### CVE-2026-25253 (3次)
- **首次提及**: 10:20
- **最后提及**: 14:15
- **上下文**: 安全漏洞讨论
- **状态**: 已澄清
- **含义**: OpenClaw的安全漏洞编号，CVSS 8.8
```

### 记忆链条 (keyword_chains.md)

```markdown
# 跨天记忆链条

## 持续关注 (>2天高频)

### OpenClaw
- **03/15**: 5次 (待澄清)
- **03/16**: 4次 (已澄清: AI Agent框架)
- **趋势**: 持续关注
- **关联**: Skill, Gateway, 安全

## 新焦点 (今日新出现)

### Claude Code
- **03/16**: 3次
- **关联**: 竞品分析, OpenClaw对比
```

## 使用脚本

### 基础命令

```bash
# 1. 提取关键词（带位置信息）
python3 scripts/keyword_tracker.py extract 2026-03-15 "对话内容" memory/MEMORY.md 45

# 2. 生成排序日报（显示Top 10）
python3 scripts/keyword_tracker.py summary 2026-03-15 10

# 3. 跨天对比
python3 scripts/keyword_tracker.py compare 2026-03-15 2026-03-16

# 4. 获取昨天未澄清的词（按频次排序）
python3 scripts/keyword_tracker.py unclear 2026-03-15

# 5. 生成快速回忆报告（第二天早上使用）⭐
python3 scripts/keyword_tracker.py recall 2026-03-15 2026-03-16

# 6. 记录澄清后的含义
python3 scripts/keyword_tracker.py clarify 2026-03-15 "OpenClaw" "AI Agent框架"
```

### 多时间维度分析（新增）

```bash
# 分析连续2天的高频词（短期趋势）
python3 scripts/keyword_tracker.py 2day 2026-03-15
# 分析: 2026-03-14 至 2026-03-15 (2天)
# 输出: keyword_period_report_2026-03-14_to_2026-03-15.md

# 分析连续3天的高频词（中期趋势）
python3 scripts/keyword_tracker.py 3day 2026-03-15
# 分析: 2026-03-13 至 2026-03-15 (3天)
# 输出: keyword_period_report_2026-03-13_to_2026-03-15.md

# 分析最近一周的高频词（长期趋势）
python3 scripts/keyword_tracker.py week 2026-03-15
# 分析: 2026-03-09 至 2026-03-15 (7天)
# 输出: keyword_period_report_2026-03-09_to_2026-03-15.md

# 分析任意时间段
python3 scripts/keyword_tracker.py period 2026-03-01 2026-03-15 "上半月分析"
# 分析: 2026-03-01 至 2026-03-15 (自定义时间段)
# 输出: keyword_period_report_2026-03-01_to_2026-03-15.md
```

### 多时间维度报告解读

**2天分析** - 适合：
- 周末回顾周五+周六的工作
- 连续两天高强度工作后的总结
- 短期任务完成后的复盘

**3天分析** - 适合：
- 一个小迭代/里程碑结束
- 周中回顾前半周进展
- 短期项目阶段总结

**周分析** - 适合：
- 每周五的周报生成
- 长期趋势发现
- 确定下周重点方向

**报告核心指标：**
- **总频次**: 该词在时间段内总共被提及多少次
- **出现天数**: 该词在多少天里出现过
- **日均频次**: 平均每天提及次数（判断热度持续性）
- **每日分布**: 该词在各天的分布情况（发现爆发点）

## 主动追问触发时机

1. **次日早上首次对话** ⭐ - 生成并展示快速回忆报告
2. **检测到昨日关键词再次出现** - 询问是否与昨天相关
3. **用户提及"昨天""之前"等词** - 检索相关记忆锚点

## 追问示例（带位置信息）

**场景1: 次日早上快速回忆** ⭐
> "早上好！昨天你提到了8次'OpenClaw'，首次出现在 `MEMORY.md:45`，能详细说说这是指什么项目吗？"

**场景2: 昨天高频词未澄清**
> "昨天你提了5次'CVE-2026-25253'（位置：`MEMORY.md:120`），这是用于什么系统的？"

**场景3: 跨天重复检测到**
> "昨天和今天你都提到了'Claude Code'，这看起来是个重点，能总结一下你的思考吗？"

**场景4: 快速定位回顾**
> "你昨天提到的'OpenClaw'在 `MEMORY.md:45` 和 `MEMORY.md:120` 有详细记录，需要我跳转到那个位置回顾一下吗？"

## 优先级规则（按频次排序处理）

| 优先级 | 类型 | 阈值 | 处理方式 |
|--------|------|------|----------|
| P0 | 最高频未澄清 | Top 1 | 次日早上首要追问 |
| P1 | 密码/密钥类 | ≥1次 | 立即记录位置，次日确认用途 |
| P2 | 项目/产品名 | ≥3次 | 追问具体含义，记录位置 |
| P3 | 人名/组织 | ≥2次 | 记录关系和位置 |
| P4 | 技术术语 | ≥4次 | 要求解释，记录位置 |
| P5 | 自定义标记 | 用户标记 | 立即记录位置和上下文 |

**频次排序原则:**
- 提及次数越多，优先级越高
- 相同频次按最后提及时间排序
- 日报和追问清单都按频次排序展示

## 注意事项

- **密码类词汇只记录频次和位置，不记录值**（安全考虑）
- **所有词汇按频次自动排序**，高频词优先展示和追问
- **精确位置追踪**：记录文件路径、行号、列号，便于快速跳转
- **追问时机要自然**，次日早上首次对话时主动展示快速回忆报告
- **如果用户拒绝澄清，标记为"用户暂不澄清"**
- **每日总结在对话结束时自动生成**（含排序和位置）
- **跨天关联在次日首次对话时触发**（生成快速回忆报告）
- **无需翻阅全部历史**，通过高频词即可快速恢复昨日记忆
- **多时间维度分析按需生成**，可用于周报、阶段总结等场景
  - 2天分析：适合短期任务复盘
  - 3天分析：适合迭代/里程碑总结
  - 周分析：适合周报生成和长期趋势发现

---

# 任务复盘与经验知识库 ⭐ 新增

## 事件胶囊 (Event Capsule)

每个完成的任务都封装成一个"事件胶囊"，包含完整的决策链条：

```
目的 (Why) → 方法 (How) → 过程 (Process) → 结果 (Result) → 影响 (Impact)
```

### 胶囊存储规则

**事件胶囊按事件独立存储，不按天合并：**

```
今天处理10件事 → 10个独立事件胶囊
capsules/
├── CAP_20260315093012_a1b2c3.json  # 事件1：创建对话记忆Skill
├── CAP_20260315101520_b2c3d4.json  # 事件2：修复登录bug
├── CAP_20260315113045_c3d4e5.json  # 事件3：优化UI
... (共10个)

明天处理100件事 → 100个独立事件胶囊  
capsules/
├── CAP_20260316083010_d4e5f6.json  # 事件11
├── CAP_20260316084530_e5f6g7.json  # 事件12
... (共100个，累计110个)
```

**每个事件胶囊独立存在：**
- 有唯一的 `capsule_id`
- 独立的JSON文件
- 独立的Markdown文档
- 每日索引只是引用，不是合并

### 事件胶囊数据结构

```json
{
  "capsule_id": "CAP_20260315093012_a1b2c3",  // 唯一ID
  "title": "创建对话记忆Skill",
  "created_date": "2026-03-15",                // 创建日期
  "timestamp": "2026-03-15T09:30:12",          // 精确时间
  "purpose": "解决跨天记忆丢失问题",
  "method": "Python脚本自动提取关键词",
  "process": "1.分析需求 2.设计 3.编写 4.测试",
  "result": "success",
  "result_detail": "完成关键词追踪脚本",
  "impact": "大幅提升记忆连贯性",
  "keywords": ["对话记忆", "Python"],
  "review_schedule": [1, 2, 3, 7],
  "reviews_completed": [],
  "status": "active"
}
```

### 事件胶囊Markdown格式

```markdown
# 💊 事件胶囊: 创建对话记忆Skill

**胶囊ID**: `CAP_20260315093012_a1b2c3`  
**创建日期**: 2026-03-15  
**状态**: ✅ SUCCESS

---

## 🎯 目的 (Purpose)

解决跨天记忆丢失问题，建立主动回忆机制

## 🔧 方法 (Method)

Python脚本自动提取关键词 + 频次排序 + 位置追踪

## 📝 过程 (Process)

1. 分析需求
2. 设计数据格式
3. 编写脚本
4. 测试验证

## 🏁 结果 (Result)

**状态**: ✅ success

完成关键词追踪脚本，支持多时间维度分析

## 🌊 影响 (Impact)

后续可以自动追踪所有对话重点，次日主动追问，大幅提升记忆连贯性

---

## 🏷️ 元数据

**关键词**: 对话记忆, 关键词追踪, Python

**回顾计划**: 1天后, 2天后, 3天后, 7天后
```

---

## 使用脚本 (task_retrospective.py)

### 创建事件胶囊

```bash
python3 scripts/task_retrospective.py create 2026-03-15 '{
  "title": "创建对话记忆Skill",
  "purpose": "解决跨天记忆丢失",
  "method": "Python脚本自动提取",
  "process": "1.分析需求 2.设计 3.编写 4.测试",
  "result": "success",
  "result_detail": "完成脚本",
  "impact": "大幅提升记忆连贯性",
  "keywords": ["对话记忆", "Python"]
}'
```

### 生成每日任务总结

```bash
python3 scripts/task_retrospective.py summary 2026-03-15
# 输出: daily_retrospective_2026-03-15.md
```

### 生成回顾提醒（1/2/3/7天法则）

```bash
python3 scripts/task_retrospective.py review 2026-03-16
# 检查3/15(1天前)、3/14(2天前)、3/13(3天前)、3/09(7天前)的胶囊
# 输出: review_reminder_2026-03-16.md
```

### 标记已完成回顾

```bash
python3 scripts/task_retrospective.py mark CAP_20260315093012_a1b2c3 1
# 标记该胶囊已完成1天后的回顾
```

### 搜索经验知识库

```bash
python3 scripts/task_retrospective.py search "Python"
# 搜索所有涉及Python的胶囊
```

---

## 文件结构（含任务复盘）

```
memory/
├── keywords_2026-03-15.json                    # 关键词频次数据
├── keyword_anchors.md                          # 关键词记忆锚点
├── keyword_daily_summary_2026-03-15.md         # 关键词日报
├── quick_recall_2026-03-15.md                  # 快速回忆报告
│
├── capsules/                                   # 时间胶囊目录 ⭐ 按事件独立存储
│   ├── CAP_20260315093012_a1b2c3.json          # 事件1：创建对话记忆Skill
│   ├── CAP_20260315093012_a1b2c3.md            # 事件1的Markdown
│   ├── CAP_20260315101520_b2c3d4.json          # 事件2：修复登录bug
│   ├── CAP_20260315101520_b2c3d4.md            # 事件2的Markdown
│   ├── CAP_20260315113045_c3d4e5.json          # 事件3：优化UI
│   ├── CAP_20260315113045_c3d4e5.md            # 事件3的Markdown
│   └── ...                                     # 更多事件（每天数量不固定）
│
├── capsule_index_2026-03-15.json               # 每日胶囊索引（只是引用列表）
├── daily_retrospective_2026-03-15.md           # 每日任务总结（汇总展示）⭐
└── review_reminder_2026-03-16.md               # 回顾提醒报告（跨天检索）⭐
```

**存储规则：**
- `capsules/` 下**每个事件一个独立文件**，不按天合并
- 今天10个事件 → **10个独立胶囊文件**
- 明天100个事件 → **100个独立胶囊文件**（累计110个）
- `capsule_index_*.json` 只是索引引用，方便按天查找，不改变独立存储结构

---

## 回顾法则 (1/2/3/7)

| 天数 | 回顾重点 | 核心问题 |
|------|----------|----------|
| **1天后** | 即时复盘 | 结果是否符合预期？有什么意外？ |
| **2天后** | 方法验证 | 用的方法有效吗？可以复用吗？ |
| **3天后** | 影响评估 | 对后续工作有什么影响？ |
| **7天后** | 经验沉淀 | 这件事教会了什么？如何做得更好？ |

---

## 统一入口使用指南 ⭐

### 初始化记忆库

```bash
python3 scripts/conversation_memory.py init
```

输出：
```
✅ 对话记忆库初始化完成
📁 记忆库位置: /path/to/memory

目录结构:
  - memory/capsules/       # 事件胶囊存储
  - memory/keywords/       # 关键词数据
  - memory/tool_capsules/  # 工具胶囊存储 ⭐
  - memory/retrospectives/ # 复盘报告
  - memory/chains/         # 记忆链条
```

### 统一命令入口

```bash
# 关键词胶囊操作
python3 scripts/conversation_memory.py keyword extract 2026-03-15 "对话内容"
python3 scripts/conversation_memory.py keyword summary 2026-03-15 --top 10
python3 scripts/conversation_memory.py keyword recall 2026-03-14 2026-03-15
python3 scripts/conversation_memory.py keyword period 2026-03-09 2026-03-15 "本周"

# 事件胶囊操作
python3 scripts/conversation_memory.py event create 2026-03-15 '{"title":"xxx",...}'
python3 scripts/conversation_memory.py event summary 2026-03-15
python3 scripts/conversation_memory.py event review 2026-03-16
python3 scripts/conversation_memory.py event mark CAP_xxx 1
python3 scripts/conversation_memory.py event search "Python"

# 工具胶囊操作 ⭐
python3 scripts/conversation_memory.py tool create 2026-03-15 '{
  "title": "自动化部署流程",
  "trigger": {"scenario": "代码合并到main分支", "keywords": ["deploy", "merge"]},
  "tools": [{"name": "GitHub Actions", "type": "CI/CD", "purpose": "自动构建"}],
  "workflow": [{"step": 1, "action": "触发构建", "tool": "GitHub Actions"}]
}'
python3 scripts/conversation_memory.py tool search "部署"
python3 scripts/conversation_memory.py tool get TOOL_xxx
python3 scripts/conversation_memory.py tool use TOOL_xxx

# 生成统一日报（关键词+事件+工具）
python3 scripts/conversation_memory.py report daily 2026-03-15

# 统一搜索
python3 scripts/conversation_memory.py search "关键词"
```

### 统一日报示例

```bash
python3 scripts/conversation_memory.py report daily 2026-03-15
```

输出文件 `memory/daily_report_2026-03-15.md`：

```markdown
# 📊 2026-03-15 对话记忆日报

> 对话记忆系统 - 关键词胶囊 + 事件胶囊 + 工具胶囊

---

## 🔑 关键词胶囊

### 统计概览
- 总词汇数: 25
- 高频词汇(≥3次): 5
- 新出现词汇: 12

### Top 5 高频词
1. **OpenClaw** (8次) ?
2. **Skill** (5次) ?
3. **CVE-2026-25253** (3次) ✓

### ❓ 待澄清（明天追问）
- **OpenClaw**: 提及8次
- **Skill**: 提及5次

---

## 💊 事件胶囊

### 统计概览
- 总事件数: 3
- ✅ 成功: 2
- ❌ 失败: 0
- ⚠️ 部分完成: 1

### 今日事件
1. ✅ **创建对话记忆Skill**
   关键词: 对话记忆, Python
2. ⚠️ **优化前端UI**
   关键词: 前端, Vue
3. ✅ **修复登录bug**
   关键词: Bug修复

---

## 🔧 工具胶囊

### 统计概览
- 总工具流: 2
- 高频使用: 1

### 今日工具流
1. **自动化部署流程** (使用1次)
   - 触发: 代码合并到main分支
   - 工具: GitHub Actions
   - 效率: 高
2. **数据库备份脚本** (使用1次)
   - 触发: 每日凌晨
   - 工具: Python脚本 + Cron
   - 效率: 中

---

## 🔄 明日提醒

### 关键词回顾
- 追问昨天未澄清的高频词

### 事件回顾（1/2/3/7天法则）
明天有 **2** 个事件需要回顾

### 工具流回顾
- 检查工具流效率，记录改进点
```

---

## 记忆库文件结构（完整版）

```
memory/                                 # 对话记忆库根目录
│
├── README.md                           # 记忆库说明
│
├── keywords/                           # 关键词胶囊数据
│   ├── keywords_2026-03-15.json
│   ├── keyword_anchors.md
│   ├── keyword_daily_summary_2026-03-15.md
│   ├── keyword_chains.md
│   └── quick_recall_2026-03-15.md
│
├── capsules/                           # 事件胶囊存储 ⭐
│   ├── CAP_20260315093012_a1b2c3.json
│   ├── CAP_20260315093012_a1b2c3.md
│   ├── CAP_20260315101520_b2c3d4.json
│   ├── CAP_20260315101520_b2c3d4.md
│   └── ...
│
├── tool_capsules/                      # 工具胶囊存储 ⭐
│   ├── TOOL_20260315103000_a1b2c3.json
│   ├── TOOL_20260315103000_a1b2c3.md
│   └── ...
│
├── retrospectives/                     # 复盘报告
│   ├── capsule_index_2026-03-15.json
│   ├── daily_retrospective_2026-03-15.md
│   └── review_reminder_2026-03-16.md
│
├── reports/                            # 统一日报 ⭐
│   └── daily_report_2026-03-15.md
│
└── chains/                             # 记忆链条
    └── keyword_chains.md
```

---

## 使用建议

### 每日 workflow

```bash
# 1. 工作时记录事件（每个重要任务完成后）
python3 scripts/conversation_memory.py event create 2026-03-15 '{
  "title": "完成xxx功能",
  "purpose": "解决用户反馈的xxx问题",
  "method": "使用xxx技术方案",
  "process": "1.分析 2.设计 3.开发 4.测试",
  "result": "success",
  "impact": "用户满意度提升",
  "keywords": ["功能开发", "用户反馈"]
}'

# 2. 记录工具流（当有标准化流程时）⭐
python3 scripts/conversation_memory.py tool create 2026-03-15 '{
  "title": "自动化部署流程",
  "trigger": {
    "scenario": "代码合并到main分支",
    "keywords": ["deploy", "merge"],
    "conditions": ["PR通过", "CI检查通过"]
  },
  "tools": [
    {"name": "GitHub Actions", "type": "CI/CD", "purpose": "自动构建部署", "params": {"branch": "main"}}
  ],
  "workflow": [
    {"step": 1, "action": "触发构建", "tool": "GitHub Actions", "input": "代码推送", "output": "构建成功"},
    {"step": 2, "action": "运行测试", "tool": "pytest", "input": "构建产物", "output": "测试报告"}
  ],
  "result": "success",
  "efficiency": "高",
  "keywords": ["部署", "自动化", "CI/CD"]
}'

# 3. 对话自动提取关键词（系统自动）
python3 scripts/conversation_memory.py keyword extract 2026-03-15 "对话内容"

# 4. 每日结束时生成统一日报
python3 scripts/conversation_memory.py report daily 2026-03-15

# 5. 次日早上查看回顾提醒
python3 scripts/conversation_memory.py event review 2026-03-16
python3 scripts/conversation_memory.py keyword recall 2026-03-14 2026-03-15
```

### 工具流复用

```bash
# 搜索已有的工具流模板
python3 scripts/conversation_memory.py tool search "部署"

# 获取工作流模板
python3 scripts/conversation_memory.py tool get TOOL_20260315103000_a1b2c3

# 使用工具流（增加使用次数）
python3 scripts/conversation_memory.py tool use TOOL_20260315103000_a1b2c3
```

### 周期性复盘

```bash
# 每周五生成本周总结
python3 scripts/conversation_memory.py keyword period 2026-03-09 2026-03-15 "本周"

# 搜索历史经验
python3 scripts/conversation_memory.py search "Python"
python3 scripts/conversation_memory.py search "Bug修复"
```
```