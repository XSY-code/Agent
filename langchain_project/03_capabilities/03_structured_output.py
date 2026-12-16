"""
【第3部分·常用能力】结构化输出

覆盖知识点：
- 用 Pydantic 定义返回格式
- response_format 传给 create_agent
- ToolStrategy（适合 DeepSeek 等通过工具调用产出结构的模型）
- 解析失败时的处理思路

运行：python 03_capabilities/03_structured_output.py
"""
from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from langchain.agents import create_agent
from langchain.agents.structured_output import ToolStrategy
from pydantic import BaseModel, Field

from common.model import get_chat_model, require_llm_or_explain


class WeatherReport(BaseModel):
    city: str = Field(description="城市名")
    condition: str = Field(description="天气状况，如晴/雨")
    temperature_c: float = Field(description="气温，摄氏度")
    advice: str = Field(description="一句出行建议")


def main() -> None:
    print("结构化输出：让结果可直接给程序用，而不是再解析自然语言。\n")
    print(WeatherReport.model_json_schema())

    if not require_llm_or_explain("03_capabilities/03_structured_output"):
        return

    # DeepSeek 等模型更稳妥用 ToolStrategy
    agent = create_agent(
        model=get_chat_model(temperature=0),
        tools=[],
        system_prompt="根据用户描述整理成 WeatherReport。未知气温可给合理估计并在 advice 说明是估计。",
        response_format=ToolStrategy(WeatherReport),
    )

    result = agent.invoke(
        {"messages": [{"role": "user", "content": "上海今天多云大约 18 度，要不要带伞？"}]}
    )

    structured = result.get("structured_response")
    print("\nstructured_response =", structured)
    if isinstance(structured, WeatherReport):
        print("city:", structured.city)
        print("dict:", structured.model_dump())
    else:
        print("提示：若为 None，检查模型是否按 ToolStrategy 产出；可打印 messages 排查。")
        print("messages types:", [m.type for m in result["messages"]])


if __name__ == "__main__":
    main()
