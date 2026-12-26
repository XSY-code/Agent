"""加载父目录 .env，不打印密钥。"""
from __future__ import annotations

import os
import sys

from common.paths import REPO_ROOT


def configure_stdio() -> None:
    """Windows 控制台尽量用 UTF-8 打印中文。"""
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            try:
                stream.reconfigure(encoding="utf-8")
            except Exception:
                pass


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
    return bool(
        os.environ.get("LLM_API_KEY")
        and os.environ.get("LLM_MODEL")
        and os.environ.get("LLM_API_BASE")
    )


def require_llm_or_explain(lesson_name: str) -> bool:
    if has_llm_config():
        return True
    print(f"[{lesson_name}] 未检测到 LLM_MODEL / LLM_API_KEY / LLM_API_BASE。")
    print("  请在 D:\\code\\Agent\\.env 配置后重试（勿把密钥写入本仓库）。")
    return False
