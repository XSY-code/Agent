"""
【实验 2】发现并调用 Tools

覆盖知识点：
- tools/list 拿到 name、description、inputSchema
- tools/call 按 schema 传参
- 工具结果是 content 数组

运行：python scripts/02_list_and_call_tools.py
"""
from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from common.env import configure_stdio
from common.stdio_client import StdioMcpClient


def show_tool_result(title: str, payload: dict) -> None:
    print("-" * 60)
    print(title)
    print("isError:", payload.get("isError", False))
    for item in payload.get("content", []):
        print(item.get("text", item))


def main() -> None:
    configure_stdio()
    print("=" * 60)
    print("实验 2：tools/list 与 tools/call")
    print("=" * 60)
    with StdioMcpClient() as client:
        client.initialize()
        listed = client.request("tools/list")
        print("可用工具:")
        for tool in listed["tools"]:
            required = tool["inputSchema"].get("required", [])
            print(f"- {tool['name']}: {tool['description']}")
            print(f"  必填参数: {required}")

        search = client.request(
            "tools/call",
            {"name": "search_notes", "arguments": {"keyword": "赵敏"}},
        )
        show_tool_result("search_notes(赵敏)", search)

        incident = client.request(
            "tools/call",
            {"name": "get_incident", "arguments": {"incident_id": "INC-2026-1220"}},
        )
        show_tool_result("get_incident(INC-2026-1220)", incident)

        approver = client.request(
            "tools/call",
            {"name": "who_approves", "arguments": {"case_type": "emergency_purchase"}},
        )
        show_tool_result("who_approves(emergency_purchase)", approver)


if __name__ == "__main__":
    main()
