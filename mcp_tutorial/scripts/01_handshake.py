"""
【实验 1】完成 MCP 握手

覆盖知识点：
- Host 拉起 stdio 服务器
- initialize 交换协议版本和能力
- notifications/initialized 之后才能进入运行阶段

运行：python scripts/01_handshake.py
加 --echo 可打印原始 JSON-RPC 消息。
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
    echo = "--echo" in sys.argv
    print("=" * 60)
    print("实验 1：initialize 握手")
    print("=" * 60)
    with StdioMcpClient(echo=echo) as client:
        result = client.initialize()
        print("协议版本:", result.get("protocolVersion"))
        print("服务器:", result.get("serverInfo"))
        print("能力:", result.get("capabilities"))
        print("说明:", result.get("instructions"))
        ping = client.request("ping")
        print("ping:", ping)
    print("握手完成。服务器已随客户端关闭。")


if __name__ == "__main__":
    main()
