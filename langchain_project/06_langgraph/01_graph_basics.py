"""
【第6部分·LangGraph】图的基本概念

覆盖知识点：
- StateGraph 建图 → compile 后才能运行
- START / END
- 按「超级步」推进的直觉

运行：python 06_langgraph/01_graph_basics.py
（离线可跑）

"""
from __future__ import annotations

from typing import TypedDict

from langgraph.graph import END, START, StateGraph


class State(TypedDict):
    text: str


def shout(state: State) -> State:
    return {"text": state["text"].upper() + "!"}


def main() -> None:
    builder = StateGraph(State)
    builder.add_node("shout", shout)
    builder.add_edge(START, "shout")
    builder.add_edge("shout", END)
    app = builder.compile()

    print("输入 hello →", app.invoke({"text": "hello"}))
    print("提示：必须 compile()；未连接 START 的图无法合法运行。")


if __name__ == "__main__":
    main()
