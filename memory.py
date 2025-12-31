from typing import List, Dict, Any, Optional

class Memory:
    """
    一个简单的短期记忆模块，用于存储智能体的行动与反思轨迹。
    """

    def __init__(self):
        """
        初始化一个空列表来存储所有记录。
        """
        self.records: List[Dict[str, Any]] = []

    def add_record(self, record_type: str, content: str):
        """
        向记忆中添加一条新记录。

        参数:
        - record_type (str): 记录的类型 ('execution' 或 'reflection')。
        - content (str): 记录的具体内容 (例如，生成的代码或反思的反馈)。
        """
        record = {"type": record_type, "content": content}
        self.records.append(record)
        print(f"📝 记忆已更新，新增一条 '{record_type}' 记录。")

    def get_trajectory(self) -> str:
        """
        将所有记忆记录格式化为一个连贯的字符串文本，用于构建提示词。
        """
        trajectory_parts = []
        for record in self.records:
            if record['type'] == 'execution':
                trajectory_parts.append(f"--- 上一轮尝试 (代码) ---\n{record['content']}")
            elif record['type'] == 'reflection':
                trajectory_parts.append(f"--- 评审员反馈 ---\n{record['content']}")

        return "\n\n".join(trajectory_parts)

    def get_last_execution(self) -> Optional[str]:
        """
        获取最近一次的执行结果 (例如，最新生成的代码)。
        如果不存在，则返回 None。
        """
        for record in reversed(self.records):
            if record['type'] == 'execution':
                return record['content']
        return None

    def get_all_records(self) -> List[Dict[str, Any]]:
        """
        获取所有记录的副本，用于调试或分析。
        """
        return self.records.copy()

    def clear(self):
        """
        清空所有记忆记录。
        """
        self.records.clear()
        print("🗑️ 记忆已清空。")

    def get_record_count(self) -> int:
        """
        获取记录总数。
        """
        return len(self.records)

    def get_records_by_type(self, record_type: str) -> List[Dict[str, Any]]:
        """
        根据类型获取记录。
        """
        return [record for record in self.records if record['type'] == record_type]


# --- Memory 使用示例 ---
if __name__ == '__main__':
    # 创建记忆实例
    memory = Memory()

    # 添加一些示例记录
    print("=== 添加示例记录 ===")
    memory.add_record("execution", """def find_primes(n):
    primes = []
    for num in range(2, n + 1):
        is_prime = True
        for i in range(2, int(num ** 0.5) + 1):
            if num % i == 0:
                is_prime = False
                break
        if is_prime:
            primes.append(num)
    return primes""")

    memory.add_record("reflection", """当前代码的时间复杂度为O(n * sqrt(n))。虽然对于较小的n值，这种实现是可以接受的，但当n非常大时，性能会显著下降。

主要瓶颈在于每个数都需要进行试除法检查，这导致了较高的时间开销。

建议使用埃拉托斯特尼筛法（Sieve of Eratosthenes），该算法的时间复杂度为O(n log(log n))，能够显著提高查找素数的效率。""")

    # 获取记忆轨迹
    print("\n=== 记忆轨迹 ===")
    trajectory = memory.get_trajectory()
    print(trajectory)

    # 获取最新的执行记录
    print("\n=== 最新执行记录 ===")
    last_execution = memory.get_last_execution()
    if last_execution:
        print("最新的代码尝试:")
        print(last_execution)
    else:
        print("没有找到执行记录")

    # 获取统计信息
    print("\n=== 记忆统计 ===")
    print(f"总记录数: {memory.get_record_count()}")
    execution_records = memory.get_records_by_type("execution")
    reflection_records = memory.get_records_by_type("reflection")
    print(f"执行记录数: {len(execution_records)}")
    print(f"反思记录数: {len(reflection_records)}")

    # 清空记忆
    print("\n=== 清空记忆 ===")
    memory.clear()
    print(f"清空后的记录数: {memory.get_record_count()}")