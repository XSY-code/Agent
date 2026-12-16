"""
【第4部分·RAG】提升检索质量（策略演示）

覆盖知识点：
- 元数据过滤
- 查询改写（规则示例；有 LLM 时可换成模型改写）
- MMR 多样性（若向量库支持）
- 多取上下文 / 重排序的思路说明

运行：python 04_rag/05_retrieval_quality.py
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from langchain_core.documents import Document
from langchain_core.vectorstores import InMemoryVectorStore
from langchain_text_splitters import RecursiveCharacterTextSplitter

from common.local_embeddings import LocalHashEmbeddings
from common.paths import SAMPLE_DOCS_DIR


def build() -> InMemoryVectorStore:
    docs = []
    for p in sorted(SAMPLE_DOCS_DIR.glob("*.txt")):
        docs.append(
            Document(
                page_content=p.read_text(encoding="utf-8"),
                metadata={"source": p.name, "topic": p.stem},
            )
        )
    chunks = RecursiveCharacterTextSplitter(chunk_size=140, chunk_overlap=30).split_documents(docs)
    store = InMemoryVectorStore(embedding=LocalHashEmbeddings(dim=256))
    store.add_documents(chunks)
    return store


def rewrite_query(q: str) -> str:
    """简易规则改写：补全同义词，正式项目可让 LLM 改写。"""
    q2 = q
    if "酒店" in q and "上限" in q:
        q2 += " 差旅 报销 每晚"
    if "RAG" in q.upper():
        q2 += " 检索增强生成 向量"
    return q2


def filter_by_source(docs: list[Document], allowed: set[str]) -> list[Document]:
    return [d for d in docs if d.metadata.get("source") in allowed]


def main() -> None:
    store = build()
    q = "酒店上限"
    q2 = rewrite_query(q)
    print("原查询:", q)
    print("改写后:", q2)

    raw = store.similarity_search(q2, k=6)
    print("\n未过滤 top6:")
    for d in raw:
        print("-", d.metadata.get("source"), d.page_content[:40].replace("\n", " "))

    filtered = filter_by_source(raw, {"company_policy.txt"})
    print("\n元数据过滤仅 company_policy.txt 后:")
    for d in filtered:
        print("-", d.page_content[:80].replace("\n", " "))

    # MMR：InMemoryVectorStore 若支持 max_marginal_relevance_search 则演示
    if hasattr(store, "max_marginal_relevance_search"):
        mmr = store.max_marginal_relevance_search(q2, k=3, fetch_k=8)
        print("\nMMR 结果条数:", len(mmr))
    else:
        print("\n当前 InMemoryVectorStore 无 MMR 方法：可在其他向量库（如 Chroma/FAISS）上使用。")

    print(
        """
其他提升手段（概念）：
- 混合检索：向量 + 关键词（BM25）
- 重排序：先多取再交叉编码器精排
- ParentDocument：检索小块，返回大块上下文
"""
    )


if __name__ == "__main__":
    main()
