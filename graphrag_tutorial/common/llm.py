"""可选 LLM：有环境变量才生成答案，密钥不打印。"""
from __future__ import annotations

import os
from pathlib import Path

from common.paths import REPO_ROOT


def load_env() -> None:
    env_path = REPO_ROOT / ".env"
    try:
        from dotenv import load_dotenv

        load_dotenv(env_path)
    except Exception:
        if env_path.exists():
            for line in env_path.read_text(encoding="utf-8").splitlines():
                line = line.strip()
                if not line or line.startswith("#") or "=" not in line:
                    continue
                key, value = line.split("=", 1)
                os.environ.setdefault(key.strip(), value.strip())


def has_llm_config() -> bool:
    load_env()
    return bool(os.environ.get("LLM_API_KEY") and os.environ.get("LLM_MODEL") and os.environ.get("LLM_API_BASE"))


def generate_answer(question: str, context: str) -> str:
    load_env()
    from langchain_deepseek import ChatDeepSeek

    model = ChatDeepSeek(
        model=os.environ["LLM_MODEL"],
        api_key=os.environ["LLM_API_KEY"],
        api_base=os.environ["LLM_API_BASE"],
        temperature=0,
    )
    msg = model.invoke(
        [
            {
                "role": "system",
                "content": "只根据给定上下文回答。上下文没有的信息就说不知道。回答简短，并点出依据。",
            },
            {"role": "user", "content": f"上下文:\n{context}\n\n问题:{question}"},
        ]
    )
    return str(msg.content)
