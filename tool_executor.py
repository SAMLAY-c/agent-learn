import os
import re
import math
from typing import Dict, Any, Callable, Optional

# 导入 SerpApi
try:
    from serpapi import SerpApiClient
    SERPAPI_AVAILABLE = True
except ImportError:
    SERPAPI_AVAILABLE = False

# 导入记录管理器
from record_manager import record_manager

class ToolExecutor:
    """
    一个工具执行器，负责管理和执行工具。
    """
    def __init__(self):
        self.tools: Dict[str, Dict[str, Any]] = {}

    def registerTool(self, name: str, description: str, func: Callable):
        """
        向工具箱中注册一个新工具。
        """
        if name in self.tools:
            print(f"警告:工具 '{name}' 已存在，将被覆盖。")
        self.tools[name] = {"description": description, "func": func}
        print(f"工具 '{name}' 已注册。")

    def getTool(self, name: str) -> Callable:
        """
        根据名称获取一个工具的执行函数。
        """
        return self.tools.get(name, {}).get("func")

    def getAvailableTools(self) -> str:
        """
        获取所有可用工具的格式化描述字符串。
        """
        return "\n".join([
            f"- {name}: {info['description']}"
            for name, info in self.tools.items()
        ])


# 内置工具函数
def search(query: str, session_path: Optional[str] = None, step_count: int = 1) -> str:
    """
    一个基于SerpApi的实战网页搜索引擎工具。
    它会智能地解析搜索结果，优先返回直接答案或知识图谱信息。
    """
    print(f"🔍 正在执行网页搜索: {query}")

    try:
        api_key = os.getenv("SERPAPI_API_KEY")

        if not SERPAPI_AVAILABLE:
            error_msg = "错误: google-search-results 库未安装，请运行 'pip install google-search-results'"
            if session_path:
                record_manager.save_search_record(session_path, query, error_msg, step_count)
            return error_msg

        if not api_key:
            error_msg = "错误: SERPAPI_API_KEY 未在 .env 文件中配置"
            if session_path:
                record_manager.save_search_record(session_path, query, error_msg, step_count)
            return error_msg

        # 使用真实的 SerpApi
        params = {
            "engine": "google",
            "q": query,
            "api_key": api_key,
            "gl": "cn",  # 国家代码
            "hl": "zh-cn", # 语言代码
        }

        client = SerpApiClient(params)
        results = client.get_dict()

        # 智能解析:优先寻找最直接的答案
        if "answer_box_list" in results:
            search_result = "\n".join(results["answer_box_list"])
        elif "answer_box" in results and "answer" in results["answer_box"]:
            search_result = results["answer_box"]["answer"]
        elif "knowledge_graph" in results and "description" in results["knowledge_graph"]:
            search_result = results["knowledge_graph"]["description"]
        elif "organic_results" in results and results["organic_results"]:
            # 如果没有直接答案，则返回前三个有机结果的摘要
            snippets = [
                f"[{i+1}] {res.get('title', '')}\n{res.get('snippet', '')}"
                for i, res in enumerate(results["organic_results"][:3])
            ]
            search_result = "\n\n".join(snippets)
        else:
            search_result = f"对不起，没有找到关于 '{query}' 的信息。"

    except Exception as e:
        search_result = f"搜索时发生错误: {e}"

    # 记录搜索结果
    if session_path:
        try:
            record_manager.save_search_record(session_path, query, search_result, step_count)
        except Exception as record_e:
            print(f"⚠️ 保存搜索记录失败: {record_e}")

    return search_result


def calculator(expression: str) -> str:
    """
    一个简单的计算器工具，可以执行基本的数学运算。
    """
    print(f"🧮 正在执行计算器: {expression}")
    try:
        # 移除空格并执行计算
        expr = expression.replace(" ", "")

        # 安全的数学表达式评估
        # 只允许数字、基本运算符和括号
        if not re.match(r'^[\d\+\-\*/\(\)\.]+$', expr):
            return "错误:表达式包含非法字符"

        # 使用eval计算结果（在实际生产环境中建议使用更安全的方法）
        result = eval(expr)
        return str(result)
    except Exception as e:
        return f"计算错误: {e}"


def get_weather(city: str) -> str:
    """
    一个模拟的天气查询工具。
    """
    print(f"🌤️ 正在查询天气: {city}")
    # 模拟天气数据
    weather_data = {
        "北京": "晴天，温度15-25°C，微风",
        "上海": "多云，温度18-28°C，东南风3级",
        "广州": "阵雨，温度22-30°C，南风2级",
        "深圳": "晴天，温度23-32°C，无持续风向"
    }
    return weather_data.get(city, f"抱歉，无法获取{city}的天气信息")


# --- 工具初始化与使用示例 ---
if __name__ == '__main__':
    # 1. 初始化工具执行器
    toolExecutor = ToolExecutor()

    # 2. 注册我们的实战搜索工具
    search_description = "一个网页搜索引擎。当你需要回答关于时事、事实以及在你的知识库中找不到的信息时，应使用此工具。"
    toolExecutor.registerTool("Search", search_description, search)

    # 3. 注册计算器工具
    calculator_description = "一个数学计算器。当你需要进行数学计算时，应使用此工具。"
    toolExecutor.registerTool("Calculator", calculator_description, calculator)

    # 4. 注册天气查询工具
    weather_description = "一个天气查询工具。当你需要查询城市天气信息时，应使用此工具。"
    toolExecutor.registerTool("Weather", weather_description, get_weather)

    # 5. 打印可用的工具
    print("\n--- 可用的工具 ---")
    print(toolExecutor.getAvailableTools())

    # 6. 测试工具调用
    print("\n--- 测试工具调用 ---")

    # 测试搜索
    print("\n--- 执行 Action: Search['华为最新手机型号'] ---")
    tool_name = "Search"
    tool_input = "华为最新手机型号"
    tool_function = toolExecutor.getTool(tool_name)
    if tool_function:
        observation = tool_function(tool_input)
        print("--- 观察 (Observation) ---")
        print(observation)

    # 测试计算器
    print("\n--- 执行 Action: Calculator['(123 + 456) * 789 / 12'] ---")
    tool_name = "Calculator"
    tool_input = "(123 + 456) * 789 / 12"
    tool_function = toolExecutor.getTool(tool_name)
    if tool_function:
        observation = tool_function(tool_input)
        print("--- 观察 (Observation) ---")
        print(observation)