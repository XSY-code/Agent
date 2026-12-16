"""
【第6部分·LangGraph】持久化

覆盖知识点：
- checkpointer 按 thread_id 保存每一步
- SqliteSaver 落盘；内存版重启丢失
- store 保存跨会话数据（与第3部分呼应）

运行：python 06_langgraph/05_persistence.py
"""
from __future__ import annotations

import sys
from pathlib import Path
from typing import Annotated, TypedDict

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

import operator

from langgraph.checkpoint.memory import InMemorySaver
from langgraph.checkpoint.sqlite import SqliteSaver
from langgraph.graph import END, START, StateGraph
from langgraph.store.memory import InMemoryStore


class State(TypedDict):
    values: Annotated[list[int], operator.add]


def add_one(state: State) -> dict:
    last = state["values"][-1] if state["values"] else 0
    return {"values": [last + 1]}


def main() -> None:
    # 1) 内存 checkpointer
    mem = InMemorySaver()
    app = (
        StateGraph(State)
        .add_node("add_one", add_one)
        .add_edge(START, "add_one")
        .add_edge("add_one", END)
        .compile(checkpointer=mem)
    )
    cfg = {"configurable": {"thread_id": "t-mem"}}
    print("mem1", app.invoke({"values": [10]}, cfg))
    print("mem2", app.invoke({"values": []}, cfg))  # 继续同一线程

    # 2) sqlite checkpointer
    db = ROOT / "data" / "lg_checkpoints.sqlite"
    db.parent.mkdir(parents=True, exist_ok=True)
    if db.exists():
        db.unlink()
    with SqliteSaver.from_conn_string(str(db)) as cp:
        app2 = (
            StateGraph(State)
            .add_node("add_one", add_one)
            .add_edge(START, "add_one")
            .add_edge("add_one", END)
            .compile(checkpointer=cp)
        )
        cfg2 = {"configurable": {"thread_id": "t-sqlite"}}
        print("sqlite1", app2.invoke({"values": [1]}, cfg2))
        print("sqlite2", app2.invoke({"values": []}, cfg2))
        print("sqlite 文件:", db)

    # 3) store
    store = InMemoryStore()
    store.put(("ns",), "k", {"v": 1})
    print("store.get:", store.get(("ns",), "k").value)


if __name__ == "__main__":
    main()
