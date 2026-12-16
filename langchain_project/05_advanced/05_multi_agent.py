"""
【第5部分·进阶控制】多智能体模式

覆盖知识点：
- 子智能体 / 交接(handoff) / 路由(router) / 技能按需加载 的概念
- 用 LangGraph 做一个最小「路由 → 专员」示例（可不依赖 LLM 走规则路由）

运行：python 05_advanced/05_multi_agent.py
"""
from __future__ import annotations

import sys
from pathlib import Path
from typing import Annotated, Literal, TypedDict

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from langgraph.graph import END, START, StateGraph


class State(TypedDict):
    question: str
    route: str
    answer: str


def router(state: State) -> State:
    q = state["question"]
    if any(k in q for k in ("天气", "气温")):
        route = "weather"
    elif any(k in q for k in ("政策", "报销", "酒店")):
        route = "policy"
    else:
        route = "general"
    return {**state, "route": route}


def weather_agent(state: State) -> State:
    return {**state, "answer": "[天气专员] 示例：今日晴 22°C"}


def policy_agent(state: State) -> State:
    return {**state, "answer": "[政策专员] 示例：一线城市酒店上限 600 元"}


def general_agent(state: State) -> State:
    return {**state, "answer": "[综合专员] 示例：请把问题说得更具体一些"}


def pick_next(state: State) -> Literal["weather", "policy", "general"]:
    return state["route"]  # type: ignore[return-value]


def main() -> None:
    print(
        """
常见多智能体模式：
- Router：先分类再交给专员（本课实现）
- Handoff：专员处理不了时移交给他人
- Sub-agents：主控调用子智能体工具
- Skills：按需加载工具/提示，控制上下文体积
代价：调用次数与延迟通常高于单智能体。
"""
    )
    graph = (
        StateGraph(State)
        .add_node("router", router)
        .add_node("weather", weather_agent)
        .add_node("policy", policy_agent)
        .add_node("general", general_agent)
        .add_edge(START, "router")
        .add_conditional_edges("router", pick_next)
        .add_edge("weather", END)
        .add_edge("policy", END)
        .add_edge("general", END)
        .compile()
    )

    for q in ["今天天气如何？", "酒店报销政策？", "你是谁？"]:
        out = graph.invoke({"question": q, "route": "", "answer": ""})
        print(f"Q: {q}\n  route={out['route']} → {out['answer']}\n")


if __name__ == "__main__":
    main()
