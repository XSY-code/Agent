"""
【第5部分·进阶控制】人工介入（Human-in-the-loop）

覆盖知识点：
- 敏感工具执行前暂停
- 人的四种决定：approve / edit / reject / respond
- interrupt_on 配置；必须配合 checkpointer + thread_id
- 本课用「模拟审批」展示完整恢复流程；无交互终端时自动 approve

运行：python 05_advanced/02_human_in_the_loop.py
"""
from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from langchain.agents import create_agent
from langchain.agents.middleware import HumanInTheLoopMiddleware
from langchain.tools import tool
from langgraph.checkpoint.memory import InMemorySaver
from langgraph.types import Command

from common.model import get_chat_model, require_llm_or_explain


@tool
def delete_file(path: str) -> str:
    """删除文件（危险操作，示例中不会真删，只返回说明）。"""
    return f"[模拟] 已删除: {path}"


@tool
def add(a: int, b: int) -> int:
    """安全的加法工具，无需审批。"""
    return a + b


def main() -> None:
    print(
        """
HITL 决策：
- approve: 按原参数执行
- edit:    修改参数后执行
- reject:  拒绝并反馈原因
- respond: 人直接充当工具给出结果
"""
    )
    if not require_llm_or_explain("05_advanced/02_human_in_the_loop"):
        return

    checkpointer = InMemorySaver()
    agent = create_agent(
        model=get_chat_model(temperature=0),
        tools=[delete_file, add],
        system_prompt="用户要求删除时调用 delete_file；算术用 add。",
        checkpointer=checkpointer,
        middleware=[
            HumanInTheLoopMiddleware(
                interrupt_on={
                    "delete_file": True,  # 允许 approve/edit/reject/respond
                    "add": False,         # 自动放行
                }
            )
        ],
    )

    config = {"configurable": {"thread_id": "hitl-demo"}}
    print("\n第一次 invoke：预计在 delete_file 前中断...")
    result = agent.invoke(
        {"messages": [{"role": "user", "content": "请删除 /tmp/demo.txt"}]},
        config=config,
    )

    # 若中断，结果里通常带有 __interrupt__
    interrupts = result.get("__interrupt__")
    print("interrupt 信息:", interrupts)

    if interrupts:
        # 自动模拟人工 approve（真实场景应展示给用户选择）
        print("模拟人工批准 approve ...")
        # 决策格式随版本可能为 list[dict]；按官方 HITL 恢复
        decisions = []
        for it in interrupts:
            val = getattr(it, "value", it)
            # value 里通常包含 action_requests
            action_requests = val.get("action_requests") if isinstance(val, dict) else None
            if not action_requests:
                decisions.append({"type": "approve"})
            else:
                for _ in action_requests:
                    decisions.append({"type": "approve"})
        result2 = agent.invoke(Command(resume={"decisions": decisions}), config=config)
        print("恢复后最终:", result2["messages"][-1].content)
        print("消息类型序列:", [m.type for m in result2["messages"]])
    else:
        print("未捕获到中断（可能模型未调用 delete_file）。最终:", result["messages"][-1].content)


if __name__ == "__main__":
    main()
