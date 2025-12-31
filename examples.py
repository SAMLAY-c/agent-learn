#!/usr/bin/env python3
"""
智能体范式示例脚本
演示 ReAct、Plan-and-Solve 和 Reflection 三种智能体范式的使用
"""

import sys
import os

# 添加当前目录到 Python 路径
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from llm_client import HelloAgentsLLM
from tool_executor import ToolExecutor, search, calculator, get_weather
from react_agent import ReActAgent
from plan_solve_agent import PlanAndSolveAgent
from reflection_agent import ReflectionAgent


def print_separator(title):
    """打印分隔符"""
    print(f"\n{'='*80}")
    print(f"    {title}")
    print('='*80)


def demo_react_agent():
    """演示 ReAct 智能体"""
    print_separator("ReAct 智能体演示")

    try:
        # 初始化组件
        llm_client = HelloAgentsLLM()
        tool_executor = ToolExecutor()

        # 注册工具
        tool_executor.registerTool("Search", "网页搜索引擎，用于获取实时信息", search)
        tool_executor.registerTool("Calculator", "数学计算器，用于执行计算", calculator)
        tool_executor.registerTool("Weather", "天气查询工具", get_weather)

        # 创建并运行ReAct智能体
        react_agent = ReActAgent(llm_client, tool_executor, max_steps=5)

        # 示例问题
        questions = [
            "华为最新的手机是哪一款？它的主要卖点是什么？",
            "计算 (100 + 200) * 3 的结果"
        ]

        for i, question in enumerate(questions, 1):
            print(f"\n🔹 示例 {i}: {question}")
            print("-" * 60)
            answer = react_agent.run(question)
            if answer:
                print(f"\n✅ 答案: {answer}")
            else:
                print("\n❌ 未能解答该问题")
            print("\n" + "="*60 + "\n")

    except Exception as e:
        print(f"❌ ReAct 演示出错: {e}")


def demo_plan_solve_agent():
    """演示 Plan-and-Solve 智能体"""
    print_separator("Plan-and-Solve 智能体演示")

    try:
        # 初始化组件
        llm_client = HelloAgentsLLM()
        plan_solve_agent = PlanAndSolveAgent(llm_client)

        # 示例问题
        question = "一个水果店周一卖出了15个苹果。周二卖出的苹果数量是周一的两倍。周三卖出的数量比周二少了5个。请问这三天总共卖出了多少个苹果？"

        print(f"🔹 示例问题: {question}")
        print("-" * 60)
        answer = plan_solve_agent.run(question)
        if answer:
            print(f"\n✅ 答案: {answer}")
        else:
            print("\n❌ 未能解答该问题")

    except Exception as e:
        print(f"❌ Plan-and-Solve 演示出错: {e}")


def demo_reflection_agent():
    """演示 Reflection 智能体"""
    print_separator("Reflection 智能体演示")

    try:
        # 初始化组件
        llm_client = HelloAgentsLLM()
        reflection_agent = ReflectionAgent(llm_client, max_iterations=2)

        # 示例任务
        task = "编写一个Python函数，找出1到n之间所有的素数 (prime numbers)。"

        print(f"🔹 示例任务: {task}")
        print("-" * 60)
        final_code = reflection_agent.run(task)
        if final_code:
            print(f"\n✅ 代码优化完成")
        else:
            print("\n❌ 代码优化失败")

    except Exception as e:
        print(f"❌ Reflection 演示出错: {e}")


def demo_basic_llm():
    """演示基础 LLM 客户端"""
    print_separator("基础 LLM 客户端演示")

    try:
        llm_client = HelloAgentsLLM()

        messages = [
            {"role": "system", "content": "你是一个有用的AI助手。"},
            {"role": "user", "content": "请用一句话介绍什么是智能体（Agent）。"}
        ]

        print("🔹 示例问题: 请用一句话介绍什么是智能体（Agent）。")
        print("-" * 60)
        response = llm_client.think(messages)
        if response:
            print(f"\n✅ LLM 响应: {response}")
        else:
            print("\n❌ LLM 未能返回有效响应")

    except Exception as e:
        print(f"❌ 基础 LLM 演示出错: {e}")


def demo_tool_executor():
    """演示工具执行器"""
    print_separator("工具执行器演示")

    try:
        tool_executor = ToolExecutor()

        # 注册工具
        tool_executor.registerTool("Calculator", "数学计算器", calculator)
        tool_executor.registerTool("Weather", "天气查询", get_weather)

        print("🔹 可用工具:")
        print(tool_executor.getAvailableTools())
        print("-" * 60)

        # 测试计算器
        print("\n🧮 测试计算器: 123 * 456")
        calc_func = tool_executor.getTool("Calculator")
        if calc_func:
            result = calc_func("123 * 456")
            print(f"结果: {result}")

        # 测试天气查询
        print("\n🌤️ 测试天气查询: 北京")
        weather_func = tool_executor.getTool("Weather")
        if weather_func:
            result = weather_func("北京")
            print(f"结果: {result}")

    except Exception as e:
        print(f"❌ 工具执行器演示出错: {e}")


def main():
    """主函数"""
    print("🤖 智能体范式演示程序")
    print("本程序将演示三种经典的智能体构建范式:")
    print("1. ReAct (Reasoning and Acting)")
    print("2. Plan-and-Solve")
    print("3. Reflection")
    print("\n注意: 请确保已正确配置 .env 文件中的 API 密钥")

    # 检查环境配置
    if not os.path.exists(".env"):
        print("\n❌ 错误: 未找到 .env 文件")
        print("请确保在当前目录下有 .env 文件并配置了正确的 API 密钥")
        return

    try:
        # 测试基础连接
        llm_client = HelloAgentsLLM()
        print("\n✅ API 连接测试成功")
    except Exception as e:
        print(f"\n❌ API 连接失败: {e}")
        print("请检查 .env 文件中的配置是否正确")
        return

    # 演示菜单
    while True:
        print("\n" + "="*80)
        print("请选择要演示的范式:")
        print("1. 基础 LLM 客户端")
        print("2. 工具执行器")
        print("3. ReAct 智能体")
        print("4. Plan-and-Solve 智能体")
        print("5. Reflection 智能体")
        print("6. 全部演示")
        print("0. 退出")
        print("="*80)

        choice = input("\n请输入选择 (0-6): ").strip()

        if choice == "0":
            print("\n👋 再见!")
            break
        elif choice == "1":
            demo_basic_llm()
        elif choice == "2":
            demo_tool_executor()
        elif choice == "3":
            demo_react_agent()
        elif choice == "4":
            demo_plan_solve_agent()
        elif choice == "5":
            demo_reflection_agent()
        elif choice == "6":
            demo_basic_llm()
            demo_tool_executor()
            demo_react_agent()
            demo_plan_solve_agent()
            demo_reflection_agent()
        else:
            print("\n❌ 无效选择，请重新输入")

        input("\n按回车键继续...")


if __name__ == "__main__":
    main()