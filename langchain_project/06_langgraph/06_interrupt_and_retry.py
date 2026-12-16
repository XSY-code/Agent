"""
【第6部分·LangGraph】中断、回溯与容错

覆盖知识点：
- interrupt 暂停图执行
- 用 Command(resume=...) 恢复
- 节点重试 / 递归次数上限的概念
- time travel（获取历史状态）思路

运行：python 06_langgraph/06_interrupt_and_retry.py
"""
from __future__ import annotations

from typing import TypedDict

from langgraph.checkpoint.memory import InMemorySaver
from langgraph.graph import END, START, StateGraph
from langgraph.types import Command, interrupt


class State(TypedDict):
    draft: str
    approved: bool
    final: str


def draft_node(state: State) -> dict:
    return {"draft": state.get("draft") or "这是待审批草稿"}


def approval_node(state: State) -> dict:
    # 暂停，把 draft 展示给「人」
    decision = interrupt({"please_review": state["draft"]})
    # decision 期望为 {"approved": bool, "note": str}
    approved = bool(decision.get("approved"))
    note = decision.get("note", "")
    return {
        "approved": approved,
        "final": state["draft"] + (f"（{note}）" if note else ""),
    }


def main() -> None:
    app = (
        StateGraph(State)
        .add_node("draft", draft_node)
        .add_node("approval", approval_node)
        .add_edge(START, "draft")
        .add_edge("draft", "approval")
        .add_edge("approval", END)
        .compile(checkpointer=InMemorySaver())
    )
    cfg = {"configurable": {"thread_id": "review-1"}}

    r1 = app.invoke({"draft": "", "approved": False, "final": ""}, cfg)
    print("第一次（应含中断）:", r1)

    r2 = app.invoke(Command(resume={"approved": True, "note": "LGTM"}), cfg)
    print("恢复后:", r2)

    # 历史状态（time travel 入口）
    history = list(app.get_state_history(cfg))
    print("历史快照数:", len(history))
    if history:
        print("最新 next:", history[0].next, "values keys:", list(history[0].values.keys()))

    print(
        """
容错提示：
- 给节点配置 retry 策略（依版本 API：RetryPolicy）
- compile 时可设 recursion_limit，防止死循环
"""
    )


if __name__ == "__main__":
    main()
