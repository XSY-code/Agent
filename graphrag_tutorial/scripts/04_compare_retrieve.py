"""
【实验 4】对比向量检索和 GraphRAG 检索

覆盖知识点：
- 直接定位题：向量检索通常够用
- 多跳题：Local Search 沿关系补全审批链
- 全局题：Global Search 使用社区报告，而不是原文 top-k

运行：python scripts/04_compare_retrieve.py
检索对比离线可跑；若已配置 LLM，会额外生成答案。
"""
from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from common.index_store import load_index
from common.llm import generate_answer, has_llm_config
from common.retrieve import (
    context_covers,
    format_global_context,
    format_local_context,
    format_vector_hits,
    global_search,
    local_search,
    vector_search,
)


CASES = [
    {
        "name": "直接定位题",
        "question": "一线城市出差住酒店，每晚最多报多少？",
        "mode": "local",
        "facts": ["600"],
        "vector_k": 2,
    },
    {
        "name": "多跳题",
        "question": "星河差旅系统酒店查询失败后，若要切换备用供应商，应该由谁批准？",
        "mode": "local",
        "facts": ["酒店查询失败", "途安信息", "紧急采购", "赵敏"],
        "vector_k": 2,
    },
    {
        "name": "全局题",
        "question": "这批内部资料主要覆盖哪些主题？",
        "mode": "global",
        "facts": ["组织", "供应商", "故障", "紧急采购", "住宿"],
        "vector_k": 2,
    },
]


def _print_coverage(title: str, text: str, facts: list[str]) -> None:
    flags = context_covers(text, facts)
    print(f"{title} 关键事实覆盖：")
    for fact, ok in flags.items():
        mark = "有" if ok else "缺"
        print(f"  [{mark}] {fact}")


def run_case(index: dict, case: dict) -> None:
    q = case["question"]
    print("\n" + "#" * 70)
    print(f"{case['name']}：{q}")
    print("#" * 70)

    vector_hits = vector_search(index, q, k=case["vector_k"])
    vector_ctx = format_vector_hits(vector_hits)
    print("\n--- 向量检索 top-{} ---".format(case["vector_k"]))
    print(vector_ctx)
    _print_coverage("向量检索", vector_ctx, case["facts"])

    if case["mode"] == "global":
        graph_result = global_search(index, q)
        graph_ctx = format_global_context(graph_result)
        graph_title = "Global Search"
    else:
        graph_result = local_search(index, q, k_entities=3, hops=2)
        graph_ctx = format_local_context(graph_result)
        graph_title = "Local Search"

    print(f"\n--- {graph_title} ---")
    print(graph_ctx)
    _print_coverage(graph_title, graph_ctx, case["facts"])

    if has_llm_config():
        print("\n--- 基于向量上下文的生成 ---")
        print(generate_answer(q, vector_ctx))
        print(f"\n--- 基于 {graph_title} 上下文的生成 ---")
        print(generate_answer(q, graph_ctx))
    else:
        print("\n未配置 LLM，本次只对比检索上下文。")


def main() -> None:
    index = load_index()
    print("GraphRAG 最小对比实验")
    print("语料：星河科技 5 篇内部资料。向量检索按文档块取 top-k。")
    for case in CASES:
        run_case(index, case)


if __name__ == "__main__":
    main()
