#!/usr/bin/env python3
"""
工具胶囊系统 (Tool Capsule)
记录：情景 → 工具 → 工作流
"""

import json
import os
import sys
from datetime import datetime, timedelta
from typing import Dict, List, Optional

class ToolCapsule:
    """工具胶囊管理器"""
    
    def __init__(self, memory_dir: str = "memory"):
        self.memory_dir = memory_dir
        self.tool_dir = os.path.join(memory_dir, "tool_capsules")
        self._ensure_dirs()
    
    def _ensure_dirs(self):
        """确保目录存在"""
        os.makedirs(self.tool_dir, exist_ok=True)
    
    def create_capsule(self, date: str, tool_data: Dict) -> str:
        """
        创建工具胶囊
        
        tool_data格式:
        {
            "title": "工具使用场景",
            "trigger": {
                "scenario": "什么情景下触发",
                "keywords": ["关键词1", "关键词2"],
                "conditions": ["条件1", "条件2"]
            },
            "tools": [
                {
                    "name": "工具名称",
                    "type": "类型",
                    "purpose": "用途",
                    "params": {"参数": "值"}
                }
            ],
            "workflow": [
                {
                    "step": 1,
                    "action": "步骤描述",
                    "tool": "使用的工具",
                    "input": "输入",
                    "output": "输出",
                    "notes": "备注"
                }
            ],
            "result": "success/failure",
            "result_detail": "结果详情",
            "efficiency": "效率评估",
            "improvements": ["改进点1", "改进点2"],
            "keywords": ["标签"],
            "related_events": ["相关事件胶囊ID"]
        }
        """
        capsule_id = tool_data.get('capsule_id') or self._generate_id(tool_data['title'])
        
        capsule = {
            "capsule_id": capsule_id,
            "type": "tool",
            "created_date": date,
            "title": tool_data.get('title', '未命名工具流'),
            "trigger": tool_data.get('trigger', {}),
            "tools": tool_data.get('tools', []),
            "workflow": tool_data.get('workflow', []),
            "result": tool_data.get('result', 'unknown'),
            "result_detail": tool_data.get('result_detail', ''),
            "efficiency": tool_data.get('efficiency', ''),
            "improvements": tool_data.get('improvements', []),
            "keywords": tool_data.get('keywords', []),
            "related_events": tool_data.get('related_events', []),
            "timestamp": tool_data.get('timestamp', datetime.now().isoformat()),
            "review_schedule": tool_data.get('review_schedule', [1, 2, 3, 7]),
            "reviews_completed": [],
            "usage_count": 1,
            "status": "active"
        }
        
        # 保存胶囊
        capsule_file = os.path.join(self.tool_dir, f"{capsule_id}.json")
        with open(capsule_file, 'w', encoding='utf-8') as f:
            json.dump(capsule, f, ensure_ascii=False, indent=2)
        
        # 更新每日索引
        self._update_daily_index(date, capsule)
        
        # 生成Markdown
        self._generate_capsule_md(capsule)
        
        return capsule_id
    
    def _generate_id(self, title: str) -> str:
        """生成唯一ID"""
        timestamp = datetime.now().strftime("%Y%m%d%H%M%S")
        hash_part = str(hash(title))[-6:]
        return f"TOOL_{timestamp}_{hash_part}"
    
    def _update_daily_index(self, date: str, capsule: Dict):
        """更新每日索引"""
        index_file = os.path.join(self.memory_dir, f"tool_capsule_index_{date}.json")
        
        index = []
        if os.path.exists(index_file):
            with open(index_file, 'r', encoding='utf-8') as f:
                index = json.load(f)
        
        index.append({
            "capsule_id": capsule['capsule_id'],
            "title": capsule['title'],
            "trigger_scenario": capsule.get('trigger', {}).get('scenario', ''),
            "tools_count": len(capsule['tools']),
            "result": capsule['result'],
            "keywords": capsule['keywords'],
            "created_time": capsule['timestamp']
        })
        
        with open(index_file, 'w', encoding='utf-8') as f:
            json.dump(index, f, ensure_ascii=False, indent=2)
    
    def _generate_capsule_md(self, capsule: Dict):
        """生成Markdown文档"""
        md_file = os.path.join(self.tool_dir, f"{capsule['capsule_id']}.md")
        
        result_icon = {"success": "✅", "failure": "❌", "partial": "⚠️", "unknown": "❓"}.get(capsule['result'], "❓")
        
        md_content = f"""# 🔧 工具胶囊: {capsule['title']}

**胶囊ID**: `{capsule['capsule_id']}`  
**类型**: 工具/工作流  
**创建日期**: {capsule['created_date']}  
**状态**: {result_icon} {capsule['result'].upper()}  
**使用次数**: {capsule['usage_count']}

---

## 🎯 触发情景 (Trigger)

**场景**: {capsule.get('trigger', {}).get('scenario', 'N/A')}

**关键词**: {', '.join(capsule.get('trigger', {}).get('keywords', [])) if capsule.get('trigger', {}).get('keywords') else '无'}

**触发条件**:
"""
        
        for condition in capsule.get('trigger', {}).get('conditions', []):
            md_content += f"- {condition}\n"
        
        md_content += f"""
---

## 🛠️ 调用的工具

| 工具 | 类型 | 用途 | 参数 |
|------|------|------|------|
"""
        
        for tool in capsule.get('tools', []):
            params = ', '.join([f"{k}={v}" for k, v in tool.get('params', {}).items()]) if tool.get('params') else '无'
            md_content += f"| {tool.get('name', 'N/A')} | {tool.get('type', 'N/A')} | {tool.get('purpose', 'N/A')} | {params} |\n"
        
        md_content += f"""
---

## 📋 工作流 (Workflow)

"""
        
        for step in capsule.get('workflow', []):
            md_content += f"""### 步骤 {step.get('step', '?')}: {step.get('action', '未命名')}

- **使用工具**: {step.get('tool', 'N/A')}
- **输入**: {step.get('input', 'N/A')}
- **输出**: {step.get('output', 'N/A')}
- **备注**: {step.get('notes', '无')}

"""
        
        md_content += f"""---

## 🏁 执行结果

**状态**: {result_icon} {capsule['result']}

{capsule.get('result_detail', '')}

### 效率评估
{capsule.get('efficiency', '未评估')}

### 改进点
"""
        
        for improvement in capsule.get('improvements', []):
            md_content += f"- {improvement}\n"
        
        if not capsule.get('improvements'):
            md_content += "- 暂无改进点\n"
        
        md_content += f"""
---

## 🏷️ 元数据

**关键词**: {', '.join(capsule['keywords']) if capsule['keywords'] else '无'}

**相关事件**:
"""
        
        for event_id in capsule.get('related_events', []):
            md_content += f"- `{event_id}`\n"
        
        if not capsule.get('related_events'):
            md_content += "- 无\n"
        
        md_content += f"""
**回顾计划**: {', '.join([f'{d}天后' for d in capsule['review_schedule']])}

**已完成回顾**: {', '.join([f'{r}天后' for r in capsule['reviews_completed']]) if capsule['reviews_completed'] else '无'}

---

*工具胶囊生成于 {capsule['timestamp']}*
"""
        
        with open(md_file, 'w', encoding='utf-8') as f:
            f.write(md_content)
    
    def increment_usage(self, capsule_id: str):
        """增加使用次数"""
        capsule_file = os.path.join(self.tool_dir, f"{capsule_id}.json")
        if os.path.exists(capsule_file):
            with open(capsule_file, 'r', encoding='utf-8') as f:
                capsule = json.load(f)
            
            capsule['usage_count'] = capsule.get('usage_count', 0) + 1
            capsule['last_used'] = datetime.now().isoformat()
            
            with open(capsule_file, 'w', encoding='utf-8') as f:
                json.dump(capsule, f, ensure_ascii=False, indent=2)
            
            self._generate_capsule_md(capsule)
            return True
        return False
    
    def search_by_trigger(self, scenario: str) -> List[Dict]:
        """按触发情景搜索"""
        results = []
        
        for filename in os.listdir(self.tool_dir):
            if filename.endswith('.json'):
                filepath = os.path.join(self.tool_dir, filename)
                with open(filepath, 'r', encoding='utf-8') as f:
                    capsule = json.load(f)
                
                trigger = capsule.get('trigger', {})
                search_text = ' '.join([
                    trigger.get('scenario', ''),
                    ' '.join(trigger.get('keywords', [])),
                    ' '.join(trigger.get('conditions', []))
                ]).lower()
                
                if scenario.lower() in search_text:
                    results.append({
                        "capsule_id": capsule['capsule_id'],
                        "title": capsule['title'],
                        "scenario": trigger.get('scenario', ''),
                        "tools": [t['name'] for t in capsule.get('tools', [])],
                        "usage_count": capsule.get('usage_count', 0),
                        "result": capsule['result']
                    })
        
        return sorted(results, key=lambda x: x['usage_count'], reverse=True)
    
    def get_workflow_template(self, capsule_id: str) -> Optional[Dict]:
        """获取工作流模板用于复用"""
        capsule_file = os.path.join(self.tool_dir, f"{capsule_id}.json")
        if os.path.exists(capsule_file):
            with open(capsule_file, 'r', encoding='utf-8') as f:
                capsule = json.load(f)
            
            return {
                "title": capsule['title'],
                "trigger": capsule['trigger'],
                "tools": capsule['tools'],
                "workflow": capsule['workflow']
            }
        return None