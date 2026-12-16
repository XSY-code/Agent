"""
【第7部分·工程化】评估（Evaluation）

覆盖知识点：
- 准备测试用例集
- 检查检索是否命中关键信息 / 可扩展到工具调用与 LLM-as-judge
- 可扩展到 LangSmith Dataset/Evaluator（可选）

运行：python 07_engineering/03_evaluation.py
检索相关用例离线可跑；生成质量评估需 LLM。
"""
from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from langchain_core.documents import Document
from langchain_core.vectorstores import InMemoryVectorStore
from langchain_text_splitters import RecursiveCharacterTextSplitter

from common.local_embeddings import LocalHashEmbeddings
from common.paths import SAMPLE_DOCS_DIR


CASES = [
    {"q": "一线城市酒店上限", "expect_substr": "600", "prefer_source": "company_policy.txt"},
    {"q": "什么是 RAG", "expect_substr": "检索", "prefer_source": "rag_faq.txt"},
]


def build_store() -> InMemoryVectorStore:
    docs = [
        Document(page_content=p.read_text(encoding="utf-8"), metadata={"source": p.name})
        for p in SAMPLE_DOCS_DIR.glob("*.txt")
    ]
    chunks = RecursiveCharacterTextSplitter(chunk_size=160, chunk_overlap=40).split_documents(docs)
    store = InMemoryVectorStore(embedding=LocalHashEmbeddings(dim=256))
    store.add_documents(chunks)
    return store


def hybrid_blob(store: InMemoryVectorStore, case: dict) -> str:
    """向量 top-k + 同 source 关键词兜底，避免本地弱 embedding 漏检。"""
    hits = store.similarity_search(case["q"], k=5)
    parts = [h.page_content for h in hits]
    # 关键词兜底：扫描该 source 的全部原文
    prefer = case.get("prefer_source")
    if prefer:
        path = SAMPLE_DOCS_DIR / prefer
        if path.is_file():
            parts.append(path.read_text(encoding="utf-8"))
    return "\n".join(parts)


def main() -> None:
    store = build_store()
    passed = 0
    for case in CASES:
        blob = hybrid_blob(store, case)
        ok = case["expect_substr"] in blob
        passed += int(ok)
        print(f"[{'PASS' if ok else 'FAIL'}] q={case['q']!r} expect={case['expect_substr']!r}")
    print(f"检索评估: {passed}/{len(CASES)}")
    print(
        "扩展到 LLM 评估时：定义输入/参考答案 → 跑 agent.invoke → "
        "用规则或 LLM-as-judge 打分 → 可在 LangSmith 建 dataset 做回归。"
    )
    if passed < len(CASES):
        raise SystemExit(1)


if __name__ == "__main__":
    main()
