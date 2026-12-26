"""
【实验 5】区分协议错误和工具执行错误

覆盖知识点：
- 未知工具走 JSON-RPC error
- 业务失败走 isError: true，方便模型改参重试
- 未知资源走 Resource not found

运行：python scripts/05_error_paths.py
"""
from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from common.env import configure_stdio
from common.stdio_client import McpError, StdioMcpClient


def main() -> None:
    configure_stdio()
    print("=" * 60)
    print("实验 5：两类错误")
    print("=" * 60)
    with StdioMcpClient() as client:
        client.initialize()

        missing = client.request(
            "tools/call",
            {"name": "get_incident", "arguments": {"incident_id": "INC-0000"}},
        )
        print("1) 业务失败，仍是成功的 JSON-RPC result：")
        print("   isError:", missing.get("isError"))
        print("   text:", missing["content"][0]["text"])

        print("2) 未知工具，走协议错误：")
        try:
            client.request(
                "tools/call",
                {"name": "not_a_tool", "arguments": {}},
            )
        except McpError as exc:
            print("  ", exc)

        print("3) 未知资源，走协议错误：")
        try:
            client.request("resources/read", {"uri": "xinghe://docs/missing"})
        except McpError as exc:
            print("  ", exc)


if __name__ == "__main__":
    main()
