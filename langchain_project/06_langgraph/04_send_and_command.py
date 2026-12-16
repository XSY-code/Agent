"""
【第6部分·LangGraph】Send 与 Command

覆盖知识点：
- Send：把任务分发给多个并行节点（map-reduce 风格）
- Command：同时更新状态并指定下一步

运行：python 06_langgraph/04_send_and_command.py
"""
from __future__ import annotations

import operator
from typing import Annotated, TypedDict

from langgraph.graph import END, START, StateGraph
from langgraph.types import Command, Send


class State(TypedDict):
    items: list[str]
    results: Annotated[list[str], operator.add]


class WorkerState(TypedDict):
    item: str
    results: Annotated[list[str], operator.add]


def fan_out(state: State):
    return [Send("worker", {"item": x}) for x in state["items"]]


def worker(state: WorkerState) -> dict:
    item = state["item"]
    return {"results": [f"processed:{item}"]}


def decide(state: dict) -> Command:
    return Command(update={"results": ["done_marker"]}, goto=END)


def main() -> None:
    g1 = StateGraph(State)
    g1.add_node("worker", worker)
    g1.add_conditional_edges(START, fan_out, ["worker"])
    g1.add_edge("worker", END)
    app1 = g1.compile()
    out1 = app1.invoke({"items": ["a", "b", "c"], "results": []})
    print("Send 并行:", out1)
    print("results 应含 processed:a/b/c 各一次:", out1["results"])

    class S2(TypedDict):
        results: Annotated[list[str], operator.add]

    g2 = StateGraph(S2)
    g2.add_node("decide", decide)
    g2.add_edge(START, "decide")
    app2 = g2.compile()
    print("Command:", app2.invoke({"results": ["seed"]}))


if __name__ == "__main__":
    main()
