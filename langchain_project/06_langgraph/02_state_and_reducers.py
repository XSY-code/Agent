"""
【第6部分·LangGraph】状态与 reducer

覆盖知识点：
- 用 schema 定义状态字段
- Annotated + reducer：列表追加而不是覆盖
- add_messages 对聊天消息的合并语义

运行：python 06_langgraph/02_state_and_reducers.py
"""
from __future__ import annotations

import operator
from typing import Annotated, TypedDict

from langchain.messages import AIMessage, HumanMessage
from langgraph.graph import END, START, StateGraph
from langgraph.graph.message import add_messages


class State(TypedDict):
    tags: Annotated[list[str], operator.add]
    messages: Annotated[list, add_messages]


def node_a(state: State) -> dict:
    return {
        "tags": ["a"],
        "messages": [HumanMessage("从 A 来")],
    }


def node_b(state: State) -> dict:
    return {
        "tags": ["b"],
        "messages": [AIMessage("从 B 回复")],
    }


def main() -> None:
    app = (
        StateGraph(State)
        .add_node("a", node_a)
        .add_node("b", node_b)
        .add_edge(START, "a")
        .add_edge("a", "b")
        .add_edge("b", END)
        .compile()
    )
    out = app.invoke({"tags": ["seed"], "messages": []})
    print("tags（应含 seed,a,b）:", out["tags"])
    print("messages 条数:", len(out["messages"]))
    for m in out["messages"]:
        print("-", m.type, m.content)


if __name__ == "__main__":
    main()
