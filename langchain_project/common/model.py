"""
统一模型与环境加载。

与现有 agent.py 保持一致：
- 从 D:\\code\\Agent\\.env（即项目父目录的 .env）加载
- 使用 langchain_deepseek.ChatDeepSeek
- 环境变量：LLM_MODEL / LLM_API_KEY / LLM_API_BASE

本模块不会打印或返回 API Key。
"""
from __future__ import annotations

import os
from functools import lru_cache
from pathlib import Path
from typing import Any

from dotenv import load_dotenv

from common.paths import PROJECT_ROOT


def load_project_env() -> Path:
    """加载父目录 .env（D:\\code\\Agent\\.env），返回实际加载的路径。"""
    env_path = PROJECT_ROOT.parent / ".env"
    # 也兼容把 .env 放在项目根的情况
    if not env_path.exists():
        alt = PROJECT_ROOT / ".env"
        if alt.exists():
            env_path = alt
    load_dotenv(env_path)
    return env_path


def has_llm_config() -> bool:
    """是否已配置可调用 LLM 所需的环境变量（不暴露密钥内容）。"""
    load_project_env()
    return bool(
        os.environ.get("LLM_API_KEY")
        and os.environ.get("LLM_MODEL")
        and os.environ.get("LLM_API_BASE")
    )


@lru_cache(maxsize=1)
def get_chat_model(**overrides: Any):
    """返回 ChatDeepSeek 实例。缺少配置时抛出清晰错误。"""
    load_project_env()
    missing = [k for k in ("LLM_MODEL", "LLM_API_KEY", "LLM_API_BASE") if not os.environ.get(k)]
    if missing:
        raise RuntimeError(
            "缺少 LLM 环境变量: "
            + ", ".join(missing)
            + "。请在项目父目录 .env 中配置（与现有 agent.py 相同）。"
        )
    from langchain_deepseek import ChatDeepSeek

    params = {
        "model": os.environ["LLM_MODEL"],
        "api_key": os.environ["LLM_API_KEY"],
        "api_base": os.environ["LLM_API_BASE"],
    }
    params.update(overrides)
    return ChatDeepSeek(**params)


def require_llm_or_explain(lesson_name: str) -> bool:
    """若无 LLM 配置则打印说明并返回 False。"""
    if has_llm_config():
        return True
    print(f"[{lesson_name}] 未检测到 LLM_MODEL/LLM_API_KEY/LLM_API_BASE，跳过需调用模型的部分。")
    print("  请在 D:\\code\\Agent\\.env 配置后重试（勿把密钥写入本仓库）。")
    return False
