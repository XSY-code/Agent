"""
【实验 4】对比 LightRAG 查询模式

覆盖知识点：
- naive / local / global / mix
- aquery_data 只检索不生成
- 直接定位题、多跳题、全局题各自适合什么模式

运行：python scripts/04_query_modes.py
需要 LLM 做关键词抽取；本脚本默认不生成最终长答案，便于观察检索结果。
"""
from __future__ import annotations

import asyncio
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from common.env import configure_stdio, require_llm_or_explain
from common.rag import index_ready, make_query_param, rag_session

QUESTIONS = [
    ("直接定位", "一线城市住宿上限是多少？"),
    ("多跳", "酒店查询失败后，若要切换备用供应商，应该由谁批准？"),
    ("全局", "这批资料主要讲了哪些主题？"),
]
MODES = ["naive", "local", "global", "mix"]


def summarize(result: dict) -> None:
    data = result.get("data") or {}
    meta = result.get("metadata") or {}
    keywords = meta.get("keywords") or {}
    entities = [item.get("entity_name") for item in data.get("entities") or []]
    relations = [
        f"{item.get('src_id')}->{item.get('tgt_id')}"
        for item in data.get("relationships") or []
    ]
    chunks = data.get("chunks") or []
    print("  关键词 low/high:", keywords.get("low_level"), "/", keywords.get("high_level"))
    print("  实体:", "、".join(entities[:8]) or "(无)")
    print("  关系:", "；".join(relations[:6]) or "(无)")
    print("  文本块数:", len(chunks))
    if chunks:
        preview = (chunks[0].get("content") or "").replace("\n", " ")[:70]
        print("  首块预览:", preview)


async def run() -> None:
    async with rag_session() as rag:
        for kind, question in QUESTIONS:
            print("\n" + "#" * 70)
            print(f"[{kind}] {question}")
            print("#" * 70)
            for mode in MODES:
                print(f"\n--- mode={mode} ---")
                result = await rag.aquery_data(question, param=make_query_param(mode))
                summarize(result)

        print("\n" + "#" * 70)
        print("用 mix 模式生成多跳题答案")
        print("#" * 70)
        answer = await rag.aquery(
            QUESTIONS[1][1],
            param=make_query_param("mix"),
        )
        print(answer)


def main() -> None:
    configure_stdio()
    if not require_llm_or_explain("04_query_modes"):
        raise SystemExit(1)
    if not index_ready():
        print("还没有索引。请先运行 python scripts/02_build_index.py")
        raise SystemExit(1)
    asyncio.run(run())
    print("\n下一步：python scripts/05_inspect_context.py")


if __name__ == "__main__":
    main()
