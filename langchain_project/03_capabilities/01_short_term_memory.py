"""
【第3部分·常用能力】短期记忆（checkpointer + thread_id）

覆盖知识点：
- InMemorySaver 作为 checkpointer
- configurable.thread_id 区分会话
- 同 thread 记住前文；换 thread 不记得
- 生产环境可换 Sqlite/Postgres 等（本课用内存 + 点到 sqlite）
- 对话过长时的思路：裁剪 / 删除 / 摘要（摘要中间件在 05_middleware）

运行：python 03_capabilities/01_short_term_memory.py
"""
from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from langchain.agents import create_agent
from langgraph.checkpoint.memory import InMemorySaver

from common.model import get_chat_model, require_llm_or_explain


def main() -> None:
    print("短期记忆 = checkpointer 按 thread_id 保存消息状态。\n")
    if not require_llm_or_explain("03_capabilities/01_short_term_memory"):
        return

    agent = create_agent(
        model=get_chat_model(temperature=0),
        tools=[],
        system_prompt="你是简洁助手。用一句话回答。",
        checkpointer=InMemorySaver(),
    )

    cfg1 = {"configurable": {"thread_id": "user-A"}}
    cfg2 = {"configurable": {"thread_id": "user-B"}}

    r1 = agent.invoke({"messages": [{"role": "user", "content": "我叫小明，记住我的名字。"}]}, cfg1)
    print("A-1:", r1["messages"][-1].content)

    r2 = agent.invoke({"messages": [{"role": "user", "content": "我叫什么？"}]}, cfg1)
    print("A-2（同 thread，应记得）:", r2["messages"][-1].content)

    r3 = agent.invoke({"messages": [{"role": "user", "content": "我叫什么？"}]}, cfg2)
    print("B-1（不同 thread，不应记得小明）:", r3["messages"][-1].content)

    print(
        """
扩展：
- from langgraph.checkpoint.sqlite import SqliteSaver
- with SqliteSaver.from_conn_string("checkpoints.sqlite") as cp: ...
内存 checkpointer 进程退出即丢失。
"""
    )


if __name__ == "__main__":
    main()
