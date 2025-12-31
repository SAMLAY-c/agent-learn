#!/usr/bin/env python3
"""
智能体演示脚本 - 简化版本
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from llm_client import HelloAgentsLLM
from tool_executor import ToolExecutor, search, calculator, get_weather
from react_agent import ReActAgent
from plan_solve_agent import PlanAndSolveAgent
from reflection_agent import ReflectionAgent


def print_banner(title):
    print(f"\n{'='*60}")
    print(f"    {title}")
    print('='*60)


def demo_all():
    """演示所有智能体范式"""
    try:
        # 初始化LLM客户端
        llm = HelloAgentsLLM()
        print("✅ LLM 客户端初始化成功")

        # 1. ReAct 演示
        print_banner("🤖 ReAct 智能体演示")
        try:
            tool_executor = ToolExecutor()
            tool_executor.registerTool("Search", "网页搜索引擎", search)
            tool_executor.registerTool("Calculator", "数学计算器", calculator)

            react_agent = ReActAgent(llm, tool_executor, max_steps=3)
            print("问题: 计算 25 * 4 的结果")
            answer = react_agent.run("计算 25 * 4 的结果")
            if answer:
                print(f"✅ ReAct 答案: {answer}")
        except Exception as e:
            print(f"❌ ReAct 演示失败: {e}")

        # 2. Plan-and-Solve 演示
        print_banner("📋 Plan-and-Solve 智能体演示")
        try:
            plan_agent = PlanAndSolveAgent(llm)
            print("问题: 简单计算：2 + 3 = ?")
            answer = plan_agent.run("简单计算：2 + 3 = ?")
            if answer:
                print(f"✅ Plan-and-Solve 答案: {answer}")
        except Exception as e:
            print(f"❌ Plan-and-Solve 演示失败: {e}")

        # 3. Reflection 演示
        print_banner("🔄 Reflection 智能体演示")
        try:
            reflection_agent = ReflectionAgent(llm, max_iterations=1)
            print("任务: 编写一个简单的 Hello World 函数")
            code = reflection_agent.run("编写一个简单的 Hello World 函数")
            if code:
                print("✅ Reflection 生成了代码")
        except Exception as e:
            print(f"❌ Reflection 演示失败: {e}")

    except Exception as e:
        print(f"❌ 初始化失败: {e}")


if __name__ == "__main__":
    print("🚀 智能体范式快速演示")
    print("本演示将展示三种智能体的基本功能")
    demo_all()
    print("\n🎉 演示完成！")