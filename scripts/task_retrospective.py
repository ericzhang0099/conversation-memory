#!/usr/bin/env python3
"""
任务复盘与经验知识库系统 (Task Retrospective System)
记录每个任务的：目的 → 方法 → 结果 → 影响
形成时间胶囊，按1/2/3/7天间隔回顾
"""

import json
import os
import sys
from datetime import datetime, timedelta
from typing import Dict, List, Optional

class TaskRetrospective:
    """任务复盘记录器"""
    
    def __init__(self, memory_dir: str = "memory"):
        self.memory_dir = memory_dir
        self.capsule_dir = os.path.join(memory_dir, "capsules")
        self._ensure_dirs()
    
    def _ensure_dirs(self):
        """确保目录存在"""
        os.makedirs(self.memory_dir, exist_ok=True)
        os.makedirs(self.capsule_dir, exist_ok=True)
    
    def create_capsule(self, date: str, task_data: Dict) -> str:
        """
        创建任务时间胶囊
        
        task_data格式:
        {
            "task_id": "唯一ID",
            "title": "任务标题",
            "purpose": "目的：为什么要做这件事",
            "method": "方法：主要用什么方法解决",
            "process": "过程：简单记录执行过程",
            "result": "结果：success/failure/partial",
            "result_detail": "结果详情",
            "impact": "影响：成功/失败后的影响",
            "keywords": ["关键词1", "关键词2"],
            "related_files": ["文件路径1", "文件路径2"],
            "timestamp": "创建时间",
            "review_schedule": [1, 2, 3, 7]  # 回顾间隔天数
        }
        """
        capsule_id = task_data.get('task_id') or self._generate_id(task_data['title'])
        
        capsule = {
            "capsule_id": capsule_id,
            "created_date": date,
            "title": task_data.get('title', '未命名任务'),
            "purpose": task_data.get('purpose', ''),
            "method": task_data.get('method', ''),
            "process": task_data.get('process', ''),
            "result": task_data.get('result', 'unknown'),  # success/failure/partial
            "result_detail": task_data.get('result_detail', ''),
            "impact": task_data.get('impact', ''),
            "keywords": task_data.get('keywords', []),
            "related_files": task_data.get('related_files', []),
            "timestamp": task_data.get('timestamp', datetime.now().isoformat()),
            "review_schedule": task_data.get('review_schedule', [1, 2, 3, 7]),
            "reviews_completed": [],
            "status": "active"
        }
        
        # 保存胶囊
        capsule_file = os.path.join(self.capsule_dir, f"{capsule_id}.json")
        with open(capsule_file, 'w', encoding='utf-8') as f:
            json.dump(capsule, f, ensure_ascii=False, indent=2)
        
        # 更新每日索引
        self._update_daily_index(date, capsule)
        
        # 生成胶囊Markdown报告
        self._generate_capsule_md(capsule)
        
        return capsule_id
    
    def _generate_id(self, title: str) -> str:
        """生成唯一ID"""
        timestamp = datetime.now().strftime("%Y%m%d%H%M%S")
        hash_part = str(hash(title))[-6:]
        return f"CAP_{timestamp}_{hash_part}"
    
    def _update_daily_index(self, date: str, capsule: Dict):
        """更新每日索引"""
        index_file = os.path.join(self.memory_dir, f"capsule_index_{date}.json")
        
        index = []
        if os.path.exists(index_file):
            with open(index_file, 'r', encoding='utf-8') as f:
                index = json.load(f)
        
        index.append({
            "capsule_id": capsule['capsule_id'],
            "title": capsule['title'],
            "result": capsule['result'],
            "keywords": capsule['keywords'],
            "created_time": capsule['timestamp']
        })
        
        with open(index_file, 'w', encoding='utf-8') as f:
            json.dump(index, f, ensure_ascii=False, indent=2)
    
    def _generate_capsule_md(self, capsule: Dict):
        """生成胶囊Markdown文档"""
        md_file = os.path.join(self.capsule_dir, f"{capsule['capsule_id']}.md")
        
        result_icon = {
            "success": "✅",
            "failure": "❌", 
            "partial": "⚠️",
            "unknown": "❓"
        }.get(capsule['result'], "❓")
        
        md_content = f"""# 💊 时间胶囊: {capsule['title']}

**胶囊ID**: `{capsule['capsule_id']}`  
**创建日期**: {capsule['created_date']}  
**状态**: {result_icon} {capsule['result'].upper()}

---

## 🎯 目的 (Purpose)

{capsule['purpose']}

## 🔧 方法 (Method)

{capsule['method']}

## 📝 过程 (Process)

{capsule['process']}

## 🏁 结果 (Result)

**状态**: {result_icon} {capsule['result']}

{capsule['result_detail']}

## 🌊 影响 (Impact)

{capsule['impact']}

---

## 🏷️ 元数据

**关键词**: {', '.join(capsule['keywords']) if capsule['keywords'] else '无'}

**相关文件**:
"""
        
        for f in capsule.get('related_files', []):
            md_content += f"- `{f}`\n"
        
        md_content += f"""
**回顾计划**: {', '.join([f'{d}天后' for d in capsule['review_schedule']])}

**已完成回顾**: {', '.join([f'{r}天后' for r in capsule['reviews_completed']]) if capsule['reviews_completed'] else '无'}

---

*时间胶囊生成于 {capsule['timestamp']}*
"""
        
        with open(md_file, 'w', encoding='utf-8') as f:
            f.write(md_content)
    
    def daily_summary(self, date: str) -> str:
        """生成每日任务总结"""
        index_file = os.path.join(self.memory_dir, f"capsule_index_{date}.json")
        
        if not os.path.exists(index_file):
            return f"# 📋 {date} 任务总结\n\n当天没有记录任务胶囊。"
        
        with open(index_file, 'r', encoding='utf-8') as f:
            capsules = json.load(f)
        
        # 统计
        success_count = sum(1 for c in capsules if c['result'] == 'success')
        failure_count = sum(1 for c in capsules if c['result'] == 'failure')
        partial_count = sum(1 for c in capsules if c['result'] == 'partial')
        
        summary = f"""# 📋 {date} 任务总结

## 统计概览

| 指标 | 数值 |
|------|------|
| 总任务数 | {len(capsules)} |
| ✅ 成功 | {success_count} |
| ❌ 失败 | {failure_count} |
| ⚠️ 部分完成 | {partial_count} |

## 任务清单

| # | 任务 | 结果 | 关键词 |
|---|------|------|--------|
"""
        
        for i, cap in enumerate(capsules, 1):
            icon = {"success": "✅", "failure": "❌", "partial": "⚠️"}.get(cap['result'], "❓")
            keywords = ', '.join(cap['keywords'][:3]) if cap['keywords'] else '-'
            summary += f"| {i} | {cap['title']} | {icon} | {keywords} |\n"
        
        # 收集所有关键词
        all_keywords = []
        for cap in capsules:
            all_keywords.extend(cap.get('keywords', []))
        
        if all_keywords:
            from collections import Counter
            keyword_counts = Counter(all_keywords)
            summary += f"\n## 🔑 今日关键词云\n\n"
            for kw, count in keyword_counts.most_common(10):
                summary += f"- **{kw}**: {count}次\n"
        
        # 保存总结
        summary_file = os.path.join(self.memory_dir, f"daily_retrospective_{date}.md")
        with open(summary_file, 'w', encoding='utf-8') as f:
            f.write(summary)
        
        return summary
    
    def get_review_list(self, date: str) -> List[Dict]:
        """
        获取指定日期需要回顾的胶囊列表
        按1/2/3/7天间隔计算
        """
        review_list = []
        
        # 计算需要回顾的日期
        current = datetime.strptime(date, "%Y-%m-%d")
        review_dates = []
        for days in [1, 2, 3, 7]:
            review_date = (current - timedelta(days=days)).strftime("%Y-%m-%d")
            review_dates.append((days, review_date))
        
        # 检查每个日期的胶囊
        for days_ago, review_date in review_dates:
            index_file = os.path.join(self.memory_dir, f"capsule_index_{review_date}.json")
            if os.path.exists(index_file):
                with open(index_file, 'r', encoding='utf-8') as f:
                    capsules = json.load(f)
                
                for cap in capsules:
                    # 检查是否需要回顾
                    if days_ago in cap.get('review_schedule', [1, 2, 3, 7]):
                        if days_ago not in cap.get('reviews_completed', []):
                            review_list.append({
                                "capsule_id": cap['capsule_id'],
                                "title": cap['title'],
                                "created_date": review_date,
                                "days_ago": days_ago,
                                "result": cap['result'],
                                "keywords": cap['keywords']
                            })
        
        return review_list
    
    def generate_review_report(self, date: str) -> str:
        """生成回顾报告"""
        review_list = self.get_review_list(date)
        
        if not review_list:
            return f"# 🔄 {date} 回顾提醒\n\n今天没有需要回顾的任务胶囊。"
        
        report = f"""# 🔄 {date} 回顾提醒

> 基于1/2/3/7天间隔回顾法则

今天共有 **{len(review_list)}** 个任务胶囊需要回顾：

## 回顾清单

"""
        
        # 按时间分组
        by_days = {1: [], 2: [], 3: [], 7: []}
        for item in review_list:
            by_days[item['days_ago']].append(item)
        
        for days, items in by_days.items():
            if items:
                report += f"### {'🔴' if days == 1 else '🟠' if days == 2 else '🟡' if days == 3 else '🟢'} {days}天前 ({len(items)}个)\n\n"
                for item in items:
                    icon = {"success": "✅", "failure": "❌", "partial": "⚠️"}.get(item['result'], "❓")
                    report += f"- {icon} **{item['title']}**\n"
                    report += f"  - 创建: {item['created_date']} | 关键词: {', '.join(item['keywords'][:3]) if item['keywords'] else '无'}\n"
                    report += f"  - 胶囊ID: `{item['capsule_id']}`\n\n"
        
        report += """## 💡 回顾建议

对每个胶囊思考：
1. **当时的决定是否正确？**
2. **方法是否有效，可以复用？**
3. **结果与预期有何差异？**
4. **现在的做法会有什么不同？**

---

*回顾完成后，标记为已回顾以更新状态*
"""
        
        # 保存报告
        report_file = os.path.join(self.memory_dir, f"review_reminder_{date}.md")
        with open(report_file, 'w', encoding='utf-8') as f:
            f.write(report)
        
        return report
    
    def mark_reviewed(self, capsule_id: str, days: int):
        """标记胶囊已完成指定天数的回顾"""
        capsule_file = os.path.join(self.capsule_dir, f"{capsule_id}.json")
        
        if os.path.exists(capsule_file):
            with open(capsule_file, 'r', encoding='utf-8') as f:
                capsule = json.load(f)
            
            if 'reviews_completed' not in capsule:
                capsule['reviews_completed'] = []
            
            if days not in capsule['reviews_completed']:
                capsule['reviews_completed'].append(days)
                capsule['reviews_completed'].sort()
            
            with open(capsule_file, 'w', encoding='utf-8') as f:
                json.dump(capsule, f, ensure_ascii=False, indent=2)
            
            # 更新Markdown
            self._generate_capsule_md(capsule)
            
            return True
        return False
    
    def search_capsules(self, keyword: str) -> List[Dict]:
        """搜索胶囊"""
        results = []
        
        for filename in os.listdir(self.capsule_dir):
            if filename.endswith('.json'):
                filepath = os.path.join(self.capsule_dir, filename)
                with open(filepath, 'r', encoding='utf-8') as f:
                    capsule = json.load(f)
                
                # 搜索关键词
                search_text = ' '.join([
                    capsule.get('title', ''),
                    capsule.get('purpose', ''),
                    capsule.get('method', ''),
                    capsule.get('process', ''),
                    capsule.get('result_detail', ''),
                    capsule.get('impact', ''),
                    ' '.join(capsule.get('keywords', []))
                ]).lower()
                
                if keyword.lower() in search_text:
                    results.append({
                        "capsule_id": capsule['capsule_id'],
                        "title": capsule['title'],
                        "created_date": capsule['created_date'],
                        "result": capsule['result'],
                        "keywords": capsule['keywords'],
                        "purpose_preview": capsule.get('purpose', '')[:100] + "..." if len(capsule.get('purpose', '')) > 100 else capsule.get('purpose', '')
                    })
        
        return sorted(results, key=lambda x: x['created_date'], reverse=True)


def main():
    """命令行入口"""
    retro = TaskRetrospective()
    
    if len(sys.argv) < 2:
        print("用法: python3 task_retrospective.py [create|summary|review|mark|search]")
        sys.exit(1)
    
    command = sys.argv[1]
    
    if command == "create":
        # 创建胶囊
        if len(sys.argv) >= 4:
            date = sys.argv[2]
            json_data = sys.argv[3]
            task_data = json.loads(json_data)
            capsule_id = retro.create_capsule(date, task_data)
            print(f"已创建时间胶囊: {capsule_id}")
        else:
            print("用法: create <date> '<json_data>'")
    
    elif command == "summary" and len(sys.argv) >= 3:
        date = sys.argv[2]
        summary = retro.daily_summary(date)
        print(summary)
    
    elif command == "review" and len(sys.argv) >= 3:
        date = sys.argv[2]
        report = retro.generate_review_report(date)
        print(report)
    
    elif command == "mark" and len(sys.argv) >= 4:
        capsule_id = sys.argv[2]
        days = int(sys.argv[3])
        if retro.mark_reviewed(capsule_id, days):
            print(f"已标记胶囊 {capsule_id} 完成 {days} 天回顾")
        else:
            print(f"胶囊 {capsule_id} 未找到")
    
    elif command == "search" and len(sys.argv) >= 3:
        keyword = sys.argv[2]
        results = retro.search_capsules(keyword)
        print(json.dumps(results, ensure_ascii=False, indent=2))
    
    else:
        print("未知命令或参数不足")
        print("命令:")
        print("  create <date> '<json>'  - 创建时间胶囊")
        print("  summary <date>           - 生成每日总结")
        print("  review <date>            - 生成回顾报告")
        print("  mark <capsule_id> <days> - 标记已回顾")
        print("  search <keyword>        - 搜索胶囊")


if __name__ == "__main__":
    main()