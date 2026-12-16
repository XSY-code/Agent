"""
【第2部分·核心组件】智能体 create_agent

覆盖知识点：
- create_agent 核心参数：model / tools / system_prompt
- 可选：response_format / middleware / checkpointer（本课先点到，后几部分展开）
- 智能体状态主要是 messages 列表

运行：python 02_core/04_create_agent.py
"""
from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from langchain.agents import create_agent
from langchain.tools import tool

from common.model import get_chat_model, require_llm_or_explain
from common.paths import DATA_DIR


@tool
def list_sample_docs() -> str:
    """列出 data/sample_docs 下的文件名。"""
    d = DATA_DIR / "sample_docs"
    return "\n".join(sorted(p.name for p in d.iterdir()))


@tool
def read_sample_doc(name: str) -> str:
    """按文件名读取 data/sample_docs 中的文本。"""
    p = DATA_DIR / "sample_docs" / name
    if not p.is_file():
        return f"找不到文件: {name}"
    return p.read_text(encoding="utf-8")


def main() -> None:
    print("create_agent 常用参数:")
    print("  model, tools, system_prompt, middleware, response_format, checkpointer, store ...")

    if not require_llm_or_explain("02_core/04_create_agent"):
        return

    agent = create_agent(
        model=get_chat_model(temperature=0),
        tools=[list_sample_docs, read_sample_doc],
        system_prompt=(
            "你是文档助手。先 list_sample_docs，再按需 read_sample_doc。"
            "回答必须基于工具返回内容。"
        ),
    )

    result = agent.invoke(
        {
            "messages": [
                {
                    "role": "user",
                    "content": "sample_docs 里有哪些文件？请打开 company_policy.txt 并总结差旅酒店上限。",
                }
            ]
        }
    )

    print("\n消息条数:", len(result["messages"]))
    for i, m in enumerate(result["messages"]):
        print(f"[{i}] {m.type}: {str(getattr(m, 'content', ''))[:160]}")
        if getattr(m, "tool_calls", None):
            print("    tool_calls:", m.tool_calls)
    print("\n最终:", result["messages"][-1].content)


if __name__ == "__main__":
    main()
