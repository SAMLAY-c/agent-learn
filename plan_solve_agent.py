import ast
from typing import List, Optional
from llm_client import HelloAgentsLLM
from record_manager import record_manager
from datetime import datetime

# 规划器提示词模板
PLANNER_PROMPT_TEMPLATE = """
你是一个顶级的AI规划专家。你的任务是将用户提出的复杂问题分解成一个由多个简单步骤组成的行动计划。
请确保计划中的每个步骤都是一个独立的、可执行的子任务，并且严格按照逻辑顺序排列。
你的输出必须是一个Python列表，其中每个元素都是一个描述子任务的字符串。

问题: {question}

请严格按照以下格式输出你的计划,```python与```作为前后缀是必要的:
```python
["步骤1", "步骤2", "步骤3", ...]
```
"""

# 执行器提示词模板
EXECUTOR_PROMPT_TEMPLATE = """
你是一位顶级的AI执行专家。你的任务是严格按照给定的计划，一步步地解决问题。
你将收到原始问题、完整的计划、以及到目前为止已经完成的步骤和结果。
请你专注于解决"当前步骤"，并仅输出该步骤的最终答案，不要输出任何额外的解释或对话。

# 原始问题:
{question}

# 完整计划:
{plan}

# 历史步骤与结果:
{history}

# 当前步骤:
{current_step}

请仅输出针对"当前步骤"的回答:
"""

class Planner:
    def __init__(self, llm_client: HelloAgentsLLM):
        self.llm_client = llm_client

    def plan(self, question: str) -> List[str]:
        """
        根据用户问题生成一个行动计划。
        """
        prompt = PLANNER_PROMPT_TEMPLATE.format(question=question)

        # 为了生成计划，我们构建一个简单的消息列表
        messages = [{"role": "user", "content": prompt}]

        print("--- 正在生成计划 ---")
        # 使用流式输出来获取完整的计划
        response_text = self.llm_client.think(messages=messages) or ""

        print(f"✅ 计划已生成:\n{response_text}")

        # 解析LLM输出的列表字符串
        try:
            # 找到```python和```之间的内容
            plan_str = response_text.split("```python")[1].split("```")[0].strip()
            # 使用ast.literal_eval来安全地执行字符串，将其转换为Python列表
            plan = ast.literal_eval(plan_str)
            return plan if isinstance(plan, list) else []
        except (ValueError, SyntaxError, IndexError) as e:
            print(f"❌ 解析计划时出错: {e}")
            print(f"原始响应: {response_text}")
            return []
        except Exception as e:
            print(f"❌ 解析计划时发生未知错误: {e}")
            return []


class Executor:
    def __init__(self, llm_client: HelloAgentsLLM):
        self.llm_client = llm_client

    def execute(self, question: str, plan: List[str], session_path: Optional[str] = None) -> str:
        """
        根据计划，逐步执行并解决问题。

        Args:
            question: 原始问题
            plan: 执行计划
            session_path: 会话记录路径
        """
        history = ""  # 用于存储历史步骤和结果的字符串

        print("\n--- 正在执行计划 ---")

        for i, step in enumerate(plan):
            print(f"\n-> 正在执行步骤 {i+1}/{len(plan)}: {step}")

            prompt = EXECUTOR_PROMPT_TEMPLATE.format(
                question=question,
                plan=plan,
                history=history if history else "无",  # 如果是第一步，则历史为空
                current_step=step
            )

            messages = [{"role": "user", "content": prompt}]

            response_text = self.llm_client.think(messages=messages) or ""

            # 更新历史记录，为下一步做准备
            history += f"步骤 {i+1}: {step}\n结果: {response_text}\n\n"

            print(f"✅ 步骤 {i+1} 已完成，结果: {response_text}")

            # 保存步骤记录
            if session_path:
                record_manager.save_agent_step(session_path, f"execution_step_{i+1}", {
                    "step": step,
                    "step_number": i + 1,
                    "result": response_text,
                    "step_history": history
                }, i + 1)

        # 循环结束后，最后一步的响应就是最终答案
        final_answer = response_text
        return final_answer


class PlanAndSolveAgent:
    def __init__(self, llm_client: HelloAgentsLLM):
        """
        初始化智能体，同时创建规划器和执行器实例。
        """
        self.llm_client = llm_client
        self.planner = Planner(self.llm_client)
        self.executor = Executor(self.llm_client)
        self.session_start_time = None

    def run(self, question: str, save_record: bool = True):
        """
        运行智能体的完整流程:先规划，后执行。

        Args:
            question: 要回答的问题
            save_record: 是否保存记录到文件
        """
        # 创建会话记录
        session_path = None
        if save_record:
            session_path = record_manager.generate_session_folder("Plan-Solve", question[:50])
            self.session_start_time = datetime.now()

        print(f"\n--- 开始处理问题 ---\n问题: {question}")

        # 1. 调用规划器生成计划
        plan = self.planner.plan(question)

        # 保存规划结果
        if session_path:
            record_manager.save_agent_step(session_path, "planning", {
                "question": question,
                "plan": plan,
                "plan_steps": len(plan) if plan else 0
            })

        # 检查计划是否成功生成
        if not plan:
            print("\n--- 任务终止 --- \n无法生成有效的行动计划。")
            # 保存失败摘要
            if session_path:
                session_info = {
                    "agent_type": "Plan-Solve",
                    "task": question,
                    "total_steps": 0,
                    "success": False,
                    "final_result": "无法生成有效的行动计划",
                    "tools_used": [],
                    "duration_minutes": 0
                }
                record_manager.save_session_summary(session_path, session_info)
            return

        # 2. 调用执行器执行计划
        final_answer = self.executor.execute(question, plan, session_path)

        print(f"\n--- 任务完成 ---\n最终答案: {final_answer}")

        # 保存会话摘要
        if session_path:
            duration_minutes = 0
            if self.session_start_time:
                duration_minutes = (datetime.now() - self.session_start_time).total_seconds() / 60

            session_info = {
                "agent_type": "Plan-Solve",
                "task": question,
                "total_steps": len(plan) if plan else 0,
                "success": bool(final_answer),
                "final_result": final_answer,
                "tools_used": ["LLM_Planning", "LLM_Execution"],
                "duration_minutes": duration_minutes
            }
            record_manager.save_session_summary(session_path, session_info)

        return final_answer


# --- Plan-and-Solve Agent 使用示例 ---
if __name__ == '__main__':
    try:
        # 初始化组件
        llm_client = HelloAgentsLLM()

        # 创建并运行Plan-and-Solve智能体
        plan_solve_agent = PlanAndSolveAgent(llm_client)

        # 示例问题
        questions = [
            "一个水果店周一卖出了15个苹果。周二卖出的苹果数量是周一的两倍。周三卖出的数量比周二少了5个。请问这三天总共卖出了多少个苹果？",
            "小明有100元钱，他买了一本书花了35元，又买了一支笔花了8元，然后又买了一本笔记本花了12元。请问小明还剩下多少钱？",
            "计算从1加到100的总和。"
        ]

        for question in questions:
            print(f"\n{'='*60}")
            print(f"问题: {question}")
            print('='*60)
            answer = plan_solve_agent.run(question)
            if answer:
                print(f"\n✅ 问题解答完成: {answer}")
            print("\n")

    except ValueError as e:
        print(f"初始化错误: {e}")
    except Exception as e:
        print(f"运行时错误: {e}")