# 今天（2026-03-15）的对话记忆整理脚本
# 将今天的对话导入对话记忆系统

import json
import os
import sys
sys.path.insert(0, '/root/.openclaw/workspace/skills/conversation-memory')
from scripts.conversation_memory import ConversationMemory

# 初始化记忆系统
memory = ConversationMemory('/root/.openclaw/workspace/skills/conversation-memory/memory')

# 今天的日期
TODAY = "2026-03-15"

print("🧠 开始整理今日对话记忆...")
print("=" * 50)

# 1. 提取今天的关键词
print("\n📌 步骤1: 提取关键词...")
dialogue_text = """
早上好。我需要你现在写一个skill 这个skill是，就是记录一天被提及的单词或者是密码，
提及的最多的是什么？然后进行，比方说被提及三次以上的，你专门用一个 memory 记一下，
就是叫 memory然后第二天，你主动去检索被提及的这些词，具体是指的是什么。
然后，第二天被提及的同样多的词，就是第二天提及第一天提及词，你记到第二天，
然后再把再把第二天，三次以上的词记在这。就是相当于是一个 memory 日志一样。
这样就可以帮助你恢复之前你的记忆的短缺，就不能回想起来昨昨天发生了什么。
然后具体做了什么，什么东西是重要的？

然后这里还有就是提及的次数越多，肯定它越重要，对不对？所以给它进行一个排序
而且你的记忆里应该是所有的记忆应该都有标注位置吧，就是每次对话它有一个位置，
对不对？你可以把这个重要的提及的词，它的位置在哪里记下来，然后这样解锁的时候会非常容易解锁

就是在第二天的早上，你通过这个记忆重要的词去回忆一下昨天发生了什么。就是，
然后第二天早上我跟你对话的时候你就可以很明确的知道昨天具体是做了什么

而且这样就避免了一天全忘掉的东西，而且很重要的事情是不用回顾所有的历史记忆

你可以按照这种方式去搜索你所有的记忆，然后整理你的对话高频词，
还有你的每2天的，每三天的对话高频词，还是每周的高频词

然后我之前提到过的一点也很重要，就是你每做一件事情，它都有目的，对吧？
我，比方说我让你做一件事情，然后经过是，你是怎么做的，你可以检索，简单的把这件事情是做的过程，
用的方法，主要是用的方法，过程简单记录，主要用什么方法解决的？然后结果怎么样？
结果是成功还是失败，都要把它记录。然后成功之后对你之后会有什么影响？
然后这个相当于做成一个类似于一个胶囊。 每次，每天你都要总结这样的当天所有的这种事件。
然后也放入这个skill里边，每天都总结，还是按照我们那种时间点，一，2，3，7天这样。
把这个都放进去，放进去之后，你可以更快地检索，可以检索里边的关键词

对了，时间胶囊是按照事件来的，不是按照天来的。就是今天，比方说处理了10件事情，
就是今天产生了10个胶囊。然后明天可能产生100个胶囊。这个每天的产出不一样，
但是这个胶囊要保存起来

对，这个可以存储为事件胶囊，而不要时间胶囊。然后我们之前刚刚写的另外一个，
可以叫做关键词胶囊。这样加以区分

对，统一一下，然后要产生自己的一个记忆库
我觉得还是保持独立，这样的话如果需要提取的话也比较简单
就用这种方法把你所有的记忆，所有的对话进行整理
这个记忆库是独立于其他的记忆库吗？
我觉得还是保持独立，这样的话如果需要提取的话也比较简单
就用这种方法把你所有的记忆，所有的对话进行整理
"""

keywords = memory.extract_keywords(TODAY, dialogue_text, "feishu_chat", 1)
print(f"✅ 提取了 {len(keywords)} 个高频关键词")
for kw in keywords[:5]:
    print(f"  - {kw['word']} ({kw['type']})")

# 2. 创建今天的主要事件胶囊
print("\n💊 步骤2: 创建事件胶囊...")

event_data = {
    "title": "创建对话记忆系统 (Conversation Memory)",
    "purpose": "解决跨天记忆丢失问题，建立主动回忆机制；同时建立任务复盘系统，沉淀经验知识",
    "method": "设计关键词胶囊系统（自动提取+频次排序+位置追踪+次日追问）+ 事件胶囊系统（目的/方法/结果/影响 + 1/2/3/7天回顾）",
    "process": """1. 理解需求：关键词追踪（频次+位置+次日追问）+ 任务复盘（目的→方法→结果→影响）
2. 设计两种胶囊：
   - 关键词胶囊：自动提取对话高频词，按频次排序，记录精确位置
   - 事件胶囊：每个任务独立存储，包含完整决策链条
3. 实现核心脚本：
   - keyword_tracker.py：关键词提取、频次统计、位置追踪
   - task_retrospective.py：事件胶囊创建、回顾提醒、经验搜索
4. 统一入口：conversation_memory.py 整合两种胶囊
5. 设置独立记忆库：memory/ 目录下 keywords/ + capsules/ + retrospectives/
6. 创建启动脚本：daily_start.sh 每天早上自动回顾""",
    "result": "success",
    "result_detail": "完成对话记忆系统全套功能，包含：关键词胶囊（自动提取+次日追问）、事件胶囊（1/2/3/7天回顾）、统一日报、独立记忆库",
    "impact": """1. 记忆连续性：次日早上通过高频词快速回忆昨天做了什么
2. 经验沉淀：每个任务都有完整记录，可按1/2/3/7天复盘
3. 知识可检索：支持关键词搜索历史任务和方法
4. 独立可移植：记忆库完全独立，可备份迁移
5. 后续所有对话都将通过此系统整理""",
    "keywords": ["对话记忆", "关键词胶囊", "事件胶囊", "任务复盘", "记忆锚点", "独立记忆库"],
    "related_files": [
        "skills/conversation-memory/SKILL.md",
        "skills/conversation-memory/scripts/keyword_tracker.py",
        "skills/conversation-memory/scripts/task_retrospective.py",
        "skills/conversation-memory/scripts/conversation_memory.py",
        "skills/conversation-memory/scripts/daily_start.sh"
    ]
}

capsule_id = memory.create_event_capsule(TODAY, event_data)
print(f"✅ 创建事件胶囊: {capsule_id}")

# 3. 生成今日日报
print("\n📊 步骤3: 生成统一日报...")
report = memory.generate_daily_report(TODAY)
print(f"✅ 日报已生成")

print("\n" + "=" * 50)
print("🎉 今日对话记忆整理完成!")
print("\n记忆库位置:")
print(f"  - 关键词: memory/keywords/keywords_{TODAY}.json")
print(f"  - 事件胶囊: memory/capsules/{capsule_id}.json")
print(f"  - 日报: memory/reports/daily_report_{TODAY}.md")