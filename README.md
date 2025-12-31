# 智能体经典范式构建项目

基于《Hello Agents》第四章内容，使用 GLM API 实现的三种经典智能体范式。

## 📁 项目结构

```
agent/
├── .env                    # 环境变量配置文件
├── requirements.txt        # Python 依赖包
├── README.md              # 项目说明文档
├── llm_client.py          # LLM 客户端封装
├── tool_executor.py       # 工具执行器
├── memory.py              # 记忆模块
├── react_agent.py         # ReAct 智能体实现
├── plan_solve_agent.py    # Plan-and-Solve 智能体实现
├── reflection_agent.py    # Reflection 智能体实现
└── examples.py            # 演示脚本
```

## 🚀 快速开始

### 1. 安装依赖

```bash
pip install -r requirements.txt
```

### 2. 配置 API 密钥

已为您配置好 `.env` 文件，包含：
- GLM API 密钥：`6f9131b6769c496d973c5a9d1666f989.5NaK46sNIiYB4nWy`
- 模型：`glm-4.5-flash`
- API 端点：`https://open.bigmodel.cn/api/paas/v4`

### 3. 运行演示

```bash
python examples.py
```

## 🤖 三种智能体范式

### 1. ReAct (Reasoning and Acting)

**特点**：思考-行动-观察的动态循环

**适用场景**：
- 需要外部知识的任务
- 需要精确计算的任务
- 需要与API交互的任务

**核心流程**：
```
Thought → Action → Observation → Thought → ...
```

**文件**：[`react_agent.py`](react_agent.py)

### 2. Plan-and-Solve

**特点**：先规划后执行的两阶段模式

**适用场景**：
- 多步数学应用题
- 结构化的报告撰写
- 需要整合多个信息源的任务

**核心流程**：
```
规划阶段 → 执行阶段
```

**文件**：[`plan_solve_agent.py`](plan_solve_agent.py)

### 3. Reflection

**特点**：执行-反思-优化的迭代循环

**适用场景**：
- 代码生成与优化
- 需要高质量输出的任务
- 对准确性要求极高的场景

**核心流程**：
```
执行 → 反思 → 优化 → 执行 → ...
```

**文件**：[`reflection_agent.py`](reflection_agent.py)

## 📚 核心组件

### LLM 客户端 ([`llm_client.py`](llm_client.py))
- 封装了与 GLM API 的交互
- 支持流式响应
- 统一的模型调用接口

### 工具执行器 ([`tool_executor.py`](tool_executor.py))
- 管理和执行各种工具
- 内置搜索、计算器、天气查询等工具
- 支持自定义工具注册

### 记忆模块 ([`memory.py`](memory.py))
- 存储智能体的行动与反思轨迹
- 支持 Reflection 范式的迭代优化
- 提供记忆记录的管理功能

## 💡 使用示例

### 单独使用 ReAct 智能体

```python
from llm_client import HelloAgentsLLM
from tool_executor import ToolExecutor, search, calculator
from react_agent import ReActAgent

# 初始化
llm = HelloAgentsLLM()
tool_executor = ToolExecutor()
tool_executor.registerTool("Search", "搜索引擎", search)
tool_executor.registerTool("Calculator", "计算器", calculator)

# 创建智能体
agent = ReActAgent(llm, tool_executor)

# 运行
answer = agent.run("华为最新的手机是什么？")
```

### 单独使用 Plan-and-Solve 智能体

```python
from llm_client import HelloAgentsLLM
from plan_solve_agent import PlanAndSolveAgent

# 初始化
llm = HelloAgentsLLM()
agent = PlanAndSolveAgent(llm)

# 运行
answer = agent.run("一个水果店周一卖了15个苹果，周二卖了30个，周三卖了25个，总共卖了多少？")
```

### 单独使用 Reflection 智能体

```python
from llm_client import HelloAgentsLLM
from reflection_agent import ReflectionAgent

# 初始化
llm = HelloAgentsLLM()
agent = ReflectionAgent(llm, max_iterations=3)

# 运行
code = agent.run("编写一个找出1到n之间所有素数的Python函数")
```

## 🛠️ 扩展功能

### 添加自定义工具

```python
def my_custom_tool(input_text):
    # 你的工具逻辑
    return f"处理结果: {input_text}"

# 注册工具
tool_executor.registerTool("MyTool", "我的自定义工具描述", my_custom_tool)
```

### 配置不同的模型

```python
# 在 .env 文件中修改
LLM_MODEL_ID="glm-4"
LLM_BASE_URL="https://open.bigmodel.cn/api/paas/v4"

# 或者在代码中指定
llm = HelloAgentsLLM(
    model="glm-4",
    baseUrl="https://open.bigmodel.cn/api/paas/v4"
)
```

## 🔧 配置说明

### 环境变量

| 变量名 | 说明 | 默认值 |
|--------|------|--------|
| `LLM_API_KEY` | GLM API 密钥 | 已配置 |
| `LLM_MODEL_ID` | 使用的模型ID | `glm-4.5-flash` |
| `LLM_BASE_URL` | API 端点 | `https://open.bigmodel.cn/api/paas/v4` |
| `LLM_TIMEOUT` | 请求超时时间(秒) | `60` |

### 可选配置

如果需要真实的搜索功能，可以配置 SerpApi：

```bash
# 在 .env 文件中添加
SERPAPI_API_KEY="your_serpapi_key"
```

然后安装依赖：

```bash
pip install google-search-results
```

## 📊 范式对比

| 范式 | 优势 | 劣势 | 适用场景 |
|------|------|------|----------|
| **ReAct** | 动态适应、可解释性强 | 效率较低、可能陷入循环 | 探索性任务、需要外部工具 |
| **Plan-and-Solve** | 结构稳定、目标明确 | 缺乏动态调整能力 | 逻辑确定的任务、多步推理 |
| **Reflection** | 质量高、自我优化 | 成本高、耗时长 | 对质量要求极高的任务 |

## 🤝 贡献

欢迎提交 Issue 和 Pull Request！

## 📄 许可证

MIT License

## 🔗 相关链接

- [GLM API 文档](https://open.bigmodel.cn/dev/api)
- [《Hello Agents》教程](https://datawhalechina.github.io/handy-multi-agent/)
- [OpenAI Python SDK](https://github.com/openai/openai-python)