"""
【第2部分·核心组件】消息（Messages）

覆盖知识点：
- System / Human / AI / Tool 四种消息角色
- 消息对象写法 vs dict 写法
- content_blocks 概念（结构化内容块）
- 多模态：图片等内容可放进 content 列表（此处仅演示结构，不强制调模型）

运行：python 02_core/02_messages.py
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from langchain.messages import AIMessage, HumanMessage, SystemMessage, ToolMessage


def main() -> None:
    print("=" * 60)
    print("1) 四种消息对象")
    print("=" * 60)
    system = SystemMessage("你是严谨的助教。")
    human = HumanMessage("杭州天气？")
    ai = AIMessage(
        content="",
        tool_calls=[
            {
                "id": "call_1",
                "name": "get_weather",
                "args": {"city": "杭州"},
            }
        ],
    )
    tool = ToolMessage(content="杭州：晴 22°C", tool_call_id="call_1")

    for m in (system, human, ai, tool):
        print(f"- type={m.type:8} content={m.content!r} extra={getattr(m, 'tool_calls', None) or getattr(m, 'tool_call_id', None)}")

    print("\n" + "=" * 60)
    print("2) 等价的 dict 写法（create_agent.invoke 常用）")
    print("=" * 60)
    as_dicts = [
        {"role": "system", "content": "你是严谨的助教。"},
        {"role": "user", "content": "杭州天气？"},
        {
            "role": "assistant",
            "content": "",
            "tool_calls": [
                {"id": "call_1", "name": "get_weather", "args": {"city": "杭州"}}
            ],
        },
        {"role": "tool", "content": "杭州：晴 22°C", "tool_call_id": "call_1"},
    ]
    print(json.dumps(as_dicts, ensure_ascii=False, indent=2))

    print("\n" + "=" * 60)
    print("3) 多模态 content 列表示意（不必真有图片文件）")
    print("=" * 60)
    multimodal = HumanMessage(
        content=[
            {"type": "text", "text": "请描述这张图"},
            {
                "type": "image_url",
                "image_url": {"url": "https://example.com/demo.png"},
            },
        ]
    )
    print("HumanMessage.content 可以是 list，包含 text / image_url 等块:")
    print(multimodal.content)

    print("\n提示：真正跑通工具循环时，AIMessage.tool_calls 与 ToolMessage.tool_call_id 必须对应。")


if __name__ == "__main__":
    main()
