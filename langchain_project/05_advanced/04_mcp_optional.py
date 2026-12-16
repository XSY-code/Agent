"""
【第5部分·进阶控制】MCP（可选）

覆盖知识点：
- MCP：把外部 MCP 服务的工具接进 LangChain
- 需要额外包 langchain-mcp-adapters（可选）
- 无该包/无服务时本课安全跳过，不报崩

运行：python 05_advanced/04_mcp_optional.py
"""
from __future__ import annotations

import importlib.util
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))


def main() -> None:
    print(
        """
MCP（Model Context Protocol）概览：
1. 安装: pip install langchain-mcp-adapters
2. 连接到 MCP server（stdio / SSE 等）
3. 把远端 tools 转成 LangChain tools，再传给 create_agent

本课不强制连接真实 MCP server。
"""
    )
    spec = importlib.util.find_spec("langchain_mcp_adapters")
    if spec is None:
        print("未安装 langchain-mcp-adapters → 跳过实操（可选依赖）。")
        print("安装后可参考官方: docs.langchain.com 中 MCP 章节。")
        return

    print("已检测到 langchain_mcp_adapters。示例伪代码：")
    print(
        """
from langchain_mcp_adapters.client import MultiServerMCPClient
# client = MultiServerMCPClient({...})
# tools = await client.get_tools()
# agent = create_agent(model=..., tools=tools)
"""
    )


if __name__ == "__main__":
    main()
