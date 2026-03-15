# 关键词记忆存储格式规范

## 文件概述

关键词记忆追踪系统使用以下文件格式存储数据：

| 文件 | 格式 | 用途 | 更新频率 |
|------|------|------|----------|
| `keywords_YYYY-MM-DD.json` | JSON | 每日关键词频次数据 | 实时 |
| `keyword_anchors.md` | Markdown | 高频词记忆锚点 | 达到阈值时 |
| `keyword_daily_summary_YYYY-MM-DD.md` | Markdown | 日报摘要 | 每日结束 |
| `keyword_chains.md` | Markdown | 跨天记忆链条 | 次日对比时 |
| `quick_recall_YYYY-MM-DD.md` | Markdown | 快速回忆报告 | 次日早上 |
| `keyword_period_report_*.md` | Markdown | 多时间维度分析报告 | 按需生成 |

### 文件类型说明

- **日报文件**: `keywords_*.json`, `keyword_daily_summary_*.md` - 每天自动生成
- **记忆锚点**: `keyword_anchors.md` - 高频词持续累积
- **记忆链条**: `keyword_chains.md` - 跨天关联持续累积
- **快速回忆**: `quick_recall_*.md` - 次日早上生成
- **周期报告**: `keyword_period_report_*.md` - 2天/3天/周/自定义时间段生成

---

## 核心改进特性

### 1. 频次排序 (Frequency Ranking)

所有词汇按提及次数自动排序，频次越高表示越重要。

```markdown
## 关键词排行榜 (Top 10)

| 排名 | 关键词 | 频次 | 类型 | 状态 | 位置 |
|------|--------|------|------|------|------|
| 1 | **OpenClaw** | 8 | proper_noun | ? | MEMORY.md:45 |
| 2 | **CVE-2026-25253** | 5 | identifier | ✓ | MEMORY.md:120 |
| 3 | **Skill** | 4 | proper_noun | ? | SKILL.md:23 |
```

### 2. 精确位置追踪 (Precise Location Tracking)

每个关键词都记录其在源文件中的精确位置：

```json
{
  "word": "OpenClaw",
  "locations": [
    {
      "file": "memory/MEMORY.md",
      "line": 45,
      "column": 12,
      "char_position": 1234,
      "timestamp": "09:15"
    },
    {
      "file": "memory/MEMORY.md", 
      "line": 120,
      "column": 5,
      "char_position": 5678,
      "timestamp": "14:30"
    }
  ]
}
```

**位置格式**: `文件名:行号:列号`

**使用场景**:
- 快速跳转到记忆文件的具体位置
- 无需搜索，直接定位
- 追溯上下文

### 3. 快速回忆报告 (Quick Recall)

次日早上自动生成，通过高频词一键恢复昨日记忆：

```markdown
# 🧠 昨日记忆快速恢复 - 2026-03-15

## 📊 昨日重点概览
昨天共讨论了 **25** 个不同话题，其中 **5** 个是重点：

### 🔥 昨日核心关键词 (Top 5)

1. **OpenClaw** (提及8次)
   - 上下文: 讨论OpenClaw架构设计、安全漏洞分析...
   - 📍 位置: `MEMORY.md:45`, `MEMORY.md:120`

2. **CVE-2026-25253** (提及5次)
   - 上下文: 安全漏洞讨论...
   - 📍 位置: `MEMORY.md:78`

## ❓ 需要今天澄清的重点

昨天提到了以下重要词汇但含义尚不明确：

### 1. OpenClaw (提及8次)
**上下文片段**:
  - 讨论OpenClaw架构设计...
  - OpenClaw安全漏洞分析...

**出现位置**:
  - `MEMORY.md:45` (时间: 09:15)
  - `MEMORY.md:120` (时间: 14:30)

**建议追问**: "OpenClaw昨天你提到了好几次，能详细说说这是指什么吗？"

## 💡 今日对话建议

基于昨日记忆，今天可以：
1. **澄清重点**: 主动询问'OpenClaw'的具体含义
2. **延续话题**: 基于'CVE-2026-25253'继续深入讨论  
3. **快速定位**: 如需回顾详情，可按位置直接跳转到记忆文件
4. **对比追踪**: 今天继续提及的词汇将自动标记为'持续关注'
```

---

## JSON 数据格式

### 每日关键词数据 (keywords_YYYY-MM-DD.json)

```json
{
  "date": "2026-03-15",
  "total_words": 25,
  "high_frequency_words": [
    {
      "word": "OpenClaw",
      "count": 8,
      "first_seen": "09:15",
      "last_seen": "17:30",
      "contexts": [
        "讨论OpenClaw架构设计",
        "OpenClaw安全漏洞分析",
        "OpenClaw Skill开发"
      ],
      "locations": [
        {
          "file": "memory/MEMORY.md",
          "line": 45,
          "column": 12,
          "char_position": 1234,
          "timestamp": "09:15"
        }
      ],
      "type": "proper_noun",
      "clarified": false,
      "clarification": null
    }
  ],
  "all_words": {
    "OpenClaw": {
      "count": 8,
      "first_seen": "09:15",
      "last_seen": "17:30",
      "contexts": [...],
      "locations": [...],
      "type": "proper_noun",
      "clarified": false,
      "clarification": null
    }
  },
  "new_words_today": ["OpenClaw", "CVE-2026-25253"],
  "carried_from_yesterday": ["Claude Code"]
}
```

#### 词汇数据结构（含位置）

| 字段 | 类型 | 说明 |
|------|------|------|
| `word` | string | 词汇本身 |
| `count` | int | 提及次数（排序依据） |
| `first_seen` | string | 首次提及时间，格式 HH:MM |
| `last_seen` | string | 最后提及时间，格式 HH:MM |
| `contexts` | array | 上下文片段（最多3个） |
| `locations` | array | 出现位置列表（最多5个） |
| `type` | string | 词汇类型 |
| `clarified` | bool | 是否已澄清含义 |
| `clarification` | string/null | 澄清后的含义说明 |

#### 位置数据格式

| 字段 | 类型 | 说明 |
|------|------|------|
| `file` | string | 源文件路径 |
| `line` | int | 行号（从1开始） |
| `column` | int | 列号（从0开始） |
| `char_position` | int | 字符绝对位置 |
| `timestamp` | string | 时间 HH:MM |

---

## Markdown 文档格式

### 记忆锚点 (keyword_anchors.md)

```markdown
# 关键词记忆锚点

## 2026-03-15

### OpenClaw (8次)
- **日期**: 2026-03-15
- **首次提及**: 09:15
- **最后提及**: 17:30
- **上下文**: 讨论OpenClaw架构, OpenClaw安全漏洞分析
- **位置**: `MEMORY.md:45`, `MEMORY.md:120`
- **类型**: proper_noun
- **状态**: 待澄清
- **追问**: "OpenClaw在你当前工作中具体指什么？"

### CVE-2026-25253 (5次)
- **日期**: 2026-03-15
- **首次提及**: 10:20
- **最后提及**: 14:15
- **上下文**: 安全漏洞讨论
- **位置**: `MEMORY.md:78`
- **类型**: identifier
- **状态**: 已澄清
- **含义**: OpenClaw的安全漏洞编号，CVSS评分8.8
```

---

### 日报摘要 (keyword_daily_summary_YYYY-MM-DD.md)

```markdown
# 关键词日报 - 2026-03-15

## 统计概览
- 总词汇数: 25
- 高频词汇(≥3次): 3
- 新出现词汇: 12

## 关键词排行榜 (Top 10)

| 排名 | 关键词 | 频次 | 类型 | 状态 | 位置 |
|------|--------|------|------|------|------|
| 1 | **OpenClaw** | 8 | proper_noun | ? | MEMORY.md:45 |
| 2 | **CVE-2026-25253** | 5 | identifier | ✓ | MEMORY.md:78 |
| 3 | **Skill** | 4 | proper_noun | ? | SKILL.md:23 |

## 高频词汇详情（按重要性排序）

### OpenClaw (提及8次) - 🔍 待澄清
- **首次**: 09:15, **最后**: 17:30
- **上下文**: 讨论OpenClaw架构设计
- **位置**: 
  - `MEMORY.md:45:12`
  - `MEMORY.md:120:5`

### CVE-2026-25253 (提及5次) - ✅ 已澄清
- **首次**: 10:20, **最后**: 14:15
- **上下文**: 安全漏洞讨论
- **位置**: `MEMORY.md:78:8`
- **含义**: OpenClaw安全漏洞编号

## 🔔 明日追问清单（按重要性排序）

1. **OpenClaw** (提及8次)
   - 追问: "OpenClaw在你当前工作中具体指什么？"
   - 首次出现位置: `MEMORY.md:45`

2. **Skill** (提及4次)
   - 追问: "Skill在你当前工作中具体指什么？"
   - 首次出现位置: `SKILL.md:23`
```

---

### 记忆链条 (keyword_chains.md)

```markdown
# 跨天记忆链条

## 2026-03-15 → 2026-03-16

### 持续关注（两天均高频）
- **OpenClaw**: 持续焦点 (昨日8次，今日6次)
- **Skill**: 持续焦点 (昨日4次，今日5次)

### 新焦点（今天新出现）
- **Claude Code**: 新增关注点 (今日4次)
- **Gateway**: 新增关注点 (今日3次)

### 已消退（昨天高频今天消失）
- **CVE-2026-25253**: 可能已解决或遗忘 (昨日5次，今日0次)
```

---

## 使用示例

### 示例1: 记录新关键词（带位置信息）

```python
from keyword_tracker import KeywordTracker

tracker = KeywordTracker()
text = "我们需要修复OpenClaw的安全问题。OpenClaw的CVE-2026-25253漏洞很严重。"

# 记录关键词，同时记录源文件位置
new_high = tracker.update_keywords(
    date="2026-03-15", 
    text=text,
    file_path="memory/MEMORY.md",
    line_offset=45
)

# 返回达到3次阈值的词汇，按频次排序
# [
#   {"word": "OpenClaw", "count": 3, "type": "proper_noun", 
#    "locations": [{"file": "memory/MEMORY.md", "line": 45, ...}]}
# ]
```

### 示例2: 生成带排序的日报

```python
# 生成日报，显示Top 10关键词
summary = tracker.generate_summary("2026-03-15", top_n=10)

# 输出包含：
# - 关键词排行榜（按频次排序）
# - 每个词的位置信息
# - 明日追问清单（按重要性排序）
```

### 示例3: 次日快速回忆（核心功能）

```python
# 第二天早上生成快速回忆报告
recall = tracker.generate_quick_recall(
    yesterday_date="2026-03-15",
    today_date="2026-03-16"
)

# 输出包含：
# - 昨日核心关键词Top 5
# - 每个词的上下文片段
# - 精确位置信息（可快速跳转）
# - 建议追问方式
# - 今日对话建议
```

### 示例4: 跨天对比

```python
result = tracker.compare_days("2026-03-15", "2026-03-16")
# {
#   "persistent": ["OpenClaw"],      # 持续关注
#   "new_high": ["Claude Code"],     # 新焦点
#   "disappeared": ["CVE-2026-25253"] # 已消退
# }
```

### 示例5: 记录澄清

```python
tracker.clarify_word("2026-03-15", "OpenClaw", 
    "OpenClaw是一个开源的AI Agent框架，用于构建智能助手")
```

---

## 命令行使用

```bash
# 1. 提取并更新关键词（带位置）
python3 scripts/keyword_tracker.py extract 2026-03-15 "对话内容" memory/MEMORY.md 45

# 2. 生成排序日报（显示Top 10）
python3 scripts/keyword_tracker.py summary 2026-03-15 10

# 3. 跨天对比
python3 scripts/keyword_tracker.py compare 2026-03-15 2026-03-16

# 4. 获取昨天未澄清的词（按频次排序）
python3 scripts/keyword_tracker.py unclear 2026-03-15

# 5. 生成快速回忆报告（第二天早上使用）
python3 scripts/keyword_tracker.py recall 2026-03-15 2026-03-16

# 6. 记录澄清后的含义
python3 scripts/keyword_tracker.py clarify 2026-03-15 "OpenClaw" "AI Agent框架"
```

---

## 主动追问集成

### 次日首次对话触发（增强版）

```python
# 获取昨天未澄清的高频词（已按频次排序）
unclear = tracker.get_yesterday_unclear("2026-03-15")

# 生成追问提示，包含位置信息
if unclear:
    top_word = unclear[0]  # 最重要的词
    prompt = f"""
    早上好！昨天你多次提到'{top_word['word']}'（{top_word['count']}次），
    首次出现在 {top_word['locations'][0]['file']}:{top_word['locations'][0]['line']}，
    能详细说说这是指什么吗？
    """
```

### 快速定位集成

```python
# 用户想回顾某个关键词的上下文
def quick_locate(word, date="2026-03-15"):
    data = tracker.load_daily_data(date)
    if word in data['all_words']:
        locations = data['all_words'][word]['locations']
        for loc in locations:
            print(f"📍 {loc['file']}:{loc['line']}:{loc['column']}")
            # 可直接打开文件跳转到指定行
```

---

## 多时间维度报告格式

### 时间段分析报告 (keyword_period_report_YYYY-MM-DD_to_YYYY-MM-DD.md)

```markdown
# 📊 本周分析 (2026-03-09 至 2026-03-15)

> 时间范围: 2026-03-09 至 2026-03-15 (7天)

## 统计概览

| 指标 | 数值 |
|------|------|
| 总天数 | 7 |
| 不同词汇总数 | 156 |
| 高频词汇数 | 12 |

## 🔥 关键词总排行榜 (Top 20)

| 排名 | 关键词 | 总频次 | 出现天数 | 日均频次 | 类型 |
|------|--------|--------|----------|----------|------|
| 1 | **OpenClaw** | 45 | 7 | 6.4 | proper_noun |
| 2 | **Skill** | 32 | 6 | 5.3 | proper_noun |
| 3 | **CVE-2026-25253** | 18 | 3 | 6.0 | identifier |

## ⭐ 高频词汇详情（重点追踪）

### OpenClaw (总计45次，7天)
- **类型**: proper_noun
- **日均**: 6.4次/天
- **每日分布**: 2026-03-09(8次), 2026-03-10(6次), ..., 2026-03-15(7次)
- **关键位置**: 
  - `MEMORY.md:45`
  - `MEMORY.md:120`

## 📈 每日统计趋势

| 日期 | 词汇数 | 高频词数 |
|------|--------|----------|
| 2026-03-09 | 25 | 3 |
| 2026-03-10 | 28 | 4 |
| ... | ... | ... |

## 💡 关键洞察

### 持续关注（7天全勤）
- **OpenClaw**: 45次/7天 - 本周绝对核心话题

### 单日爆发
- **CVE-2026-25253**: 在2026-03-12集中提及12次

## 📝 后续建议

1. **重点澄清**: 对高频但未澄清的词汇进行追问
2. **趋势观察**: 关注持续多天的关键词，可能是长期重点
3. **快速定位**: 使用位置信息快速回顾相关上下文
```

### 时间段JSON数据结构

```json
{
  "period": "本周分析 (2026-03-09 - 2026-03-15)",
  "start_date": "2026-03-09",
  "end_date": "2026-03-15",
  "total_days": 7,
  "total_unique_words": 156,
  "top_words": [
    {
      "word": "OpenClaw",
      "total_count": 45,
      "days_appeared": 7,
      "daily_counts": {
        "2026-03-09": 8,
        "2026-03-10": 6,
        "2026-03-11": 7,
        "2026-03-12": 5,
        "2026-03-13": 6,
        "2026-03-14": 6,
        "2026-03-15": 7
      },
      "type": "proper_noun",
      "contexts": [...],
      "locations": [...]
    }
  ],
  "high_frequency_words": [...],
  "daily_stats": {
    "2026-03-09": {"total_words": 25, "high_freq_count": 3},
    "2026-03-10": {"total_words": 28, "high_freq_count": 4}
  },
  "dates_covered": ["2026-03-09", "2026-03-10", ...]
}
```

### 指标说明

| 指标 | 说明 | 用途 |
|------|------|------|
| `total_count` | 时间段内总提及次数 | 判断话题热度 |
| `days_appeared` | 该词在多少天出现过 | 判断持续性 |
| `daily_counts` | 每日分布 | 发现爆发点 |
| `avg_count` | 日均频次 | 判断稳定关注度 |

---

## 任务复盘存储格式

### 事件胶囊 (capsules/CAP_*.json)

```json
{
  "capsule_id": "CAP_20260315093012_a1b2c3",
  "title": "创建对话记忆Skill",
  "created_date": "2026-03-15",
  "timestamp": "2026-03-15T09:30:12",
  "purpose": "解决跨天记忆丢失问题，建立主动回忆机制",
  "method": "Python脚本自动提取关键词 + 频次排序 + 位置追踪",
  "process": "1.分析需求 2.设计数据格式 3.编写脚本 4.测试验证",
  "result": "success",
  "result_detail": "完成关键词追踪脚本，支持多时间维度分析",
  "impact": "后续可以自动追踪所有对话重点，次日主动追问，大幅提升记忆连贯性",
  "keywords": ["对话记忆", "关键词追踪", "Python"],
  "related_files": [
    "skills/conversation-memory/SKILL.md",
    "skills/conversation-memory/scripts/keyword_tracker.py"
  ],
  "review_schedule": [1, 2, 3, 7],
  "reviews_completed": [1, 2],
  "status": "active"
}
```

#### 字段说明

| 字段 | 类型 | 说明 |
|------|------|------|
| `capsule_id` | string | 唯一标识符，格式：CAP_时间戳_哈希 |
| `title` | string | 任务标题 |
| `created_date` | string | 创建日期 YYYY-MM-DD |
| `purpose` | string | 目的：为什么要做这件事 |
| `method` | string | 方法：主要用什么方法解决 |
| `process` | string | 过程：简单记录执行步骤 |
| `result` | string | 结果状态：success/failure/partial/unknown |
| `result_detail` | string | 结果详情描述 |
| `impact` | string | 影响：成功/失败后的影响 |
| `keywords` | array | 关键词标签，用于检索 |
| `related_files` | array | 相关文件路径 |
| `review_schedule` | array | 回顾间隔天数，默认[1,2,3,7] |
| `reviews_completed` | array | 已完成的回顾（记录天数） |
| `status` | string | 状态：active/archived |

---

### 每日胶囊索引 (capsule_index_YYYY-MM-DD.json)

```json
[
  {
    "capsule_id": "CAP_20260315093012_a1b2c3",
    "title": "创建对话记忆Skill",
    "result": "success",
    "keywords": ["对话记忆", "关键词追踪", "Python"],
    "created_time": "2026-03-15T09:30:12"
  },
  {
    "capsule_id": "CAP_20260315103045_d4e5f6",
    "title": "优化前端UI",
    "result": "partial",
    "keywords": ["前端", "UI", "Vue"],
    "created_time": "2026-03-15T10:30:45"
  }
]
```

---

### 每日任务总结 (daily_retrospective_YYYY-MM-DD.md)

```markdown
# 📋 2026-03-15 任务总结

## 统计概览

| 指标 | 数值 |
|------|------|
| 总任务数 | 5 |
| ✅ 成功 | 3 |
| ❌ 失败 | 1 |
| ⚠️ 部分完成 | 1 |

## 任务清单

| # | 任务 | 结果 | 关键词 |
|---|------|------|--------|
| 1 | 创建对话记忆Skill | ✅ | 对话记忆, Python |
| 2 | 优化前端UI | ⚠️ | 前端, Vue |
| 3 | 修复登录bug | ✅ | Bug修复 |
| ... | ... | ... | ... |

## 🔑 今日关键词云

- **对话记忆**: 2次
- **Python**: 3次
- **前端**: 2次
```

---

### 回顾提醒报告 (review_reminder_YYYY-MM-DD.md)

```markdown
# 🔄 2026-03-16 回顾提醒

> 基于1/2/3/7天间隔回顾法则

今天共有 **3** 个任务胶囊需要回顾：

## 回顾清单

### 🔴 1天前 (1个)

- ✅ **创建对话记忆Skill**
  - 创建: 2026-03-15 | 关键词: 对话记忆, Python
  - 胶囊ID: `CAP_20260315093012_a1b2c3`

### 🟠 2天前 (1个)

- ⚠️ **优化前端UI**
  - 创建: 2026-03-14 | 关键词: 前端, Vue
  - 胶囊ID: `CAP_20260314103045_d4e5f6`

### 🟢 7天前 (1个)

- ✅ **完成项目架构设计**
  - 创建: 2026-03-09 | 关键词: 架构, 设计
  - 胶囊ID: `CAP_20260309093012_g7h8i9`

## 💡 回顾建议

对每个胶囊思考：
1. **当时的决定是否正确？**
2. **方法是否有效，可以复用？**
3. **结果与预期有何差异？**
4. **现在的做法会有什么不同？**
```

---

### 回顾法则 (1/2/3/7)

| 天数 | 回顾重点 | 核心问题 | 目的 |
|------|----------|----------|------|
| **1天后** | 即时复盘 | 结果是否符合预期？有什么意外？ | 及时纠正 |
| **2天后** | 方法验证 | 用的方法有效吗？可以复用吗？ | 沉淀方法 |
| **3天后** | 影响评估 | 对后续工作有什么影响？ | 评估价值 |
| **7天后** | 经验沉淀 | 这件事教会了什么？如何做得更好？ | 知识积累 |

---

## 完整文件结构

```
memory/
│
├── 关键词胶囊系统
│   ├── keywords_2026-03-15.json                    # 关键词频次数据
│   ├── keyword_anchors.md                          # 关键词记忆锚点
│   ├── keyword_daily_summary_2026-03-15.md         # 关键词日报
│   ├── keyword_chains.md                           # 跨天记忆链条
│   └── quick_recall_2026-03-15.md                  # 快速回忆报告
│
├── 事件胶囊系统 ⭐ 按事件独立存储
│   ├── capsules/                                   # 每个事件一个独立文件
│   │   ├── CAP_20260315093012_a1b2c3.json          # 事件1
│   │   ├── CAP_20260315093012_a1b2c3.md
│   │   ├── CAP_20260315101520_b2c3d4.json          # 事件2
│   │   ├── CAP_20260315101520_b2c3d4.md
│   │   ├── CAP_20260315113045_c3d4e5.json          # 事件3
│   │   ├── CAP_20260315113045_c3d4e5.md
│   │   └── ...                                     # 每天数量不固定
│   │
│   ├── capsule_index_2026-03-15.json               # 每日索引（引用列表）
│   ├── daily_retrospective_2026-03-15.md           # 每日汇总展示
│   └── review_reminder_2026-03-16.md               # 跨天回顾提醒
│
└── 周期分析报告
    └── keyword_period_report_*.md
```

**两种胶囊区分：**

| 类型 | 文件位置 | 存储内容 | 数量特点 |
|------|----------|----------|----------|
| **关键词胶囊** | `keywords_*.json` | 高频词汇+频次+位置 | 每天一个文件，汇总所有词汇 |
| **事件胶囊** | `capsules/CAP_*.json` | 任务的目的/方法/结果/影响 | 每个事件独立文件，数量不固定 |

**关键原则：**
- `capsules/` 目录：**每个事件独立文件**，不按天合并
- 今天10个事件 → 10个文件；明天100个事件 → 100个文件
- 索引文件只是引用，便于按天检索，不改变独立存储结构
- 索引文件只是引用，便于按天检索，不改变独立存储结构