from llm_client import HelloAgentsLLM
from memory import Memory
from record_manager import record_manager
from datetime import datetime

# 初始执行提示词模板
INITIAL_PROMPT_TEMPLATE = """
你是一位资深的Python程序员。请根据以下要求，编写一个Python函数。
你的代码必须包含完整的函数签名、文档字符串，并遵循PEP 8编码规范。

要求: {task}

请直接输出代码，不要包含任何额外的解释。
"""

# 反思提示词模板
REFLECT_PROMPT_TEMPLATE = """
你是一位极其严格的代码评审专家和资深算法工程师，对代码的性能有极致的要求。
你的任务是审查以下Python代码，并专注于找出其在<strong>算法效率</strong>上的主要瓶颈。

# 原始任务:
{task}

# 待审查的代码:
```python
{code}
```

请分析该代码的时间复杂度，并思考是否存在一种<strong>算法上更优</strong>的解决方案来显著提升性能。
如果存在，请清晰地指出当前算法的不足，并提出具体的、可行的改进算法建议（例如，使用筛法替代试除法）。
如果代码在算法层面已经达到最优，才能回答"无需改进"。

请直接输出你的反馈，不要包含任何额外的解释。
"""

# 优化提示词模板
REFINE_PROMPT_TEMPLATE = """
你是一位资深的Python程序员。你正在根据一位代码评审专家的反馈来优化你的代码。

# 原始任务:
{task}

# 你上一轮尝试的代码:
{last_code_attempt}

评审员的反馈：
{feedback}

请根据评审员的反馈，生成一个优化后的新版本代码。
你的代码必须包含完整的函数签名、文档字符串，并遵循PEP 8编码规范。
请直接输出优化后的代码，不要包含任何额外的解释。
"""


class ReflectionAgent:
    def __init__(self, llm_client: HelloAgentsLLM, max_iterations=3):
        self.llm_client = llm_client
        self.memory = Memory()
        self.max_iterations = max_iterations
        self.session_start_time = None

    def run(self, task: str, save_record: bool = True):
        print(f"\n--- 开始处理任务 ---\n任务: {task}")

        # 创建会话记录
        session_path = None
        if save_record:
            session_path = record_manager.generate_session_folder("Reflection", task[:50])
            self.session_start_time = datetime.now()

        # --- 1. 初始执行 ---
        print("\n--- 正在进行初始尝试 ---")
        initial_prompt = INITIAL_PROMPT_TEMPLATE.format(task=task)
        initial_code = self._get_llm_response(initial_prompt)
        self.memory.add_record("execution", initial_code)

        # 保存初始代码
        if session_path:
            record_manager.save_code_result(session_path, initial_code, 0)
            record_manager.save_agent_step(session_path, "initial_execution", {"code": initial_code})

        # --- 2. 迭代循环:反思与优化 ---
        completed_iterations = 0
        for i in range(self.max_iterations):
            print(f"\n--- 第 {i+1}/{self.max_iterations} 轮迭代 ---")

            # a. 反思
            print("\n-> 正在进行反思...")
            last_code = self.memory.get_last_execution()
            reflect_prompt = REFLECT_PROMPT_TEMPLATE.format(task=task, code=last_code)
            feedback = self._get_llm_response(reflect_prompt)
            self.memory.add_record("reflection", feedback)

            # 保存反思记录
            if session_path:
                record_manager.save_agent_step(session_path, f"reflection_iteration_{i+1}", {"feedback": feedback})

            # b. 检查是否需要停止
            if "无需改进" in feedback:
                print("\n✅ 反思认为代码已无需改进，任务完成。")
                completed_iterations = i + 1
                break

            # c. 优化
            print("\n-> 正在进行优化...")
            refine_prompt = REFINE_PROMPT_TEMPLATE.format(
                task=task,
                last_code_attempt=last_code,
                feedback=feedback
            )
            refined_code = self._get_llm_response(refine_prompt)
            self.memory.add_record("execution", refined_code)

            # 保存优化后的代码
            if session_path:
                record_manager.save_code_result(session_path, refined_code, i+1)
                record_manager.save_agent_step(session_path, f"optimization_iteration_{i+1}", {"code": refined_code})

            completed_iterations = i + 1

        final_code = self.memory.get_last_execution()
        print(f"\n--- 任务完成 ---\n最终生成的代码:\n```python\n{final_code}\n```")

        # 保存会话摘要
        if session_path:
            duration_minutes = 0
            if self.session_start_time:
                duration_minutes = (datetime.now() - self.session_start_time).total_seconds() / 60

            session_info = {
                "agent_type": "Reflection",
                "task": task,
                "total_steps": completed_iterations,
                "success": True,
                "final_result": final_code,
                "tools_used": ["LLM_Code_Generation", "LLM_Code_Review"],
                "duration_minutes": duration_minutes
            }
            record_manager.save_session_summary(session_path, session_info)

        return final_code

    def _get_llm_response(self, prompt: str) -> str:
        """一个辅助方法，用于调用LLM并获取完整的流式响应。"""
        messages = [{"role": "user", "content": prompt}]
        response_text = self.llm_client.think(messages=messages) or ""
        return response_text


# --- Reflection Agent 使用示例 ---
if __name__ == '__main__':
    try:
        # 初始化组件
        llm_client = HelloAgentsLLM()

        # 创建并运行Reflection智能体
        reflection_agent = ReflectionAgent(llm_client, max_iterations=3)

        # 示例任务
        tasks = [
            "编写一个Python函数，找出1到n之间所有的素数 (prime numbers)。",
            "编写一个Python函数，实现快速排序算法来对列表进行排序。",
            "编写一个Python函数，计算斐波那契数列的第n项（要求高效实现）。"
        ]

        for task in tasks:
            print(f"\n{'='*80}")
            print(f"任务: {task}")
            print('='*80)
            final_code = reflection_agent.run(task)
            if final_code:
                print(f"\n✅ 代码优化完成")
            print(f"\n{'='*80}\n")

    except ValueError as e:
        print(f"初始化错误: {e}")
    except Exception as e:
        print(f"运行时错误: {e}")