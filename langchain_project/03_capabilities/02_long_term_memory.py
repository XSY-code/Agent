"""
【第3部分·常用能力】长期记忆（store）

覆盖知识点：
- InMemoryStore 跨会话保存用户偏好等
- 与短期记忆区别：短期=当前对话线程；长期=跨 thread
- 工具内读写 store（演示结构；有 LLM 时走智能体）

运行：python 03_capabilities/02_long_term_memory.py
"""
from __future__ import annotations

import sys
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from langchain.agents import create_agent
from langchain.tools import ToolRuntime, tool
from langgraph.checkpoint.memory import InMemorySaver
from langgraph.store.memory import InMemoryStore

from common.model import get_chat_model, require_llm_or_explain


def demo_store_directly() -> None:
    store = InMemoryStore()
    namespace = ("users", "u001")
    store.put(namespace, "profile", {"name": "小明", "tone": "简洁"})
    item = store.get(namespace, "profile")
    print("直接读写 store:")
    print("  value =", item.value if item else None)
    print("  搜索:", list(store.search(namespace)))


@tool
def save_preference(key: str, value: str, runtime: ToolRuntime) -> str:
    """保存用户长期偏好到 store。key 如 tone/city。"""
    user_id = runtime.config.get("configurable", {}).get("user_id", "default")
    runtime.store.put(("users", user_id), key, {"value": value})
    return f"已保存 {key}={value} (user={user_id})"


@tool
def load_preference(key: str, runtime: ToolRuntime) -> str:
    """读取用户长期偏好。"""
    user_id = runtime.config.get("configurable", {}).get("user_id", "default")
    item = runtime.store.get(("users", user_id), key)
    if not item:
        return f"没有找到偏好: {key}"
    return f"{key}={item.value.get('value')}"


def main() -> None:
    print("长期记忆用 store；短期记忆用 checkpointer。\n")
    demo_store_directly()

    if not require_llm_or_explain("03_capabilities/02_long_term_memory"):
        return

    store = InMemoryStore()
    agent = create_agent(
        model=get_chat_model(temperature=0),
        tools=[save_preference, load_preference],
        system_prompt="用户要求记住偏好时调用 save_preference；询问偏好时调用 load_preference。",
        checkpointer=InMemorySaver(),
        store=store,
    )

    # 不同 thread_id，相同 user_id → 长期偏好仍在
    cfg_t1 = {"configurable": {"thread_id": "t1", "user_id": "u001"}}
    cfg_t2 = {"configurable": {"thread_id": "t2", "user_id": "u001"}}

    agent.invoke({"messages": [{"role": "user", "content": "请记住我喜欢简洁语气，tone=简洁"}]}, cfg_t1)
    r = agent.invoke({"messages": [{"role": "user", "content": "我的 tone 偏好是什么？"}]}, cfg_t2)
    print("\n跨 thread 读取长期偏好 →", r["messages"][-1].content)


if __name__ == "__main__":
    main()
