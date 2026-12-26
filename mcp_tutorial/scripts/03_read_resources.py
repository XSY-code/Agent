"""
【实验 3】列出并读取 Resources

覆盖知识点：
- resources/list 返回 URI、名称、MIME
- resources/read 按 URI 取正文
- Resource 面向“读上下文”，Tool 面向“做动作”

运行：python scripts/03_read_resources.py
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
    print("实验 3：resources/list 与 resources/read")
    print("=" * 60)
    with StdioMcpClient() as client:
        client.initialize()
        listed = client.request("resources/list")
        print("可用资源:")
        for item in listed["resources"]:
            print(f"- {item['uri']}  {item['name']}  ({item['mimeType']})")

        uri = "xinghe://docs/policy"
        payload = client.request("resources/read", {"uri": uri})
        print("-" * 60)
        print("读取", uri)
        for block in payload["contents"]:
            print(block["text"])


if __name__ == "__main__":
    main()
