"""
【第2部分·核心组件】模型（Models）

覆盖知识点：
- 用厂商集成类（本项目 ChatDeepSeek）初始化模型
- invoke / stream / batch 三种调用
- temperature 等参数；token 用量（若提供）
- content_blocks 的基本观察

说明：init_chat_model("openai:...") 适合官方字符串写法；
本学习项目为与现有 agent.py 一致，统一走 common.get_chat_model()。

运行：python 02_core/01_models.py
"""
from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from langchain.messages import HumanMessage, SystemMessage

from common.model import get_chat_model, require_llm_or_explain


def main() -> None:
    if not require_llm_or_explain("02_core/01_models"):
        print("离线可记住三种方法名：invoke / stream / batch。")
        return

    # temperature 越低越稳定，越高越多样
    model = get_chat_model(temperature=0)

    print("=" * 60)
    print("1) invoke：单次调用")
    print("=" * 60)
    msg = model.invoke(
        [
            SystemMessage("用一句话回答，不要展开。"),
            HumanMessage("LangChain 里 Agent 是做什么的？"),
        ]
    )
    print("content:", msg.content)
    if hasattr(msg, "content_blocks"):
        print("content_blocks:", msg.content_blocks)
    usage = getattr(msg, "usage_metadata", None)
    if usage:
        print("usage_metadata:", usage)

    print("\n" + "=" * 60)
    print("2) stream：流式输出")
    print("=" * 60)
    pieces = []
    for chunk in model.stream([HumanMessage("用五个字形容向量数据库")]):
        text = chunk.content
        if isinstance(text, str) and text:
            pieces.append(text)
            print(text, end="", flush=True)
    print("\n拼接结果:", "".join(pieces))

    print("\n" + "=" * 60)
    print("3) batch：批量调用")
    print("=" * 60)
    outs = model.batch(
        [
            [HumanMessage("1+1=? 只输出数字")],
            [HumanMessage("中国的首都？只输出城市名")],
        ]
    )
    for i, o in enumerate(outs):
        print(f"  batch[{i}]: {o.content}")


if __name__ == "__main__":
    main()
