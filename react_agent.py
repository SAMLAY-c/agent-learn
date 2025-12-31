import re
from typing import List, Dict, Optional
from llm_client import HelloAgentsLLM
from tool_executor import ToolExecutor
from record_manager import record_manager
from datetime import datetime

# ReAct 提示词模板
REACT_PROMPT_TEMPLATE = """
请注意，你是一个有能力调用外部工具的智能助手。

可用工具如下:
{tools}

请严格按照以下格式进行回应:

Thought: 你的思考过程，用于分析问题、拆解任务和规划下一步行动。
Action: 你决定采取的行动，必须是以下格式之一:
- `{{tool_name}}[{{tool_input}}]`:调用一个可用工具。
- `Finish[最终答案]`:当你认为已经获得最终答案时。
- 当你收集到足够的信息，能够回答用户的最终问题时，你必须在Action:字段后使用 Finish[最终答案] 来输出最终答案。

现在，请开始解决以下问题:
Question: {question}
History: {history}
"""

class ReActAgent:
    def __init__(self, llm_client: HelloAgentsLLM, tool_executor: ToolExecutor, max_steps: int = 5):
        self.llm_client = llm_client
        self.tool_executor = tool_executor
        self.max_steps = max_steps
        self.history = []
        self.session_start_time = None

    def run(self, question: str, save_record: bool = True):
        """
        运行ReAct智能体来回答一个问题。

        Args:
            question: 要回答的问题
            save_record: 是否保存记录到文件
        """
        # 创建会话记录
        session_path = None
        if save_record:
            session_path = record_manager.generate_session_folder("ReAct", question[:50])
            self.session_start_time = datetime.now()

        self.history = []  # 每次运行时重置历史记录
        current_step = 0
        tools_used = []

        while current_step < self.max_steps:
            current_step += 1
            print(f"--- 第 {current_step} 步 ---")

            # 1. 格式化提示词
            tools_desc = self.tool_executor.getAvailableTools()
            history_str = "\n".join(self.history)
            prompt = REACT_PROMPT_TEMPLATE.format(
                tools=tools_desc,
                question=question,
                history=history_str
            )

            # 2. 调用LLM进行思考
            messages = [{"role": "user", "content": prompt}]
            response_text = self.llm_client.think(messages=messages)

            if not response_text:
                print("错误:LLM未能返回有效响应。")
                break

            # 3. 解析LLM的输出
            thought, action = self._parse_output(response_text)

            if thought:
                print(f"🤔 思考: {thought}")
                # 保存思考记录
                if session_path:
                    record_manager.save_agent_step(session_path, "thought", {"content": thought}, current_step)

            if not action:
                print("警告:未能解析出有效的Action，流程终止。")
                # 保存错误记录
                if session_path:
                    record_manager.save_agent_step(session_path, "error", {"content": "未能解析出有效的Action"}, current_step)
                break

            # 4. 执行Action
            if action.startswith("Finish"):
                # 如果是Finish指令，提取最终答案并结束
                final_answer_match = re.match(r"Finish\[(.*)\]", action, re.DOTALL)
                if final_answer_match:
                    final_answer = final_answer_match.group(1).strip()
                    print(f"🎉 最终答案: {final_answer}")

                    # 保存最终答案
                    if session_path:
                        record_manager.save_agent_step(session_path, "finish", {"answer": final_answer}, current_step)

                        # 保存会话摘要
                        duration_minutes = 0
                        if self.session_start_time:
                            duration_minutes = (datetime.now() - self.session_start_time).total_seconds() / 60

                        session_info = {
                            "agent_type": "ReAct",
                            "task": question,
                            "total_steps": current_step,
                            "success": True,
                            "final_result": final_answer,
                            "tools_used": tools_used,
                            "duration_minutes": duration_minutes
                        }
                        record_manager.save_session_summary(session_path, session_info)

                    return final_answer
                else:
                    print("警告:Finish指令格式不正确")
                    if session_path:
                        record_manager.save_agent_step(session_path, "error", {"content": "Finish指令格式不正确"}, current_step)
                    continue

            tool_name, tool_input = self._parse_action(action)
            if not tool_name or not tool_input:
                print(f"警告:无法解析Action格式: {action}")
                continue

            print(f"🎬 行动: {tool_name}[{tool_input}]")

            # 保存行动记录
            if session_path:
                record_manager.save_agent_step(session_path, "action", {
                    "tool": tool_name,
                    "input": tool_input,
                    "raw_action": action
                }, current_step)

            tool_function = self.tool_executor.getTool(tool_name)
            if not tool_function:
                observation = f"错误:未找到名为 '{tool_name}' 的工具。"
            else:
                # 如果是搜索工具，传递会话路径
                if tool_name.lower() == "search":
                    observation = tool_function(tool_input, session_path, current_step)
                else:
                    observation = tool_function(tool_input)  # 调用真实工具

            print(f"👀 观察: {observation}")

            # 保存观察记录
            if session_path:
                record_manager.save_agent_step(session_path, "observation", {"content": observation}, current_step)

            # 记录使用的工具
            if tool_name not in tools_used:
                tools_used.append(tool_name)

            # 将本轮的Action和Observation添加到历史记录中
            self.history.append(f"Action: {action}")
            self.history.append(f"Observation: {observation}")

        # 循环结束
        print("已达到最大步数，流程终止。")

        # 保存失败摘要
        if session_path:
            duration_minutes = 0
            if self.session_start_time:
                duration_minutes = (datetime.now() - self.session_start_time).total_seconds() / 60

            session_info = {
                "agent_type": "ReAct",
                "task": question,
                "total_steps": current_step,
                "success": False,
                "final_result": "未能在最大步数内完成",
                "tools_used": tools_used,
                "duration_minutes": duration_minutes
            }
            record_manager.save_session_summary(session_path, session_info)

        return None

    def _parse_output(self, text: str):
        """解析LLM的输出，提取Thought和Action。"""
        # 多行匹配
        thought_match = re.search(r"Thought: (.*)", text, re.DOTALL)
        action_match = re.search(r"Action: (.*)", text, re.DOTALL)

        thought = thought_match.group(1).strip() if thought_match else None
        action = action_match.group(1).strip() if action_match else None
        return thought, action

    def _parse_action(self, action_text: str):
        """解析Action字符串，提取工具名称和输入。"""
        # 支持多行输入
        match = re.match(r"(\w+)\[(.*)\]", action_text, re.DOTALL)
        if match:
            tool_name = match.group(1).strip()
            tool_input = match.group(2).strip()
            return tool_name, tool_input
        return None, None


# --- ReAct Agent 使用示例 ---
if __name__ == '__main__':
    try:
        # 初始化组件
        llm_client = HelloAgentsLLM()
        tool_executor = ToolExecutor()

        # 注册工具
        from tool_executor import search, calculator, get_weather
        tool_executor.registerTool("Search", "网页搜索引擎，用于获取实时信息", search)
        tool_executor.registerTool("Calculator", "数学计算器，用于执行计算", calculator)
        tool_executor.registerTool("Weather", "天气查询工具", get_weather)

        # 创建并运行ReAct智能体
        react_agent = ReActAgent(llm_client, tool_executor, max_steps=5)

        # 示例问题
        questions = [
            "华为最新的手机是哪一款？它的主要卖点是什么？",
            "计算 (123 + 456) * 789 / 12 的结果",
            "北京今天的天气怎么样？"
        ]

        for question in questions:
            print(f"\n{'='*50}")
            print(f"问题: {question}")
            print('='*50)
            answer = react_agent.run(question)
            if answer:
                print(f"\n✅ 问题解答完成: {answer}")
            else:
                print("\n❌ 未能解答该问题")

    except ValueError as e:
        print(f"初始化错误: {e}")
    except Exception as e:
        print(f"运行时错误: {e}")