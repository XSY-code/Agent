"""
【第5部分·进阶控制】上下文工程

覆盖知识点：
- 智能体出错常因上下文不对
- 可控内容：系统提示词、消息、工具、模型、返回格式
- 区分：模型可见上下文 / 工具可读写上下文 / 调用前后处理（摘要等）

运行：python 05_advanced/01_context_engineering.py
"""
from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from langchain.agents import create_agent
from langchain.tools import tool

from common.model import get_chat_model, require_llm_or_explain


@tool
def lookup_fact(topic: str) -> str:
    """返回关于 topic 的一条内部事实（模拟知识库）。"""
    data = {
        "langchain": "create_agent 用于快速创建工具调用智能体。",
        "langgraph": "StateGraph 用节点和边描述流程。",
    }
    key = topic.lower()
    if key in data:
        return data[key]
    # 模型传入的可能是一整句话，例如 "LangGraph 是什么"，按包含关系再匹配一次
    for name, fact in data.items():
        if name in key:
            return fact
    return "知识库无此条目"


def main() -> None:
    print(
        """
上下文工程清单：
1. system_prompt 是否约束了角色与引用工具的规则？
2. messages 是否太长/有噪声？是否需要裁剪或摘要？
3. tools 是否过多导致选错？能否按场景动态筛选？
4. model 是否匹配任务（温度、能力）？
5. response_format 是否需要结构化？
"""
    )

    good_prompt = (
        "你是框架助教。回答前必须调用 lookup_fact。"
        "只能根据工具结果回答；工具没有的信息就说不知道。"
    )
    bad_prompt = "随便聊聊，想到什么说什么。"

    if not require_llm_or_explain("05_advanced/01_context_engineering"):
        print("好提示词示例:\n", good_prompt)
        return

    q = "LangGraph 是什么？请依据工具。"
    for name, prompt in [("坏上下文", bad_prompt), ("好上下文", good_prompt)]:
        agent = create_agent(
            model=get_chat_model(temperature=0),
            tools=[lookup_fact],
            system_prompt=prompt,
        )
        result = agent.invoke({"messages": [{"role": "user", "content": q}]})
        print(f"\n=== {name} ===")
        print("工具调用次数相关消息:", [m.type for m in result["messages"]])
        print("最终:", result["messages"][-1].content)


if __name__ == "__main__":
    main()
