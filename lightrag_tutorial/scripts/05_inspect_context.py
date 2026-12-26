"""
【实验 5】把多跳问题的检索上下文拆开看

覆盖知识点：
- only_need_context 与 aquery_data
- 低层关键词对实体，高层关键词对关系
- 图谱上下文如何补上跨文档事实

运行：python scripts/05_inspect_context.py
需要 LLM。
"""
from __future__ import annotations

import asyncio
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from common.env import configure_stdio, require_llm_or_explain
from common.rag import index_ready, make_query_param, rag_session

QUESTION = "酒店查询失败后，若要切换备用供应商，应该由谁批准？"


def print_block(title: str, rows: list[str]) -> None:
    print("\n" + "=" * 60)
    print(title)
    print("=" * 60)
    if not rows:
        print("(无)")
        return
    for row in rows:
        print("-", row)


async def run() -> None:
    async with rag_session() as rag:
        naive = await rag.aquery_data(QUESTION, param=make_query_param("naive"))
        local = await rag.aquery_data(QUESTION, param=make_query_param("local"))
        mix_context = await rag.aquery(
            QUESTION,
            param=make_query_param("mix", only_need_context=True),
        )

        naive_chunks = [
            (item.get("file_path") or "") + " | " + (item.get("content") or "").replace("\n", " ")[:80]
            for item in (naive.get("data") or {}).get("chunks") or []
        ]
        local_entities = [
            f"{item.get('entity_name')} ({item.get('entity_type')})"
            for item in (local.get("data") or {}).get("entities") or []
        ]
        local_rels = [
            f"{item.get('src_id')} -> {item.get('tgt_id')} | {(item.get('description') or '')[:50]}"
            for item in (local.get("data") or {}).get("relationships") or []
        ]

        print("问题:", QUESTION)
        print_block("naive 只拿回的文本块", naive_chunks)
        print_block("local 命中的实体", local_entities)
        print_block("local 命中的关系", local_rels)

        print("\n" + "=" * 60)
        print("mix + only_need_context 送给模型的上下文（截断显示）")
        print("=" * 60)
        text = mix_context if isinstance(mix_context, str) else str(mix_context)
        print(text[:1500])
        if len(text) > 1500:
            print("\n...（后文省略）...")

        print("\n观察要点：")
        print("1. naive 拿回了哪些原文。语料很少时，它也可能碰巧取到采购政策。")
        print("2. local 有没有把紧急采购、赵敏补进来，并给出关系描述。")
        print("3. mix 上下文里是否同时出现实体、关系和原文依据。")


def main() -> None:
    configure_stdio()
    if not require_llm_or_explain("05_inspect_context"):
        raise SystemExit(1)
    if not index_ready():
        print("还没有索引。请先运行 python scripts/02_build_index.py")
        raise SystemExit(1)
    asyncio.run(run())
    print("\n下一步：python scripts/06_update_and_delete.py")


if __name__ == "__main__":
    main()
