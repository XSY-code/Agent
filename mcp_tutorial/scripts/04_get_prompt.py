"""
【实验 4】列出并获取 Prompts

覆盖知识点：
- prompts/list 发现模板
- prompts/get 填入参数后得到 messages
- Prompt 面向用户选择，Tools 面向模型调用

运行：python scripts/04_get_prompt.py
"""
from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from common.env import configure_stdio
from common.stdio_client import StdioMcpClient


def main() -> None:
    configure_stdio()
    print("=" * 60)
    print("实验 4：prompts/list 与 prompts/get")
    print("=" * 60)
    with StdioMcpClient() as client:
        client.initialize()
        listed = client.request("prompts/list")
        print("可用提示模板:")
        for prompt in listed["prompts"]:
            print(f"- {prompt['name']}: {prompt['description']}")
            print(f"  参数: {prompt.get('arguments')}")

        payload = client.request(
            "prompts/get",
            {
                "name": "incident_briefing",
                "arguments": {"incident_id": "INC-2026-1220"},
            },
        )
        print("-" * 60)
        print(payload.get("description"))
        for message in payload["messages"]:
            print(f"[{message['role']}]")
            print(message["content"]["text"])


if __name__ == "__main__":
    main()
