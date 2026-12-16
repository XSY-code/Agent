"""
【第1部分·入门基础】环境、生态分工、智能体工作方式概览

覆盖知识点：
- Python 环境与依赖包角色（langchain / 模型集成包 / langgraph / langsmith）
- API key 放环境变量或 .env，不写进代码
- 生态分工：create_agent vs LangGraph vs LangSmith
- 智能体本质：模型反复调用工具直到任务完成

运行：python 01_basics/01_env_and_ecosystem.py
"""
from __future__ import annotations

import importlib.metadata as md
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from common.model import has_llm_config, load_project_env
from common.paths import PROJECT_ROOT


def pkg_ver(name: str) -> str:
    try:
        return md.version(name)
    except Exception:
        return "(未安装)"


def main() -> None:
    print("=" * 60)
    print("1) Python 与关键包版本")
    print("=" * 60)
    print(f"Python: {sys.version.split()[0]}")
    for name in [
        "langchain",
        "langchain-core",
        "langchain-deepseek",
        "langchain-openai",
        "langchain-text-splitters",
        "langgraph",
        "langsmith",
        "pydantic",
        "python-dotenv",
    ]:
        print(f"  {name}: {pkg_ver(name)}")

    print()
    print("=" * 60)
    print("2) 环境变量加载（不打印密钥）")
    print("=" * 60)
    env_path = load_project_env()
    print(f"尝试加载的 .env 路径: {env_path}")
    print(f".env 文件是否存在: {env_path.exists()}")
    print(f"LLM 配置是否齐全: {has_llm_config()}")
    print("说明：密钥只应存在于环境变量/.env，本课不会读取或打印密钥内容。")

    print()
    print("=" * 60)
    print("3) 生态分工（概念）")
    print("=" * 60)
    print(
        "LangChain  create_agent  → 快速搭「模型 + 工具」智能体\n"
        "LangGraph                → 用状态图做精细流程编排（分支/循环/并行/中断）\n"
        "LangSmith                → 追踪每次模型/工具调用，便于调试与评估"
    )

    print()
    print("=" * 60)
    print("4) 智能体工作方式（概念）")
    print("=" * 60)
    print(
        "用户消息\n"
        "  → 模型判断：直接回答 or 调用工具？\n"
        "  → 若调用工具：执行工具，把 ToolMessage 塞回对话\n"
        "  → 模型再判断……循环直到给出最终答案"
    )
    print()
    print(f"项目根目录: {PROJECT_ROOT}")
    print("下一步: 运行 01_basics/02_first_agent_invoke.py")


if __name__ == "__main__":
    main()
