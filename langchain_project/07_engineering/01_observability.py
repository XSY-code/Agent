"""
【第7部分·工程化】观测与 LangSmith（可选）

覆盖知识点：
- LANGSMITH_TRACING / API key 开启追踪
- 无密钥时安全跳过，不影响学习
- 给运行加 metadata 的思路

运行：python 07_engineering/01_observability.py
"""
from __future__ import annotations

import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from common.model import load_project_env, require_llm_or_explain


def main() -> None:
    load_project_env()
    tracing = os.environ.get("LANGSMITH_TRACING", "").lower() in {"1", "true", "yes"}
    has_key = bool(os.environ.get("LANGSMITH_API_KEY"))
    print("LANGSMITH_TRACING 开启?", tracing)
    print("LANGSMITH_API_KEY 已配置?", has_key, "（不打印密钥）")
    print(
        """
开启方式（写入父目录 .env，勿提交仓库）：
  LANGSMITH_TRACING=true
  LANGSMITH_API_KEY=...
  LANGSMITH_PROJECT=langchain-learn

然后正常 invoke/stream，LangSmith 网页可看到每步模型与工具调用。
无密钥时本课到此结束即可。
"""
    )

    if tracing and has_key and require_llm_or_explain("07_engineering/01_observability"):
        from langchain.messages import HumanMessage

        from common.model import get_chat_model

        model = get_chat_model(temperature=0)
        # 可选 metadata：不同版本可能通过 config / callbacks 传递
        msg = model.invoke([HumanMessage("只回答：ok")])
        print("已发出一次调用（若 tracing 生效可在 LangSmith 查看）:", msg.content)
    else:
        print("跳过实际上链演示（未同时具备 tracing+key+LLM）。")


if __name__ == "__main__":
    main()
