#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
混合模式主控程序 - Hybrid Mode Controller
管理三层运行架构：实时层/触发层/定时层
"""

import os
import sys
import json
import time
import signal
import argparse
from datetime import datetime, timedelta
from pathlib import Path
from typing import Dict, List, Optional
import subprocess
import threading

class HybridModeController:
    """混合模式主控制器"""
    
    def __init__(self, base_dir: str = None):
        self.base_dir = Path(base_dir or os.path.dirname(os.path.abspath(__file__)))
        self.memory_dir = self.base_dir.parent / "memory"
        self.config_file = self.base_dir.parent / "config.yaml"
        self.pid_file = self.memory_dir / ".hybrid_mode.pid"
        self.state_file = self.memory_dir / ".hybrid_state.json"
        
        # 确保目录存在
        self.memory_dir.mkdir(exist_ok=True)
        
        # 加载配置
        self.config = self._load_config()
        
        # 运行状态
        self.running = False
        self.threads = []
        
    def _load_config(self) -> Dict:
        """加载配置文件"""
        default_config = {
            "realtime": {
                "enabled": True,
                "check_interval": 300,  # 5分钟
                "keyword_threshold": 3
            },
            "trigger": {
                "on_session_end": True,
                "session_timeout": 1800,  # 30分钟
                "end_keywords": ["结束", "再见", "bye", "goodbye", "今天就到这里", "先这样", "下次再聊"]
            },
            "scheduled": {
                "daily_summary": {"enabled": True, "time": "23:00"},
                "morning_recall": {"enabled": True, "time": "08:00"},
                "weekly_report": {"enabled": True, "time": "09:00", "day": "sunday"}
            }
        }
        
        if self.config_file.exists():
            try:
                import yaml
                with open(self.config_file, 'r', encoding='utf-8') as f:
                    return {**default_config, **yaml.safe_load(f)}
            except:
                pass
        
        return default_config
    
    def start(self):
        """启动混合模式"""
        if self.pid_file.exists():
            print("⚠️ 混合模式已在运行中")
            return False
        
        print("🚀 启动混合模式...")
        print("=" * 50)
        
        # 保存PID
        with open(self.pid_file, 'w') as f:
            f.write(str(os.getpid()))
        
        # 初始化状态
        self._save_state({
            "started_at": datetime.now().isoformat(),
            "mode": "hybrid",
            "layers": {
                "realtime": "running",
                "trigger": "running", 
                "scheduled": "running"
            }
        })
        
        self.running = True
        
        # 启动三层线程
        if self.config["realtime"]["enabled"]:
            t1 = threading.Thread(target=self._realtime_loop, name="realtime")
            t1.daemon = True
            t1.start()
            self.threads.append(t1)
            print("✅ 实时层已启动 (检查间隔: 5分钟)")
        
        if self.config["trigger"]["on_session_end"]:
            t2 = threading.Thread(target=self._trigger_loop, name="trigger")
            t2.daemon = True
            t2.start()
            self.threads.append(t2)
            print("✅ 触发层已启动 (会话监控)")
        
        t3 = threading.Thread(target=self._scheduled_loop, name="scheduled")
        t3.daemon = True
        t3.start()
        self.threads.append(t3)
        print("✅ 定时层已启动")
        
        print("=" * 50)
        print("混合模式运行中...")
        print(f"PID: {os.getpid()}")
        print(f"日志: {self.memory_dir}/hybrid-mode.log")
        
        # 保持主线程运行
        try:
            while self.running:
                time.sleep(1)
        except KeyboardInterrupt:
            self.stop()
        
        return True
    
    def stop(self):
        """停止混合模式"""
        print("\n🛑 停止混合模式...")
        self.running = False
        
        # 清理PID文件
        if self.pid_file.exists():
            self.pid_file.unlink()
        
        # 更新状态
        self._save_state({
            "stopped_at": datetime.now().isoformat(),
            "mode": "stopped"
        })
        
        print("✅ 混合模式已停止")
        return True
    
    def status(self):
        """查看运行状态"""
        if not self.pid_file.exists():
            print("⭕ 混合模式未运行")
            return False
        
        try:
            with open(self.pid_file, 'r') as f:
                pid = int(f.read().strip())
            
            # 检查进程是否存在
            os.kill(pid, 0)
            
            state = self._load_state()
            print("🟢 混合模式运行中")
            print("=" * 50)
            print(f"PID: {pid}")
            print(f"启动时间: {state.get('started_at', 'unknown')}")
            print(f"运行时长: {self._get_runtime(state.get('started_at'))}")
            print("-" * 50)
            print("层级状态:")
            for layer, status in state.get("layers", {}).items():
                print(f"  • {layer}: {status}")
            return True
            
        except (ProcessLookupError, ValueError):
            print("⚠️ PID文件存在但进程不存在，清理中...")
            self.pid_file.unlink()
            return False
    
    def _realtime_loop(self):
        """实时层循环 - 定期检查新对话"""
        interval = self.config["realtime"]["check_interval"]
        
        while self.running:
            try:
                today = datetime.now().strftime("%Y-%m-%d")
                
                # 检查今日记忆文件
                memory_file = self.memory_dir / f"{today}.md"
                if memory_file.exists():
                    # 调用关键词提取
                    self._run_command([
                        sys.executable,
                        str(self.base_dir / "conversation_memory.py"),
                        "keyword", "extract", today,
                        "--auto", "--source", str(memory_file)
                    ])
                
                # 等待下次检查
                for _ in range(interval):
                    if not self.running:
                        break
                    time.sleep(1)
                    
            except Exception as e:
                self._log(f"实时层错误: {e}")
                time.sleep(60)
    
    def _trigger_loop(self):
        """触发层循环 - 监控会话状态"""
        timeout = self.config["trigger"]["session_timeout"]
        end_keywords = self.config["trigger"]["end_keywords"]
        
        last_activity = datetime.now()
        
        while self.running:
            try:
                today = datetime.now().strftime("%Y-%m-%d")
                memory_file = self.memory_dir / f"{today}.md"
                
                if memory_file.exists():
                    # 检查是否有新内容
                    mtime = datetime.fromtimestamp(memory_file.stat().st_mtime)
                    
                    if mtime > last_activity:
                        # 有新活动，检查是否包含结束关键词
                        content = memory_file.read_text(encoding='utf-8')
                        last_lines = '\n'.join(content.split('\n')[-20:])  # 最后20行
                        
                        for keyword in end_keywords:
                            if keyword in last_lines:
                                # 触发会话结束处理
                                self._handle_session_end(today)
                                break
                        
                        last_activity = mtime
                    
                    # 检查超时
                    elif (datetime.now() - last_activity).seconds > timeout:
                        # 会话超时，生成总结
                        self._handle_session_end(today, reason="timeout")
                        last_activity = datetime.now()  # 重置，避免重复触发
                
                time.sleep(30)  # 每30秒检查一次
                
            except Exception as e:
                self._log(f"触发层错误: {e}")
                time.sleep(60)
    
    def _scheduled_loop(self):
        """定时层循环 - 执行定时任务"""
        while self.running:
            try:
                now = datetime.now()
                current_time = now.strftime("%H:%M")
                current_day = now.strftime("%A").lower()
                today = now.strftime("%Y-%m-%d")
                
                # 检查日报时间 (23:00)
                if current_time == self.config["scheduled"]["daily_summary"]["time"]:
                    if not self._is_task_done("daily_summary", today):
                        self._generate_daily_report(today)
                        self._mark_task_done("daily_summary", today)
                
                # 检查早报时间 (08:00)
                if current_time == self.config["scheduled"]["morning_recall"]["time"]:
                    if not self._is_task_done("morning_recall", today):
                        self._send_morning_recall(today)
                        self._mark_task_done("morning_recall", today)
                
                # 检查周报时间 (周日 09:00)
                if (current_day == "sunday" and 
                    current_time == self.config["scheduled"]["weekly_report"]["time"]):
                    week = now.strftime("%Y-W%W")
                    if not self._is_task_done("weekly_report", week):
                        self._generate_weekly_report()
                        self._mark_task_done("weekly_report", week)
                
                time.sleep(30)  # 每30秒检查一次
                
            except Exception as e:
                self._log(f"定时层错误: {e}")
                time.sleep(60)
    
    def _handle_session_end(self, date: str, reason: str = "manual"):
        """处理会话结束"""
        self._log(f"会话结束 ({reason})，生成总结...")
        
        # 生成本次会话摘要
        self._run_command([
            sys.executable,
            str(self.base_dir / "conversation_memory.py"),
            "session-summary", "--date", date
        ])
    
    def _generate_daily_report(self, date: str):
        """生成日报"""
        self._log(f"生成日报: {date}")
        
        self._run_command([
            sys.executable,
            str(self.base_dir / "conversation_memory.py"),
            "report", "daily", date
        ])
    
    def _send_morning_recall(self, today: str):
        """发送早报回顾"""
        yesterday = (datetime.now() - timedelta(days=1)).strftime("%Y-%m-%d")
        self._log(f"发送早报回顾: {yesterday}")
        
        # 执行daily_start.sh
        self._run_command([
            str(self.base_dir / "daily_start.sh")
        ])
    
    def _generate_weekly_report(self):
        """生成周报"""
        self._log("生成周报...")
        
        self._run_command([
            sys.executable,
            str(self.base_dir / "conversation_memory.py"),
            "report", "weekly"
        ])
    
    def _run_command(self, cmd: List[str]) -> bool:
        """执行命令"""
        try:
            result = subprocess.run(
                cmd,
                capture_output=True,
                text=True,
                timeout=300
            )
            if result.returncode == 0:
                return True
            else:
                self._log(f"命令失败: {result.stderr}")
                return False
        except Exception as e:
            self._log(f"执行命令错误: {e}")
            return False
    
    def _is_task_done(self, task: str, key: str) -> bool:
        """检查任务是否已完成"""
        done_file = self.memory_dir / ".tasks_done.json"
        if done_file.exists():
            with open(done_file, 'r') as f:
                done = json.load(f)
                return done.get(task) == key
        return False
    
    def _mark_task_done(self, task: str, key: str):
        """标记任务完成"""
        done_file = self.memory_dir / ".tasks_done.json"
        done = {}
        if done_file.exists():
            with open(done_file, 'r') as f:
                done = json.load(f)
        done[task] = key
        with open(done_file, 'w') as f:
            json.dump(done, f, indent=2)
    
    def _save_state(self, state: Dict):
        """保存状态"""
        with open(self.state_file, 'w', encoding='utf-8') as f:
            json.dump(state, f, indent=2, ensure_ascii=False)
    
    def _load_state(self) -> Dict:
        """加载状态"""
        if self.state_file.exists():
            with open(self.state_file, 'r', encoding='utf-8') as f:
                return json.load(f)
        return {}
    
    def _get_runtime(self, started_at: str) -> str:
        """计算运行时长"""
        try:
            start = datetime.fromisoformat(started_at)
            delta = datetime.now() - start
            hours, remainder = divmod(delta.seconds, 3600)
            minutes, _ = divmod(remainder, 60)
            return f"{delta.days}天 {hours}小时 {minutes}分钟"
        except:
            return "unknown"
    
    def _log(self, message: str):
        """记录日志"""
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        log_line = f"[{timestamp}] {message}\n"
        
        log_file = self.memory_dir / "hybrid-mode.log"
        with open(log_file, 'a', encoding='utf-8') as f:
            f.write(log_line)
        
        print(log_line.strip())


def main():
    parser = argparse.ArgumentParser(description="混合模式主控")
    parser.add_argument("command", choices=["start", "stop", "status", "restart"])
    parser.add_argument("--base-dir", help="基础目录")
    
    args = parser.parse_args()
    
    controller = HybridModeController(args.base_dir)
    
    if args.command == "start":
        controller.start()
    elif args.command == "stop":
        controller.stop()
    elif args.command == "status":
        controller.status()
    elif args.command == "restart":
        controller.stop()
        time.sleep(1)
        controller.start()


if __name__ == "__main__":
    main()