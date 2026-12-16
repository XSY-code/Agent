"""
【第3部分·常用能力】流式输出

覆盖知识点：
- stream 模式：updates / messages / custom
- 可组合多种模式
- 观察工具调用过程与最终 token 流

运行：python 03_capabilities/04_streaming.py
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
def multiply(a: int, b: int) -> int:
    """计算 a * b。"""
    return a * b


def main() -> None:
    if not require_llm_or_explain("03_capabilities/04_streaming"):
        print("离线记住：stream(input, stream_mode=['updates','messages'])")
        return

    agent = create_agent(
        model=get_chat_model(temperature=0),
        tools=[multiply],
        system_prompt="数学题必须调用 multiply。",
    )

    inputs = {"messages": [{"role": "user", "content": "3 乘以 7 等于多少？"}]}

    print("=" * 60)
    print("stream_mode='updates' → 每步状态增量")
    print("=" * 60)
    for upd in agent.stream(inputs, stream_mode="updates"):
        print(upd)

    print("\n" + "=" * 60)
    print("stream_mode='messages' → 模型 token 流")
    print("=" * 60)
    for item in agent.stream(inputs, stream_mode="messages"):
        # item 通常是 (message_chunk, metadata)
        print(item)

    print("\n" + "=" * 60)
    print("组合模式 stream_mode=['updates','messages']")
    print("=" * 60)
    for item in agent.stream(inputs, stream_mode=["updates", "messages"]):
        print(item)


if __name__ == "__main__":
    main()
