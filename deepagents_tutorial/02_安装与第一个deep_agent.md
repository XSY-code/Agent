# 第 2 课：安装与第一个 deep agent

## 本课目标

- 安装 `deepagents`，确认模型支持 tool calling。
- 用 `create_deep_agent` 创建智能体，并用 `invoke` 跑通一轮对话。
- 知道默认情况下智能体已经带上了哪些内置能力。

## 2.1 安装

```powershell
python -m pip install deepagents
```

Deep Agents 建立在本仓库已经在用的 LangChain / LangGraph 之上。本机 `langchain_project/requirements.txt` 里已有 `langchain`、`langgraph`、`langchain-deepseek`。新增的主要是 `deepagents` 包。

模型侧要求只有一条：**必须支持 tool calling（工具调用）**。DeepSeek Chat 支持工具调用，可以继续用。

密钥继续放在 `D:\code\Agent\.env`：

```
LLM_API_BASE=https://api.deepseek.com
LLM_API_KEY=你的密钥
LLM_MODEL=deepseek-chat
```

不要把密钥写进教程代码或提交到仓库。

## 2.2 最小示例

官方快速开始用 `provider:model` 字符串。本仓库已经用 `ChatDeepSeek` 初始化模型，把实例传给 `create_deep_agent` 即可：

```python
from dotenv import load_dotenv
from langchain_deepseek import ChatDeepSeek
from deepagents import create_deep_agent
import os

load_dotenv(r"D:\code\Agent\.env")

model = ChatDeepSeek(
    model=os.environ["LLM_MODEL"],
    api_key=os.environ["LLM_API_KEY"],
    api_base=os.environ["LLM_API_BASE"],
)

def get_weather(city: str) -> str:
    """查询指定城市的天气。"""
    return f"{city} 今天晴，22°C"

agent = create_deep_agent(
    model=model,
    tools=[get_weather],
    system_prompt="你是助手。需要天气时必须调用 get_weather，不要编造。",
)

result = agent.invoke(
    {"messages": [{"role": "user", "content": "上海天气怎么样？"}]}
)
print(result["messages"][-1].content)
```

这段代码和 `langchain_project/01_basics/02_first_agent_invoke.py` 很像。差别在于：`create_deep_agent` 会额外挂上文件系统工具、默认子智能体、摘要中间件等。即使你只传了一个天气工具，模型也能看到 `read_file`、`task` 这些内置工具。

## 2.3 invoke 的输入和输出

输入仍然是消息列表：

```python
{"messages": [{"role": "user", "content": "上海天气怎么样？"}]}
```

输出是一个状态字典。最终回复通常取：

```python
result["messages"][-1].content
```

如果配置了 `response_format`，结构化结果在 `result["structured_response"]`，第 3 课再讲。

多轮对话需要 checkpointer 和 `thread_id`，和 LangChain 短期记忆相同：

```python
from langgraph.checkpoint.memory import InMemorySaver

agent = create_deep_agent(
    model=model,
    tools=[get_weather],
    checkpointer=InMemorySaver(),
)

config = {"configurable": {"thread_id": "demo-1"}}
agent.invoke({"messages": [{"role": "user", "content": "我在上海"}]}, config=config)
agent.invoke({"messages": [{"role": "user", "content": "刚才那个城市天气如何？"}]}, config=config)
```

人工介入（HITL）也要求传入 checkpointer，第 9 课再展开。

## 2.4 默认已经带上的能力

只传 `model` 时，Deep Agents 通常已经具备：

1. 文件系统工具：`ls`、`read_file`、`write_file`、`edit_file`、`glob`、`grep`，以及后端支持时的 `delete`。
2. 默认子智能体 `general-purpose`，主智能体通过 `task` 工具委派。
3. 对话过长时的自动摘要。
4. 大工具结果卸载到虚拟文件系统。

默认 backend 是 `StateBackend`：文件存在当前 thread 的图状态里，同一 `thread_id` 内可继续用，换 thread 就看不到。

任务清单工具 `write_todos` **默认不开启**。需要时再传入 `TodoListMiddleware`，见第 8 课。

## 2.5 跑起来之后智能体通常会做什么

以官方研究助手为例，一次任务里它常常会：

1. 调用你提供的搜索或其他业务工具收集信息。
2. 结果太大时用 `write_file` 存起来，需要时再 `read_file`。
3. 子任务较重时调用 `task`，交给子智能体。
4. 把发现汇总成最终回答。

学习阶段先观察两件事：最终回复是否调用了你的工具；消息列表里是否出现了工具消息。需要看完整过程时，用第 9 课的流式输出，或打开 LangSmith tracing。

可选的 LangSmith 环境变量（与 `langchain_project` 相同）：

```
LANGSMITH_TRACING=true
LANGSMITH_API_KEY=你的密钥
```

## 2.6 和本仓库的对照

- 模型加载继续对齐 `langchain_project/common/model.py`，不要另起一套密钥读取逻辑。
- `invoke` 的 messages 结构见 `langchain_project/01_basics/02_first_agent_invoke.py`。
- 本课示例可以先存成临时脚本运行；确认 `deepagents` 安装成功后再进入后续课程。

## 小结

- 安装 `deepagents`，模型必须支持工具调用。
- `create_deep_agent(model=..., tools=..., system_prompt=...)` 就能跑通最小智能体。
- 本仓库把 `ChatDeepSeek` 实例传给 `model=`。
- 默认已包含文件系统、子智能体和上下文压缩；`write_todos` 需要另外打开。

## 小练习

1. 安装 `deepagents`，运行本课最小示例，确认天气问题会触发 `get_weather`。
2. 给示例再加一个「当前日期」工具，问「上海天气和今天日期」，观察是否两个工具都被调用。
3. 打印 `result["messages"]` 里每条消息的类型，找出工具调用和工具结果分别在哪几条。
