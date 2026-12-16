"""
【第3部分·常用能力】中间件（Middleware）

覆盖知识点：
- 中间件在智能体循环节点前后插入逻辑
- 内置：ToolRetry / ModelRetry / ToolError / 调用次数上限 等
- 自定义中间件：继承 AgentMiddleware，实现 wrap_tool_call 等钩子
- Summarization 用于长对话压缩（点到用法）

运行：python 03_capabilities/05_middleware.py
"""
from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from langchain.agents import create_agent
from langchain.agents.middleware import AgentMiddleware
from langchain.agents.middleware import (
    ModelCallLimitMiddleware,
    ModelRetryMiddleware,
    ToolErrorMiddleware,
    ToolRetryMiddleware,
)
from langchain.tools import tool

from common.model import get_chat_model, require_llm_or_explain

_calls = {"n": 0}


@tool
def flaky_divide(a: float, b: float) -> float:
    """做除法。前两次调用会失败，用于演示重试。"""
    _calls["n"] += 1
    if _calls["n"] < 3:
        raise RuntimeError(f"模拟失败 #{_calls['n']}")
    if b == 0:
        raise ZeroDivisionError("除数不能为 0")
    return a / b



def explain_tool_error(exc: Exception, request) -> str | None:
    """ToolErrorMiddleware 的回调：把工具执行异常转成给模型看的错误消息。

    返回字符串 -> 异常变成 status="error" 的 ToolMessage，模型可以据此调整；
    返回 None -> 异常继续向上抛出，整个运行中断。
    """
    return f"工具 {request.tool_call['name']} 执行失败（{type(exc).__name__}），请检查参数后重试。"


class LogToolCallsMiddleware(AgentMiddleware):
    """自定义中间件：在每次工具执行前后打印日志。

    继承 AgentMiddleware，按需实现 before_model / after_model /
    wrap_model_call / wrap_tool_call 等钩子。
    """

    def wrap_tool_call(self, request, handler):
        name = request.tool_call["name"]
        print(f"  [自定义中间件] 准备调用工具 {name}，参数 {request.tool_call['args']}")
        try:
            result = handler(request)
        except Exception as exc:
            print(f"  [自定义中间件] 工具 {name} 抛出异常：{type(exc).__name__}")
            raise
        print(f"  [自定义中间件] 工具 {name} 调用结束")
        return result


def main() -> None:
    print(
        """
常用内置中间件（本环境已验证可导入）：
- ToolRetryMiddleware / ModelRetryMiddleware
- ToolErrorMiddleware
- ModelCallLimitMiddleware / ToolCallLimitMiddleware
- SummarizationMiddleware（长对话摘要）
- HumanInTheLoopMiddleware（见第5部分）
"""
    )

    if not require_llm_or_explain("03_capabilities/05_middleware"):
        return

    _calls["n"] = 0
    agent = create_agent(
        model=get_chat_model(temperature=0),
        tools=[flaky_divide],
        system_prompt="计算题调用 flaky_divide。",
        middleware=[
            ToolRetryMiddleware(max_retries=3, on_failure="continue"),
            ToolErrorMiddleware(on_error=explain_tool_error),
            ModelRetryMiddleware(max_retries=2),
            ModelCallLimitMiddleware(run_limit=10),
            LogToolCallsMiddleware(),
        ],
    )

    result = agent.invoke(
        {"messages": [{"role": "user", "content": "用工具计算 12 / 4"}]}
    )
    print("最终:", result["messages"][-1].content)
    print("flaky_divide 实际调用次数:", _calls["n"], "（期望 >=3，因前两次失败）")


if __name__ == "__main__":
    main()
