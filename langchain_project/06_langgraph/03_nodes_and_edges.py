"""
【第6部分·LangGraph】节点与边

覆盖知识点：
- 节点：接收状态，返回更新；最好可幂等
- 普通边 vs 条件边 vs 条件入口
- START / END 特殊节点

运行：python 06_langgraph/03_nodes_and_edges.py
"""
from __future__ import annotations

from typing import Literal, TypedDict

from langgraph.graph import END, START, StateGraph


class State(TypedDict):
    n: int
    path: str


def inc(state: State) -> State:
    return {"n": state["n"] + 1, "path": state.get("path", "") + "→inc"}


def even_sink(state: State) -> State:
    return {"n": state["n"], "path": state["path"] + "→even"}


def odd_sink(state: State) -> State:
    return {"n": state["n"], "path": state["path"] + "→odd"}


def branch(state: State) -> Literal["even_sink", "odd_sink"]:
    return "even_sink" if state["n"] % 2 == 0 else "odd_sink"


def main() -> None:
    app = (
        StateGraph(State)
        .add_node("inc", inc)
        .add_node("even_sink", even_sink)
        .add_node("odd_sink", odd_sink)
        .add_edge(START, "inc")
        .add_conditional_edges("inc", branch)
        .add_edge("even_sink", END)
        .add_edge("odd_sink", END)
        .compile()
    )
    for n in (1, 2):
        print(app.invoke({"n": n, "path": "start"}))


if __name__ == "__main__":
    main()
