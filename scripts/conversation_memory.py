#!/usr/bin/env python3
"""
对话记忆系统 - 统一入口
整合关键词胶囊和事件胶囊
"""

import json
import os
import sys
import argparse
from datetime import datetime, timedelta
from typing import Dict, List, Optional

# 导入子系统
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))
from scripts.keyword_tracker import KeywordTracker
from scripts.task_retrospective import TaskRetrospective
from scripts.tool_capsule import ToolCapsule

class ConversationMemory:
    """
    对话记忆系统 - 统一入口
    
    包含三种胶囊：
    1. 关键词胶囊 (Keyword Capsule) - 自动提取对话高频词
    2. 事件胶囊 (Event Capsule) - 记录任务的目的/方法/结果/影响
    3. 工具胶囊 (Tool Capsule) - 记录情景→工具→工作流
    """
    
    def __init__(self, memory_dir: str = "memory"):
        self.memory_dir = memory_dir
        self.keyword_system = KeywordTracker(memory_dir)
        self.event_system = TaskRetrospective(memory_dir)
        self.tool_system = ToolCapsule(memory_dir)
        self._ensure_structure()
    
    def _ensure_structure(self):
        """确保记忆库目录结构完整"""
        dirs = [
            self.memory_dir,
            os.path.join(self.memory_dir, "capsules"),
            os.path.join(self.memory_dir, "keywords"),
            os.path.join(self.memory_dir, "retrospectives"),
            os.path.join(self.memory_dir, "chains"),
            os.path.join(self.memory_dir, "tool_capsules")
        ]
        for d in dirs:
            os.makedirs(d, exist_ok=True)
    
    # ============ 关键词胶囊接口 ============
    
    def extract_keywords(self, date: str, text: str, file_path: str = None, line_offset: int = 0) -> List[Dict]:
        """从对话中提取关键词"""
        return self.keyword_system.update_keywords(date, text, file_path, line_offset)
    
    def daily_keyword_summary(self, date: str, top_n: int = 10) -> str:
        """生成每日关键词总结"""
        return self.keyword_system.generate_summary(date, top_n)
    
    def recall_yesterday(self, yesterday: str, today: str) -> str:
        """快速回忆昨天"""
        return self.keyword_system.generate_quick_recall(yesterday, today)
    
    def compare_keyword_period(self, start_date: str, end_date: str, period_name: str = None) -> Dict:
        """对比时间段关键词"""
        return self.keyword_system.analyze_period(start_date, end_date, period_name)
    
    def clarify_keyword(self, date: str, word: str, clarification: str):
        """澄清关键词含义"""
        self.keyword_system.clarify_word(date, word, clarification)
    
    # ============ 事件胶囊接口 ============
    
    def create_event_capsule(self, date: str, task_data: Dict) -> str:
        """创建事件胶囊"""
        return self.event_system.create_capsule(date, task_data)
    
    def daily_event_summary(self, date: str) -> str:
        """生成每日事件总结"""
        return self.event_system.daily_summary(date)
    
    def generate_review_reminder(self, date: str) -> str:
        """生成回顾提醒（1/2/3/7天）"""
        return self.event_system.generate_review_report(date)
    
    def mark_event_reviewed(self, capsule_id: str, days: int):
        """标记事件已回顾"""
        self.event_system.mark_reviewed(capsule_id, days)
    
    def search_events(self, keyword: str) -> List[Dict]:
        """搜索事件胶囊"""
        return self.event_system.search_capsules(keyword)
    
    # ============ 统一日报接口 ============
    
    def generate_daily_report(self, date: str) -> str:
        """
        生成统一日报（关键词+事件）
        """
        # 获取关键词数据
        keyword_data = self.keyword_system.load_daily_data(date)
        
        # 获取事件数据
        event_index_file = os.path.join(self.memory_dir, f"capsule_index_{date}.json")
        events = []
        if os.path.exists(event_index_file):
            with open(event_index_file, 'r', encoding='utf-8') as f:
                events = json.load(f)
        
        # 生成统一报告
        report = f"""# 📊 {date} 对话记忆日报

> 对话记忆系统 - 关键词胶囊 + 事件胶囊

---

## 🔑 关键词胶囊

### 统计概览
- 总词汇数: {keyword_data.get('total_words', 0)}
- 高频词汇(≥3次): {len(keyword_data.get('high_frequency_words', []))}
- 新出现词汇: {len(keyword_data.get('new_words_today', []))}

### Top 5 高频词
"""
        
        sorted_words = sorted(
            keyword_data.get('all_words', {}).items(), 
            key=lambda x: x[1]['count'], 
            reverse=True
        )[:5]
        
        for rank, (word, data) in enumerate(sorted_words, 1):
            status = "✓" if data.get('clarified') else "?"
            report += f"{rank}. **{word}** ({data['count']}次) {status}\n"
        
        # 待澄清列表
        unclear = [w for w in keyword_data.get('high_frequency_words', []) if not w.get('clarified')]
        if unclear:
            report += "\n### ❓ 待澄清（明天追问）\n"
            for word_data in unclear[:3]:
                report += f"- **{word_data.get('word', 'unknown')}**: 提及{word_data['count']}次\n"
        
        report += f"""
---

## 💊 事件胶囊

### 统计概览
- 总事件数: {len(events)}
- ✅ 成功: {sum(1 for e in events if e.get('result') == 'success')}
- ❌ 失败: {sum(1 for e in events if e.get('result') == 'failure')}
- ⚠️ 部分完成: {sum(1 for e in events if e.get('result') == 'partial')}

### 今日事件
"""
        
        for i, event in enumerate(events[:5], 1):
            icon = {"success": "✅", "failure": "❌", "partial": "⚠️"}.get(event.get('result'), "❓")
            report += f"{i}. {icon} **{event.get('title', '未命名')}**\n"
            if event.get('keywords'):
                report += f"   关键词: {', '.join(event['keywords'][:3])}\n"
        
        report += f"""
---

## 🔄 明日提醒

### 关键词回顾
- 追问昨天未澄清的高频词

### 事件回顾（1/2/3/7天法则）
"""
        
        # 检查明天需要回顾的事件
        tomorrow = (datetime.strptime(date, "%Y-%m-%d") + timedelta(days=1)).strftime("%Y-%m-%d")
        review_list = self.event_system.get_review_list(tomorrow)
        if review_list:
            report += f"明天有 **{len(review_list)}** 个事件需要回顾\n"
        else:
            report += "明天没有需要回顾的事件\n"
        
        report += f"""
---

*日报生成时间: {datetime.now().isoformat()}*
*数据来源: 关键词胶囊系统 + 事件胶囊系统*
"""
        
        # 保存日报
        report_file = os.path.join(self.memory_dir, f"daily_report_{date}.md")
        with open(report_file, 'w', encoding='utf-8') as f:
            f.write(report)
        
        return report
    
    # ============ 统一搜索接口 ============
    
    def search_all(self, keyword: str) -> Dict:
        """
        统一搜索（关键词+事件）
        """
        results = {
            "keyword": [],
            "event": [],
            "keyword_count": 0,
            "event_count": 0
        }
        
        # 搜索关键词（遍历所有日期文件）
        for filename in os.listdir(self.memory_dir):
            if filename.startswith("keywords_") and filename.endswith(".json"):
                filepath = os.path.join(self.memory_dir, filename)
                with open(filepath, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    for word, word_data in data.get('all_words', {}).items():
                        if keyword.lower() in word.lower():
                            results["keyword"].append({
                                "word": word,
                                "date": data.get('date'),
                                "count": word_data['count'],
                                "contexts": word_data.get('contexts', [])[:1]
                            })
                            results["keyword_count"] += 1
        
        # 搜索事件
        event_results = self.event_system.search_capsules(keyword)
        results["event"] = event_results
        results["event_count"] = len(event_results)
        
        # 搜索工具胶囊
        tool_results = self.tool_system.search_by_trigger(keyword)
        results["tool"] = tool_results
        results["tool_count"] = len(tool_results)
        
        return results
    
    # ============ 工具胶囊接口 ============
    
    def create_tool_capsule(self, date: str, tool_data: Dict) -> str:
        """创建工具胶囊"""
        return self.tool_system.create_capsule(date, tool_data)
    
    def search_tools(self, scenario: str) -> List[Dict]:
        """按情景搜索工具胶囊"""
        return self.tool_system.search_by_trigger(scenario)
    
    def get_workflow_template(self, capsule_id: str) -> Optional[Dict]:
        """获取工作流模板"""
        return self.tool_system.get_workflow_template(capsule_id)
    
    def increment_tool_usage(self, capsule_id: str):
        """增加工具使用次数"""
        return self.tool_system.increment_usage(capsule_id)


def main():
    """统一命令行入口"""
    parser = argparse.ArgumentParser(
        description='对话记忆系统 - 关键词胶囊 + 事件胶囊 + 工具胶囊',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
示例:
  # 提取关键词
  python conversation_memory.py keyword extract 2026-03-15 "对话内容"
  
  # 创建事件胶囊
  python conversation_memory.py event create 2026-03-15 '{"title":"xxx",...}'
  
  # 创建工具胶囊 ⭐
  python conversation_memory.py tool create 2026-03-15 '{"title":"xxx",...}'
  
  # 生成统一日报
  python conversation_memory.py report daily 2026-03-15
  
  # 统一搜索
  python conversation_memory.py search "Python"
        """
    )
    
    subparsers = parser.add_subparsers(dest='command', help='子命令')
    
    # keyword 子命令
    keyword_parser = subparsers.add_parser('keyword', help='关键词胶囊操作')
    keyword_sub = keyword_parser.add_subparsers(dest='keyword_cmd')
    
    kw_extract = keyword_sub.add_parser('extract', help='提取关键词')
    kw_extract.add_argument('date', help='日期 YYYY-MM-DD')
    kw_extract.add_argument('text', help='对话文本')
    kw_extract.add_argument('--file', help='源文件路径')
    kw_extract.add_argument('--offset', type=int, default=0, help='行号偏移')
    
    kw_summary = keyword_sub.add_parser('summary', help='生成关键词日报')
    kw_summary.add_argument('date', help='日期 YYYY-MM-DD')
    kw_summary.add_argument('--top', type=int, default=10, help='Top N')
    
    kw_recall = keyword_sub.add_parser('recall', help='快速回忆昨天')
    kw_recall.add_argument('yesterday', help='昨天日期')
    kw_recall.add_argument('today', help='今天日期')
    
    kw_period = keyword_sub.add_parser('period', help='时间段分析')
    kw_period.add_argument('start', help='开始日期')
    kw_period.add_argument('end', help='结束日期')
    kw_period.add_argument('--name', help='周期名称')
    
    # event 子命令
    event_parser = subparsers.add_parser('event', help='事件胶囊操作')
    event_sub = event_parser.add_subparsers(dest='event_cmd')
    
    evt_create = event_sub.add_parser('create', help='创建事件胶囊')
    evt_create.add_argument('date', help='日期 YYYY-MM-DD')
    evt_create.add_argument('data', help='事件数据JSON')
    
    evt_summary = event_sub.add_parser('summary', help='生成事件总结')
    evt_summary.add_argument('date', help='日期 YYYY-MM-DD')
    
    evt_review = event_sub.add_parser('review', help='生成回顾提醒')
    evt_review.add_argument('date', help='日期 YYYY-MM-DD')
    
    evt_mark = event_sub.add_parser('mark', help='标记已回顾')
    evt_mark.add_argument('capsule_id', help='胶囊ID')
    evt_mark.add_argument('days', type=int, help='天数')
    
    evt_search = event_sub.add_parser('search', help='搜索事件')
    evt_search.add_argument('keyword', help='关键词')
    
    # tool 子命令 ⭐ 新增
    tool_parser = subparsers.add_parser('tool', help='工具胶囊操作')
    tool_sub = tool_parser.add_subparsers(dest='tool_cmd')
    
    tool_create = tool_sub.add_parser('create', help='创建工具胶囊')
    tool_create.add_argument('date', help='日期 YYYY-MM-DD')
    tool_create.add_argument('data', help='工具数据JSON')
    
    tool_search = tool_sub.add_parser('search', help='搜索工具胶囊')
    tool_search.add_argument('scenario', help='触发情景')
    
    tool_get = tool_sub.add_parser('get', help='获取工作流模板')
    tool_get.add_argument('capsule_id', help='胶囊ID')
    
    tool_inc = tool_sub.add_parser('use', help='增加使用次数')
    tool_inc.add_argument('capsule_id', help='胶囊ID')
    
    # report 子命令
    report_parser = subparsers.add_parser('report', help='生成报告')
    report_sub = report_parser.add_subparsers(dest='report_cmd')
    
    rpt_daily = report_sub.add_parser('daily', help='生成统一日报')
    rpt_daily.add_argument('date', help='日期 YYYY-MM-DD')
    
    # search 子命令
    search_parser = subparsers.add_parser('search', help='统一搜索')
    search_parser.add_argument('keyword', help='搜索关键词')
    
    # init 子命令
    init_parser = subparsers.add_parser('init', help='初始化记忆库')
    
    args = parser.parse_args()
    
    if not args.command:
        parser.print_help()
        sys.exit(1)
    
    memory = ConversationMemory()
    
    # 处理 keyword 命令
    if args.command == 'keyword':
        if args.keyword_cmd == 'extract':
            result = memory.extract_keywords(
                args.date, args.text, args.file, args.offset
            )
            print(json.dumps(result, ensure_ascii=False, indent=2))
        
        elif args.keyword_cmd == 'summary':
            print(memory.daily_keyword_summary(args.date, args.top))
        
        elif args.keyword_cmd == 'recall':
            print(memory.recall_yesterday(args.yesterday, args.today))
        
        elif args.keyword_cmd == 'period':
            result = memory.compare_keyword_period(args.start, args.end, args.name)
            print(json.dumps(result, ensure_ascii=False, indent=2))
    
    # 处理 event 命令
    elif args.command == 'event':
        if args.event_cmd == 'create':
            task_data = json.loads(args.data)
            capsule_id = memory.create_event_capsule(args.date, task_data)
            print(f"已创建事件胶囊: {capsule_id}")
        
        elif args.event_cmd == 'summary':
            print(memory.daily_event_summary(args.date))
        
        elif args.event_cmd == 'review':
            print(memory.generate_review_reminder(args.date))
        
        elif args.event_cmd == 'mark':
            memory.mark_event_reviewed(args.capsule_id, args.days)
            print(f"已标记 {args.capsule_id} 完成 {args.days} 天回顾")
        
        elif args.event_cmd == 'search':
            results = memory.search_events(args.keyword)
            print(json.dumps(results, ensure_ascii=False, indent=2))
    
    # 处理 tool 命令 ⭐ 新增
    elif args.command == 'tool':
        if args.tool_cmd == 'create':
            tool_data = json.loads(args.data)
            capsule_id = memory.create_tool_capsule(args.date, tool_data)
            print(f"已创建工具胶囊: {capsule_id}")
        
        elif args.tool_cmd == 'search':
            results = memory.search_tools(args.scenario)
            print(json.dumps(results, ensure_ascii=False, indent=2))
        
        elif args.tool_cmd == 'get':
            template = memory.get_workflow_template(args.capsule_id)
            if template:
                print(json.dumps(template, ensure_ascii=False, indent=2))
            else:
                print(f"工具胶囊 {args.capsule_id} 未找到")
        
        elif args.tool_cmd == 'use':
            if memory.increment_tool_usage(args.capsule_id):
                print(f"已增加 {args.capsule_id} 的使用次数")
            else:
                print(f"工具胶囊 {args.capsule_id} 未找到")
    
    # 处理 report 命令
    elif args.command == 'report':
        if args.report_cmd == 'daily':
            print(memory.generate_daily_report(args.date))
    
    # 处理 search 命令
    elif args.command == 'search':
        results = memory.search_all(args.keyword)
        print(json.dumps(results, ensure_ascii=False, indent=2))
    
    # 处理 init 命令
    elif args.command == 'init':
        print("✅ 对话记忆库初始化完成")
        print(f"📁 记忆库位置: {os.path.abspath(memory.memory_dir)}")
        print("\n目录结构:")
        for d in ['capsules', 'keywords', 'retrospectives', 'chains', 'tool_capsules']:
            print(f"  - {memory.memory_dir}/{d}/")


if __name__ == "__main__":
    main()