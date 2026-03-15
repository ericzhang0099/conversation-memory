#!/usr/bin/env python3
"""
关键词记忆追踪系统
自动提取、统计对话中的高频词汇，建立记忆锚点
"""

import json
import re
import os
import sys
from datetime import datetime, timedelta
from collections import defaultdict
from typing import Dict, List, Optional, Tuple
import hashlib

class KeywordTracker:
    """关键词追踪器"""
    
    def __init__(self, memory_dir: str = "memory"):
        self.memory_dir = memory_dir
        self._ensure_dirs()
    
    def _ensure_dirs(self):
        """确保目录存在"""
        os.makedirs(self.memory_dir, exist_ok=True)
    
    def _get_date_file(self, date: str) -> str:
        """获取日期对应的文件路径"""
        return os.path.join(self.memory_dir, f"keywords_{date}.json")
    
    def _get_anchor_file(self) -> str:
        """获取记忆锚点文件路径"""
        return os.path.join(self.memory_dir, "keyword_anchors.md")
    
    def _get_chain_file(self) -> str:
        """获取记忆链条文件路径"""
        return os.path.join(self.memory_dir, "keyword_chains.md")
    
    def extract_keywords(self, text: str, min_length: int = 3, file_path: str = None, line_offset: int = 0) -> List[Dict]:
        """
        从文本中提取关键词
        
        提取规则:
        1. 密码类: 字母数字混合，可能包含特殊字符
        2. 专有名词: 连续大写字母开头
        3. 技术术语: 特定模式
        4. 重要词汇: 引号标记或"称为""叫做"等引导
        
        Args:
            text: 要分析的文本
            min_length: 最小词长
            file_path: 源文件路径（用于记录位置）
            line_offset: 行号偏移（用于记录位置）
        """
        keywords = []
        lines = text.split('\n')
        
        # 计算每行的起始位置
        line_starts = [0]
        for line in lines[:-1]:
            line_starts.append(line_starts[-1] + len(line) + 1)
        
        def get_line_column(pos: int) -> Tuple[int, int]:
            """将字符位置转换为行号和列号"""
            for i, start in enumerate(line_starts):
                if pos < start:
                    return (i + line_offset, pos - line_starts[i-1] if i > 0 else pos)
            return (len(lines) + line_offset - 1, pos - line_starts[-1])
        
        # 1. 提取密码/密钥类 (8-32位，字母数字混合)
        password_pattern = r'\b(?=.*[a-zA-Z])(?=.*\d)[a-zA-Z0-9!@#$%^&*]{8,32}\b'
        for match in re.finditer(password_pattern, text):
            line, col = get_line_column(match.start())
            keywords.append({
                "word": match.group(),
                "type": "password",
                "position": match.span(),
                "location": {
                    "file": file_path,
                    "line": line,
                    "column": col,
                    "char_position": match.start()
                },
                "context": self._extract_context(text, match.start())
            })
        
        # 2. 提取CVE/ID类标识符
        id_patterns = [
            r'CVE-\d{4}-\d+',
            r'[A-Z]{2,8}-\d+',
            r'v\d+\.\d+(\.\d+)?',
        ]
        for pattern in id_patterns:
            for match in re.finditer(pattern, text):
                line, col = get_line_column(match.start())
                keywords.append({
                    "word": match.group(),
                    "type": "identifier",
                    "position": match.span(),
                    "location": {
                        "file": file_path,
                        "line": line,
                        "column": col,
                        "char_position": match.start()
                    },
                    "context": self._extract_context(text, match.start())
                })
        
        # 3. 提取专有名词 (连续大写或首字母大写的词组)
        proper_noun_pattern = r'\b[A-Z][a-zA-Z]*(?:\s+[A-Z][a-zA-Z]*)+\b'
        for match in re.finditer(proper_noun_pattern, text):
            word = match.group()
            if len(word) >= min_length:
                line, col = get_line_column(match.start())
                keywords.append({
                    "word": word,
                    "type": "proper_noun",
                    "position": match.span(),
                    "location": {
                        "file": file_path,
                        "line": line,
                        "column": col,
                        "char_position": match.start()
                    },
                    "context": self._extract_context(text, match.start())
                })
        
        # 4. 提取引号标记的词汇
        # 匹配双引号或单引号包围的内容
        quote_pattern_double = r'"([^"]{3,30})"'
        quote_pattern_single = r"'([^']{3,30})'"
        
        for pattern in [quote_pattern_double, quote_pattern_single]:
            for match in re.finditer(pattern, text):
                word = match.group(1)
                if len(word) >= min_length:
                    line, col = get_line_column(match.start())
                    keywords.append({
                        "word": word,
                        "type": "quoted",
                        "position": match.span(),
                        "location": {
                            "file": file_path,
                            "line": line,
                            "column": col,
                            "char_position": match.start()
                        },
                        "context": self._extract_context(text, match.start())
                    })
        
        # 5. 提取"称为""叫做""指的是"后的词汇
        define_pattern = r'(?:称为|叫做|指的是|意思是|代表|指)["\'\']?([^，。；"\'\'\']{3,30})["\'\']?'
        for match in re.finditer(define_pattern, text):
            word = match.group(1).strip()
            if len(word) >= min_length:
                line, col = get_line_column(match.start())
                keywords.append({
                    "word": word,
                    "type": "defined",
                    "position": match.span(),
                    "location": {
                        "file": file_path,
                        "line": line,
                        "column": col,
                        "char_position": match.start()
                    },
                    "context": self._extract_context(text, match.start())
                })
        
        return keywords
    
    def _extract_context(self, text: str, position: int, window: int = 30) -> str:
        """提取词汇周围的上下文"""
        start = max(0, position - window)
        end = min(len(text), position + window)
        return text[start:end].replace('\n', ' ')
    
    def load_daily_data(self, date: str) -> Dict:
        """加载指定日期的数据"""
        file_path = self._get_date_file(date)
        if os.path.exists(file_path):
            with open(file_path, 'r', encoding='utf-8') as f:
                return json.load(f)
        return {
            "date": date,
            "total_words": 0,
            "high_frequency_words": [],
            "all_words": {},
            "new_words_today": [],
            "carried_from_yesterday": []
        }
    
    def save_daily_data(self, date: str, data: Dict):
        """保存指定日期的数据"""
        file_path = self._get_date_file(date)
        with open(file_path, 'w', encoding='utf-8') as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
    
    def update_keywords(self, date: str, text: str, file_path: str = None, line_offset: int = 0) -> List[Dict]:
        """
        更新关键词统计
        
        返回: 新增的高频词列表（达到3次阈值的），按频次排序
        """
        data = self.load_daily_data(date)
        keywords = self.extract_keywords(text, file_path=file_path, line_offset=line_offset)
        
        new_high_freq = []
        current_time = datetime.now().strftime("%H:%M")
        
        for kw in keywords:
            word = kw["word"]
            word_type = kw["type"]
            context = kw["context"]
            location = kw.get("location", {})
            
            if word not in data["all_words"]:
                data["all_words"][word] = {
                    "count": 0,
                    "first_seen": current_time,
                    "last_seen": current_time,
                    "contexts": [],
                    "locations": [],  # 记录所有出现位置
                    "type": word_type,
                    "clarified": False,
                    "clarification": None
                }
                data["new_words_today"].append(word)
            
            word_data = data["all_words"][word]
            word_data["count"] += 1
            word_data["last_seen"] = current_time
            
            # 保存上下文（最多3个）
            if len(word_data["contexts"]) < 3 and context not in word_data["contexts"]:
                word_data["contexts"].append(context)
            
            # 记录位置（最多5个位置）
            if location and len(word_data["locations"]) < 5:
                word_data["locations"].append({
                    **location,
                    "timestamp": current_time
                })
            
            # 检查是否达到高频阈值（3次）
            if word_data["count"] == 3:
                data["high_frequency_words"].append(word_data)
                new_high_freq.append(word_data.copy())
                # 更新记忆锚点
                self._update_anchor(date, word, word_data)
        
        data["total_words"] = len(data["all_words"])
        
        # 按频次排序高频词列表
        data["high_frequency_words"].sort(key=lambda x: x["count"], reverse=True)
        
        self.save_daily_data(date, data)
        
        # 返回的也按频次排序
        return sorted(new_high_freq, key=lambda x: x["count"], reverse=True)
    
    def _update_anchor(self, date: str, word: str, word_data: Dict):
        """更新记忆锚点文件"""
        anchor_file = self._get_anchor_file()
        
        # 构建位置字符串
        locations = word_data.get('locations', [])
        location_str = ""
        if locations:
            loc_strs = []
            for loc in locations[:3]:
                file_name = os.path.basename(loc.get('file', 'unknown')) if loc.get('file') else 'current'
                loc_strs.append(f"`{file_name}:{loc.get('line', '?')}`")
            location_str = "\n- **位置**: " + ", ".join(loc_strs)
        
        anchor_entry = f"""\n### {word} ({word_data['count']}次)
- **日期**: {date}
- **首次提及**: {word_data['first_seen']}
- **最后提及**: {word_data['last_seen']}
- **上下文**: {', '.join(word_data['contexts'][:2])}{location_str}
- **类型**: {word_data['type']}
- **状态**: {'已澄清' if word_data['clarified'] else '待澄清'}
"""
        if word_data['clarified']:
            anchor_entry += f"- **含义**: {word_data['clarification']}\n"
        else:
            anchor_entry += f"- **追问**: \"{word}\'在你当前工作中具体指什么？\"\n"
        
        if os.path.exists(anchor_file):
            with open(anchor_file, 'a', encoding='utf-8') as f:
                f.write(anchor_entry)
        else:
            with open(anchor_file, 'w', encoding='utf-8') as f:
                f.write(f"# 关键词记忆锚点\n\n## {date}\n")
                f.write(anchor_entry)
    
    def generate_summary(self, date: str, top_n: int = 10) -> str:
        """生成日报摘要，按频次排序，显示Top N"""
        data = self.load_daily_data(date)
        
        # 按频次排序所有词汇
        sorted_words = sorted(
            data['all_words'].items(), 
            key=lambda x: x[1]['count'], 
            reverse=True
        )
        
        # 取Top N
        top_words = sorted_words[:top_n]
        
        summary = f"""# 关键词日报 - {date}

## 统计概览
- 总词汇数: {data['total_words']}
- 高频词汇(≥3次): {len(data['high_frequency_words'])}
- 新出现词汇: {len(data['new_words_today'])}

## 关键词排行榜 (Top {top_n})

| 排名 | 关键词 | 频次 | 类型 | 状态 | 位置 |
|------|--------|------|------|------|------|
"""
        
        for rank, (word, word_data) in enumerate(top_words, 1):
            status_icon = "✓" if word_data['clarified'] else "?"
            locations = word_data.get('locations', [])
            location_str = ""
            if locations:
                loc = locations[0]
                file_name = os.path.basename(loc.get('file', 'unknown')) if loc.get('file') else 'current'
                location_str = f"{file_name}:{loc.get('line', '?')}"
            
            summary += f"| {rank} | **{word}** | {word_data['count']} | {word_data['type']} | {status_icon} | {location_str} |\n"
        
        # 高频词汇详情（按频次排序）
        if data['high_frequency_words']:
            summary += f"\n## 高频词汇详情（按重要性排序）\n\n"
            for word_data in sorted(data['high_frequency_words'], 
                                   key=lambda x: x['count'], reverse=True):
                status = "已澄清" if word_data['clarified'] else "🔍 待澄清"
                summary += f"### {word_data.get('word', 'unknown')} (提及{word_data['count']}次) - {status}\n"
                summary += f"- **首次**: {word_data['first_seen']}, **最后**: {word_data['last_seen']}\n"
                summary += f"- **上下文**: {word_data['contexts'][0] if word_data['contexts'] else 'N/A'}\n"
                
                # 显示位置信息
                locations = word_data.get('locations', [])
                if locations:
                    summary += f"- **位置**: \n"
                    for loc in locations[:3]:  # 最多显示3个位置
                        file_name = os.path.basename(loc.get('file', 'unknown')) if loc.get('file') else 'current'
                        summary += f"  - `{file_name}:{loc.get('line', '?')}:{loc.get('column', '?')}`\n"
                
                if word_data['clarified']:
                    summary += f"- **含义**: {word_data['clarification']}\n"
                summary += "\n"
        
        # 待澄清列表（按频次排序）
        unclear = [w for w in data['high_frequency_words'] if not w['clarified']]
        unclear.sort(key=lambda x: x['count'], reverse=True)
        
        if unclear:
            summary += "## 🔔 明日追问清单（按重要性排序）\n\n"
            for rank, word_data in enumerate(unclear[:5], 1):  # Top 5
                summary += f"{rank}. **{word_data.get('word', 'unknown')}** (提及{word_data['count']}次)\n"
                summary += f"   - 追问: \"{word_data.get('word', 'unknown')}在你当前工作中具体指什么？\"\n"
                if word_data.get('locations'):
                    loc = word_data['locations'][0]
                    file_name = os.path.basename(loc.get('file', 'unknown')) if loc.get('file') else 'unknown'
                    summary += f"   - 首次出现位置: `{file_name}:{loc.get('line', '?')}`\n"
                summary += "\n"
        
        # 保存日报
        summary_file = os.path.join(self.memory_dir, f"keyword_daily_summary_{date}.md")
        with open(summary_file, 'w', encoding='utf-8') as f:
            f.write(summary)
        
        return summary
    
    def compare_days(self, date1: str, date2: str) -> Dict:
        """对比两天的关键词数据"""
        data1 = self.load_daily_data(date1)
        data2 = self.load_daily_data(date2)
        
        words1 = set(data1['all_words'].keys())
        words2 = set(data2['all_words'].keys())
        
        # 跨天持续关注的词（两天都高频）
        high1 = {w for w, d in data1['all_words'].items() if d['count'] >= 3}
        high2 = {w for w, d in data2['all_words'].items() if d['count'] >= 3}
        persistent = high1 & high2
        
        # 昨天高频但今天消失
        disappeared = high1 - words2
        
        # 今天新出现的高频词
        new_high = high2 - words1
        
        result = {
            "date1": date1,
            "date2": date2,
            "persistent": list(persistent),
            "disappeared": list(disappeared),
            "new_high": list(new_high),
            "common_words": list(words1 & words2)
        }
        
        # 更新记忆链条
        self._update_chains(result)
        
        return result
    
    def analyze_period(self, start_date: str, end_date: str, period_name: str = None) -> Dict:
        """
        分析指定时间段的关键词汇总
        
        Args:
            start_date: 开始日期 YYYY-MM-DD
            end_date: 结束日期 YYYY-MM-DD
            period_name: 时间段名称（如"2天","3天","本周"）
        
        Returns:
            汇总数据，包含总频次、高频词排行等
        """
        from datetime import datetime, timedelta
        
        # 生成日期列表
        dates = []
        current = datetime.strptime(start_date, "%Y-%m-%d")
        end = datetime.strptime(end_date, "%Y-%m-%d")
        while current <= end:
            dates.append(current.strftime("%Y-%m-%d"))
            current += timedelta(days=1)
        
        # 汇总所有数据
        all_words = {}
        daily_stats = {}
        
        for date in dates:
            data = self.load_daily_data(date)
            daily_stats[date] = {
                "total_words": data['total_words'],
                "high_freq_count": len(data['high_frequency_words'])
            }
            
            for word, word_data in data['all_words'].items():
                if word not in all_words:
                    all_words[word] = {
                        "word": word,
                        "total_count": 0,
                        "days_appeared": 0,
                        "daily_counts": {},
                        "first_seen": word_data['first_seen'],
                        "last_seen": word_data['last_seen'],
                        "type": word_data['type'],
                        "contexts": [],
                        "locations": []
                    }
                
                all_words[word]['total_count'] += word_data['count']
                all_words[word]['days_appeared'] += 1
                all_words[word]['daily_counts'][date] = word_data['count']
                
                # 收集上下文和位置
                for ctx in word_data.get('contexts', []):
                    if ctx not in all_words[word]['contexts'] and len(all_words[word]['contexts']) < 3:
                        all_words[word]['contexts'].append(ctx)
                
                for loc in word_data.get('locations', []):
                    if len(all_words[word]['locations']) < 3:
                        all_words[word]['locations'].append(loc)
        
        # 按总频次排序
        sorted_words = sorted(all_words.values(), key=lambda x: x['total_count'], reverse=True)
        
        # 筛选高频词（整个时间段内总计≥5次，或单日≥3次且出现多天）
        period_high_freq = [
            w for w in sorted_words 
            if w['total_count'] >= 5 or (w['days_appeared'] >= 2 and w['total_count'] >= 6)
        ]
        
        result = {
            "period": period_name or f"{start_date} 至 {end_date}",
            "start_date": start_date,
            "end_date": end_date,
            "total_days": len(dates),
            "total_unique_words": len(all_words),
            "top_words": sorted_words[:20],  # Top 20
            "high_frequency_words": period_high_freq,
            "daily_stats": daily_stats,
            "dates_covered": dates
        }
        
        # 生成时间段报告
        self._generate_period_report(result)
        
        return result
    
    def _generate_period_report(self, result: Dict):
        """生成时间段分析报告"""
        report_file = os.path.join(
            self.memory_dir, 
            f"keyword_period_report_{result['start_date']}_to_{result['end_date']}.md"
        )
        
        report = f"""# 📊 {result['period']} 关键词分析报告

> 时间范围: {result['start_date']} 至 {result['end_date']} ({result['total_days']}天)

## 统计概览

| 指标 | 数值 |
|------|------|
| 总天数 | {result['total_days']} |
| 不同词汇总数 | {result['total_unique_words']} |
| 高频词汇数 | {len(result['high_frequency_words'])} |

## 🔥 关键词总排行榜 (Top 20)

| 排名 | 关键词 | 总频次 | 出现天数 | 日均频次 | 类型 |
|------|--------|--------|----------|----------|------|
"""
        
        for rank, word_data in enumerate(result['top_words'][:20], 1):
            avg_count = word_data['total_count'] / result['total_days']
            report += f"| {rank} | **{word_data['word']}** | {word_data['total_count']} | {word_data['days_appeared']} | {avg_count:.1f} | {word_data['type']} |\n"
        
        # 高频词汇详情
        if result['high_frequency_words']:
            report += f"\n## ⭐ 高频词汇详情（重点追踪）\n\n"
            for word_data in result['high_frequency_words'][:10]:
                report += f"### {word_data['word']} (总计{word_data['total_count']}次，{word_data['days_appeared']}天)\n"
                report += f"- **类型**: {word_data['type']}\n"
                report += f"- **日均**: {word_data['total_count'] / result['total_days']:.1f}次/天\n"
                
                # 每日分布
                daily_dist = word_data['daily_counts']
                if daily_dist:
                    report += f"- **每日分布**: "
                    report += ", ".join([f"{d}({c}次)" for d, c in sorted(daily_dist.items())])
                    report += "\n"
                
                # 位置信息
                if word_data['locations']:
                    report += f"- **关键位置**: \n"
                    for loc in word_data['locations'][:2]:
                        file_name = os.path.basename(loc.get('file', 'unknown')) if loc.get('file') else 'unknown'
                        report += f"  - `{file_name}:{loc.get('line', '?')}`\n"
                
                report += "\n"
        
        # 每日趋势
        report += "## 📈 每日统计趋势\n\n"
        report += "| 日期 | 词汇数 | 高频词数 |\n"
        report += "|------|--------|----------|\n"
        for date in result['dates_covered']:
            stats = result['daily_stats'].get(date, {"total_words": 0, "high_freq_count": 0})
            report += f"| {date} | {stats['total_words']} | {stats['high_freq_count']} |\n"
        
        # 洞察总结
        report += "\n## 💡 关键洞察\n\n"
        
        # 持续关注词（多天高频）
        persistent = [w for w in result['high_frequency_words'] if w['days_appeared'] >= max(2, result['total_days'] // 2)]
        if persistent:
            report += "### 持续关注（多天高频率）\n"
            for w in persistent[:5]:
                report += f"- **{w['word']}**: {w['total_count']}次/{w['days_appeared']}天\n"
            report += "\n"
        
        # 爆发词（单日高频）
        burst = [w for w in result['high_frequency_words'] 
                 if any(c >= 8 for c in w['daily_counts'].values())]
        if burst:
            report += "### 单日爆发（某天集中讨论）\n"
            for w in burst[:5]:
                max_day = max(w['daily_counts'].items(), key=lambda x: x[1])
                report += f"- **{w['word']}**: 在{max_day[0]}集中提及{max_day[1]}次\n"
            report += "\n"
        
        # 建议
        report += "## 📝 后续建议\n\n"
        report += f"1. **重点澄清**: 对高频但未澄清的词汇进行追问\n"
        report += f"2. **趋势观察**: 关注持续多天的关键词，可能是长期重点\n"
        report += f"3. **快速定位**: 使用位置信息快速回顾相关上下文\n"
        
        with open(report_file, 'w', encoding='utf-8') as f:
            f.write(report)
        
        return report
    
    def analyze_2day(self, date: str) -> Dict:
        """分析连续2天的高频词"""
        from datetime import datetime, timedelta
        current = datetime.strptime(date, "%Y-%m-%d")
        prev_day = (current - timedelta(days=1)).strftime("%Y-%m-%d")
        
        return self.analyze_period(prev_day, date, f"2天分析 ({prev_day} - {date})")
    
    def analyze_3day(self, date: str) -> Dict:
        """分析连续3天的高频词"""
        from datetime import datetime, timedelta
        current = datetime.strptime(date, "%Y-%m-%d")
        dates = [(current - timedelta(days=i)).strftime("%Y-%m-%d") for i in range(2, -1, -1)]
        
        return self.analyze_period(dates[0], dates[2], f"3天分析 ({dates[0]} - {dates[2]})")
    
    def analyze_week(self, date: str) -> Dict:
        """分析一周（最近7天）的高频词"""
        from datetime import datetime, timedelta
        current = datetime.strptime(date, "%Y-%m-%d")
        week_start = (current - timedelta(days=6)).strftime("%Y-%m-%d")
        
        return self.analyze_period(week_start, date, f"本周分析 ({week_start} - {date})")
    
    def _update_chains(self, comparison: Dict):
        """更新记忆链条文件"""
        chain_file = self._get_chain_file()
        
        content = f"""\n## {comparison['date1']} → {comparison['date2']}\n\n"""
        
        if comparison['persistent']:
            content += "### 持续关注（两天均高频）\n"
            for word in comparison['persistent']:
                content += f"- **{word}**: 持续焦点\n"
            content += "\n"
        
        if comparison['new_high']:
            content += "### 新焦点（今天新出现）\n"
            for word in comparison['new_high']:
                content += f"- **{word}**: 新增关注点\n"
            content += "\n"
        
        if comparison['disappeared']:
            content += "### 已消退（昨天高频今天消失）\n"
            for word in comparison['disappeared']:
                content += f"- **{word}**: 可能已解决或遗忘\n"
            content += "\n"
        
        if os.path.exists(chain_file):
            with open(chain_file, 'a', encoding='utf-8') as f:
                f.write(content)
        else:
            with open(chain_file, 'w', encoding='utf-8') as f:
                f.write("# 跨天记忆链条\n")
                f.write(content)
    
    def get_yesterday_unclear(self, yesterday_date: str) -> List[Dict]:
        """获取昨天未澄清的高频词，按频次排序"""
        data = self.load_daily_data(yesterday_date)
        unclear = [w for w in data['high_frequency_words'] if not w.get('clarified', False)]
        return sorted(unclear, key=lambda x: x['count'], reverse=True)
    
    def generate_quick_recall(self, yesterday_date: str, today_date: str) -> str:
        """
        生成快速回忆报告 - 基于昨日高频词快速恢复记忆
        
        这是第二天早上使用的核心功能，通过昨日关键词一键回忆发生了什么
        """
        data = self.load_daily_data(yesterday_date)
        
        if not data['high_frequency_words']:
            return f"# 昨日记忆恢复 - {yesterday_date}\n\n昨天没有记录到高频关键词。"
        
        # 按频次排序
        sorted_high = sorted(data['high_frequency_words'], 
                           key=lambda x: x['count'], reverse=True)
        
        # 分类整理
        clarified = [w for w in sorted_high if w.get('clarified')]
        unclear = [w for w in sorted_high if not w.get('clarified')]
        
        recall = f"""# 🧠 昨日记忆快速恢复 - {yesterday_date}

> 基于昨日高频关键词自动生成的记忆摘要

## 📊 昨日重点概览

昨天共讨论了 **{data['total_words']}** 个不同话题，其中 **{len(sorted_high)}** 个是重点：

"""
        
        # Top 5 关键词摘要
        recall += "### 🔥 昨日核心关键词 (Top 5)\n\n"
        for rank, word_data in enumerate(sorted_high[:5], 1):
            word = word_data.get('word', 'unknown')
            count = word_data['count']
            contexts = word_data.get('contexts', [])
            context_preview = contexts[0][:50] + "..." if contexts and len(contexts[0]) > 50 else (contexts[0] if contexts else "N/A")
            
            recall += f"{rank}. **{word}** (提及{count}次)\n"
            recall += f"   - 上下文: {context_preview}\n"
            
            # 显示关键位置
            locations = word_data.get('locations', [])
            if locations:
                loc = locations[0]
                file_name = os.path.basename(loc.get('file', 'unknown')) if loc.get('file') else 'memory'
                recall += f"   - 📍 位置: `{file_name}:{loc.get('line', '?')}`\n"
            recall += "\n"
        
        # 已澄清的重点
        if clarified:
            recall += "## ✅ 已明确的重点\n\n"
            for word_data in clarified[:3]:
                word = word_data.get('word', 'unknown')
                recall += f"- **{word}**: {word_data.get('clarification', 'N/A')}\n"
            recall += "\n"
        
        # 需要追问的重点（最重要部分）
        if unclear:
            recall += "## ❓ 需要今天澄清的重点\n\n"
            recall += "昨天提到了以下重要词汇但含义尚不明确，建议今天对话时主动询问：\n\n"
            
            for rank, word_data in enumerate(unclear[:5], 1):
                word = word_data.get('word', 'unknown')
                count = word_data['count']
                contexts = word_data.get('contexts', [])
                
                recall += f"### {rank}. {word} (提及{count}次)\n"
                
                if contexts:
                    recall += f"**上下文片段**:\n"
                    for i, ctx in enumerate(contexts[:2], 1):
                        recall += f"  - {ctx[:80]}...\n"
                
                # 位置信息
                locations = word_data.get('locations', [])
                if locations:
                    recall += f"**出现位置**:\n"
                    for loc in locations[:2]:
                        file_name = os.path.basename(loc.get('file', 'unknown')) if loc.get('file') else 'memory'
                        recall += f"  - `{file_name}:{loc.get('line', '?')}` (时间: {loc.get('timestamp', '?')})\n"
                
                # 建议追问方式
                recall += f"**建议追问**: \"{word}昨天你提到了好几次，能详细说说这是指什么吗？\"\n\n"
        
        # 今日对话建议
        recall += "## 💡 今日对话建议\n\n"
        recall += "基于昨日记忆，今天可以：\n\n"
        
        if unclear:
            top_unclear = unclear[0].get('word', 'unknown')
            recall += f"1. **澄清重点**: 主动询问'{top_unclear}'的具体含义\n"
        
        if clarified:
            top_clarified = clarified[0].get('word', 'unknown')
            recall += f"2. **延续话题**: 基于'{top_clarified}'继续深入讨论\n"
        
        recall += f"3. **快速定位**: 如需回顾详情，可按位置直接跳转到记忆文件\n"
        recall += f"4. **对比追踪**: 今天继续提及的词汇将自动标记为'持续关注'\n"
        
        # 保存快速回忆报告
        recall_file = os.path.join(self.memory_dir, f"quick_recall_{yesterday_date}.md")
        with open(recall_file, 'w', encoding='utf-8') as f:
            f.write(recall)
        
        return recall
    
    def clarify_word(self, date: str, word: str, clarification: str):
        """记录词汇澄清"""
        data = self.load_daily_data(date)
        
        if word in data['all_words']:
            data['all_words'][word]['clarified'] = True
            data['all_words'][word]['clarification'] = clarification
            
            # 更新高频词列表
            for hw in data['high_frequency_words']:
                if hw.get('word') == word or (isinstance(hw, str) and hw == word):
                    if isinstance(hw, dict):
                        hw['clarified'] = True
                        hw['clarification'] = clarification
            
            self.save_daily_data(date, data)
            
            # 更新锚点文件
            self._mark_anchor_clarified(date, word, clarification)
    
    def _mark_anchor_clarified(self, date: str, word: str, clarification: str):
        """在锚点文件中标记已澄清"""
        anchor_file = self._get_anchor_file()
        if os.path.exists(anchor_file):
            with open(anchor_file, 'r', encoding='utf-8') as f:
                content = f.read()
            
            # 简单的文本替换标记
            old_status = f"### {word}"
            if old_status in content:
                content = content.replace(
                    f"- **状态**: 待澄清",
                    f"- **状态**: 已澄清\n- **含义**: {clarification}"
                )
                with open(anchor_file, 'w', encoding='utf-8') as f:
                    f.write(content)


def main():
    """命令行入口"""
    tracker = KeywordTracker()
    
    if len(sys.argv) < 2:
        print("用法: python3 keyword_tracker.py [extract|summary|compare|unclear|recall|period|2day|3day|week|clarify]")
        sys.exit(1)
    
    command = sys.argv[1]
    
    if command == "extract" and len(sys.argv) >= 4:
        date = sys.argv[2]
        text = sys.argv[3]
        file_path = sys.argv[4] if len(sys.argv) > 4 else None
        line_offset = int(sys.argv[5]) if len(sys.argv) > 5 else 0
        new_high = tracker.update_keywords(date, text, file_path, line_offset)
        print(json.dumps(new_high, ensure_ascii=False, indent=2))
    
    elif command == "summary" and len(sys.argv) >= 3:
        date = sys.argv[2]
        top_n = int(sys.argv[3]) if len(sys.argv) > 3 else 10
        summary = tracker.generate_summary(date, top_n)
        print(summary)
    
    elif command == "compare" and len(sys.argv) >= 4:
        date1 = sys.argv[2]
        date2 = sys.argv[3]
        result = tracker.compare_days(date1, date2)
        print(json.dumps(result, ensure_ascii=False, indent=2))
    
    elif command == "unclear" and len(sys.argv) >= 3:
        date = sys.argv[2]
        unclear = tracker.get_yesterday_unclear(date)
        print(json.dumps(unclear, ensure_ascii=False, indent=2))
    
    elif command == "recall" and len(sys.argv) >= 4:
        yesterday = sys.argv[2]
        today = sys.argv[3]
        recall = tracker.generate_quick_recall(yesterday, today)
        print(recall)
    
    elif command == "period" and len(sys.argv) >= 5:
        start_date = sys.argv[2]
        end_date = sys.argv[3]
        period_name = sys.argv[4] if len(sys.argv) > 4 else None
        result = tracker.analyze_period(start_date, end_date, period_name)
        print(json.dumps(result, ensure_ascii=False, indent=2))
    
    elif command == "2day" and len(sys.argv) >= 3:
        date = sys.argv[2]
        result = tracker.analyze_2day(date)
        print(json.dumps(result, ensure_ascii=False, indent=2))
    
    elif command == "3day" and len(sys.argv) >= 3:
        date = sys.argv[2]
        result = tracker.analyze_3day(date)
        print(json.dumps(result, ensure_ascii=False, indent=2))
    
    elif command == "week" and len(sys.argv) >= 3:
        date = sys.argv[2]
        result = tracker.analyze_week(date)
        print(json.dumps(result, ensure_ascii=False, indent=2))
    
    elif command == "clarify" and len(sys.argv) >= 5:
        date = sys.argv[2]
        word = sys.argv[3]
        clarification = sys.argv[4]
        tracker.clarify_word(date, word, clarification)
        print(f"已记录澄清: {word} = {clarification}")
    
    else:
        print("未知命令或参数不足")
        print("\n基础命令:")
        print("  extract <date> <text> [file_path] [line_offset]  - 提取关键词")
        print("  summary <date> [top_n]                           - 生成日报")
        print("  compare <date1> <date2>                        - 对比两天")
        print("  unclear <yesterday_date>                        - 获取未澄清词汇")
        print("  recall <yesterday> <today>                       - 生成快速回忆报告")
        print("  clarify <date> <word> <clarification>          - 记录澄清")
        print("\n多时间维度分析:")
        print("  period <start> <end> [name]                     - 分析任意时间段")
        print("  2day <date>                                     - 分析连续2天")
        print("  3day <date>                                     - 分析连续3天")
        print("  week <date>                                     - 分析最近7天")


if __name__ == "__main__":
    main()