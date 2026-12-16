"""
【第2部分·核心组件】系统提示词

覆盖知识点：
- 写清角色、能力边界、输出约束
- 要求回答以工具结果为依据，降低幻觉
- 对比「松散提示」与「约束提示」的行为差异（需 LLM）

运行：python 02_core/05_system_prompt.py
"""
from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from langchain.agents import create_agent
from langchain.tools import tool

from common.model import get_chat_model, require_llm_or_explain


@tool
def company_hotel_limit(city_tier: str) -> str:
    """查询差旅酒店上限。city_tier 取 "一线" 或 "其他"。"""
    if city_tier.strip() in {"一线", "一线城市", "tier1"}:
        return "一线城市酒店每晚上限 600 元"
    return "其他城市酒店每晚上限 400 元"


LOOSE = "你是助手，尽量帮忙。"
STRICT = (
    "你是公司差旅政策助手。\n"
    "- 只能回答与差旅政策相关的问题。\n"
    "- 必须调用 company_hotel_limit 获取数字，禁止臆造。\n"
    "- 若问题与政策无关，礼貌拒绝。\n"
    "- 用中文简短回答。"
)


def run(prompt: str, question: str) -> str:
    agent = create_agent(
        model=get_chat_model(temperature=0),
        tools=[company_hotel_limit],
        system_prompt=prompt,
    )
    result = agent.invoke({"messages": [{"role": "user", "content": question}]})
    return str(result["messages"][-1].content)


def main() -> None:
    print("好的系统提示词通常包含：角色 + 可做/不可做 + 工具使用规则 + 输出格式。\n")
    if not require_llm_or_explain("02_core/05_system_prompt"):
        print("STRICT 示例提示词:\n", STRICT)
        return

    q1 = "北京出差酒店报销上限是多少？"
    q2 = "帮我写一首关于猫的诗。"

    print("=" * 60)
    print("松散提示 + 政策问题")
    print(run(LOOSE, q1))
    print("\n严格提示 + 政策问题")
    print(run(STRICT, q1))
    print("\n严格提示 + 无关问题")
    print(run(STRICT, q2))


if __name__ == "__main__":
    main()
