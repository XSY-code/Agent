"""
【第1部分·入门基础】第一次调用智能体

覆盖知识点：
- invoke 传入 {"messages": [...]} 结构
- 从返回结果取出最后一条回复 / 观察中间工具调用消息
- 用 create_agent 组装模型、工具、系统提示词

运行：python 01_basics/02_first_agent_invoke.py
需要：父目录 .env 中的 LLM_* 配置
"""
from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from langchain.agents import create_agent

from common.model import get_chat_model, require_llm_or_explain


def get_weather(city: str) -> str:
    """查询指定城市的天气（示例工具，返回固定文案）。"""
    return f"{city}：晴，气温 22°C（示例数据）"


def main() -> None:
    if not require_llm_or_explain("01_basics/02_first_agent_invoke"):
        print("仍可阅读本文件，了解 create_agent / invoke 的写法。")
        return

    agent = create_agent(
        model=get_chat_model(),
        tools=[get_weather],
        system_prompt="你是助教。回答天气问题时必须调用 get_weather 工具，不要编造。",
    )

    result = agent.invoke(
        {"messages": [{"role": "user", "content": "杭州今天天气怎么样？"}]}
    )

    print("=" * 60)
    print("完整消息轨迹（理解智能体如何调用工具）：")
    print("=" * 60)
    for i, msg in enumerate(result["messages"]):
        role = getattr(msg, "type", type(msg).__name__)
        content = getattr(msg, "content", str(msg))
        tool_calls = getattr(msg, "tool_calls", None)
        print(f"\n[{i}] type={role}")
        print(f"    content={content!r}"[:300])
        if tool_calls:
            print(f"    tool_calls={tool_calls}")

    last = result["messages"][-1]
    print("\n" + "=" * 60)
    print("最终回复:")
    print(getattr(last, "content", last))
    if hasattr(last, "content_blocks"):
        print("content_blocks:", last.content_blocks)


if __name__ == "__main__":
    main()
