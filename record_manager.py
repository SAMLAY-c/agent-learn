import os
import json
import time
from datetime import datetime
from typing import Dict, Any, List
import re

class RecordManager:
    """
    记录管理器，负责将AI的搜索和结果保存到文件中
    """

    def __init__(self, base_dir: str = "records"):
        self.base_dir = base_dir
        self.ensure_base_dir()

    def ensure_base_dir(self):
        """确保基础记录目录存在"""
        if not os.path.exists(self.base_dir):
            os.makedirs(self.base_dir)
            print(f"📁 创建记录目录: {self.base_dir}")

    def sanitize_filename(self, filename: str) -> str:
        """
        清理文件名，移除不合法字符
        """
        # 替换不合法字符为下划线
        filename = re.sub(r'[<>:"/\\|?*]', '_', filename)
        # 移除多余空格并限制长度
        filename = re.sub(r'\s+', '_', filename.strip())
        filename = filename[:50]  # 限制长度
        return filename

    def generate_session_folder(self, agent_type: str, description: str = "") -> str:
        """
        生成会话文件夹名，格式: 时间_智能体类型_描述

        Args:
            agent_type: 智能体类型 (如: ReAct, Plan-Solve, Reflection)
            description: 任务描述

        Returns:
            文件夹路径
        """
        # 生成时间戳
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")

        # 清理描述
        clean_description = self.sanitize_filename(description) if description else "session"

        # 组合文件夹名
        folder_name = f"{timestamp}_{agent_type}_{clean_description}"

        # 创建文件夹
        session_path = os.path.join(self.base_dir, folder_name)
        os.makedirs(session_path, exist_ok=True)

        print(f"📁 创建会话记录: {folder_name}")
        return session_path

    def save_search_record(self, session_path: str, query: str, result: str, step_count: int = 1):
        """
        保存搜索记录

        Args:
            session_path: 会话文件夹路径
            query: 搜索查询
            result: 搜索结果
            step_count: 步骤编号
        """
        search_data = {
            "timestamp": datetime.now().isoformat(),
            "step": step_count,
            "query": query,
            "result": result,
            "type": "search"
        }

        # 生成文件名
        clean_query = self.sanitize_filename(query)[:30]
        filename = f"step_{step_count:02d}_search_{clean_query}.json"
        filepath = os.path.join(session_path, filename)

        # 保存文件
        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(search_data, f, ensure_ascii=False, indent=2)

        print(f"💾 保存搜索记录: {filename}")

    def save_agent_step(self, session_path: str, step_type: str, content: Dict[str, Any], step_count: int = 1):
        """
        保存智能体步骤记录

        Args:
            session_path: 会话文件夹路径
            step_type: 步骤类型 (如: thought, action, observation, plan, execution, reflection)
            content: 步骤内容
            step_count: 步骤编号
        """
        step_data = {
            "timestamp": datetime.now().isoformat(),
            "step": step_count,
            "type": step_type,
            "content": content
        }

        # 生成文件名
        filename = f"step_{step_count:02d}_{step_type}.json"
        filepath = os.path.join(session_path, filename)

        # 保存文件
        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(step_data, f, ensure_ascii=False, indent=2)

        print(f"💾 保存步骤记录: {filename}")

    def save_session_summary(self, session_path: str, session_info: Dict[str, Any]):
        """
        保存会话摘要

        Args:
            session_path: 会话文件夹路径
            session_info: 会话信息
        """
        summary_data = {
            "session_start": session_info.get("start_time", datetime.now().isoformat()),
            "session_end": datetime.now().isoformat(),
            "agent_type": session_info.get("agent_type", "unknown"),
            "task": session_info.get("task", ""),
            "total_steps": session_info.get("total_steps", 0),
            "success": session_info.get("success", False),
            "final_result": session_info.get("final_result", ""),
            "tools_used": session_info.get("tools_used", []),
            "duration_minutes": session_info.get("duration_minutes", 0)
        }

        # 保存摘要文件
        summary_path = os.path.join(session_path, "session_summary.json")
        with open(summary_path, 'w', encoding='utf-8') as f:
            json.dump(summary_data, f, ensure_ascii=False, indent=2)

        print(f"💾 保存会话摘要: session_summary.json")

    def save_code_result(self, session_path: str, code: str, iteration: int = 1):
        """
        保存代码生成结果

        Args:
            session_path: 会话文件夹路径
            code: 生成的代码
            iteration: 迭代次数
        """
        code_data = {
            "timestamp": datetime.now().isoformat(),
            "iteration": iteration,
            "code": code,
            "type": "code_generation"
        }

        # 生成文件名
        filename = f"iteration_{iteration:02d}_code.py"
        filepath = os.path.join(session_path, filename)

        # 保存代码文件和JSON文件
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(code)

        # 保存JSON元数据
        json_filepath = os.path.join(session_path, f"iteration_{iteration:02d}_code.json")
        with open(json_filepath, 'w', encoding='utf-8') as f:
            json.dump(code_data, f, ensure_ascii=False, indent=2)

        print(f"💾 保存代码记录: {filename}")

    def get_recent_sessions(self, limit: int = 10) -> List[Dict[str, str]]:
        """
        获取最近的会话列表

        Args:
            limit: 返回的会话数量限制

        Returns:
            会话信息列表
        """
        sessions = []

        if not os.path.exists(self.base_dir):
            return sessions

        # 获取所有文件夹
        folders = [f for f in os.listdir(self.base_dir)
                  if os.path.isdir(os.path.join(self.base_dir, f))]

        # 按时间倒序排列
        folders.sort(reverse=True)

        # 获取最近几个会话
        for folder in folders[:limit]:
            folder_path = os.path.join(self.base_dir, folder)
            summary_path = os.path.join(folder_path, "session_summary.json")

            session_info = {
                "folder_name": folder,
                "folder_path": folder_path
            }

            # 如果有摘要文件，读取信息
            if os.path.exists(summary_path):
                try:
                    with open(summary_path, 'r', encoding='utf-8') as f:
                        summary = json.load(f)
                        session_info.update(summary)
                except Exception as e:
                    print(f"⚠️ 读取摘要失败: {e}")

            sessions.append(session_info)

        return sessions


# 全局记录管理器实例
record_manager = RecordManager()


# --- 记录管理器使用示例 ---
if __name__ == '__main__':
    print("📝 记录管理器演示")

    # 创建一个测试会话
    session_path = record_manager.generate_session_folder("Test", "华为手机搜索测试")
    print(f"会话路径: {session_path}")

    # 模拟保存搜索记录
    record_manager.save_search_record(session_path, "华为最新手机", "华为Mate 70系列最新发布")
    record_manager.save_search_record(session_path, "Mate 70 价格", "售价6499元起")

    # 模拟保存智能体步骤
    record_manager.save_agent_step(session_path, "thought", {"content": "需要搜索华为手机信息"})
    record_manager.save_agent_step(session_path, "action", {"tool": "Search", "query": "华为最新手机"})
    record_manager.save_agent_step(session_path, "observation", {"result": "华为Mate 70系列"})

    # 保存会话摘要
    session_info = {
        "agent_type": "Test",
        "task": "华为手机搜索测试",
        "total_steps": 3,
        "success": True,
        "final_result": "华为Mate 70系列是最新手机"
    }
    record_manager.save_session_summary(session_path, session_info)

    # 保存代码结果
    test_code = """def hello_world():
    print("Hello, World!")
    return "success"
"""
    record_manager.save_code_result(session_path, test_code, 1)

    print("\n✅ 记录管理器演示完成")
    print(f"📂 查看记录文件夹: {session_path}")

    # 显示最近的会话
    print("\n📋 最近的会话:")
    recent_sessions = record_manager.get_recent_sessions(5)
    for session in recent_sessions:
        print(f"  - {session.get('folder_name', 'Unknown')} ({session.get('agent_type', 'Unknown')})")