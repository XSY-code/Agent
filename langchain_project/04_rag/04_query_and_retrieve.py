"""
【第4部分·RAG】查询与检索

覆盖知识点：
- similarity_search / 带分数检索
- 把向量库包装成 retriever
- 离线演示整条「问题 → 相关块」

运行：python 04_rag/04_query_and_retrieve.py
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


def build_store() -> InMemoryVectorStore:
    docs = [
        Document(page_content=p.read_text(encoding="utf-8"), metadata={"source": p.name})
        for p in sorted(SAMPLE_DOCS_DIR.glob("*.txt"))
    ]
    chunks = RecursiveCharacterTextSplitter(chunk_size=160, chunk_overlap=40).split_documents(docs)
    store = InMemoryVectorStore(embedding=LocalHashEmbeddings(dim=256))
    store.add_documents(chunks)
    return store


def main() -> None:
    store = build_store()
    query = "酒店报销上限是多少？"
    print("问题:", query)

    print("\n1) similarity_search")
    for i, doc in enumerate(store.similarity_search(query, k=3)):
        print(f"[{i}] source={doc.metadata.get('source')} :: {doc.page_content[:80]!r}")

    print("\n2) similarity_search_with_score")
    for doc, score in store.similarity_search_with_score(query, k=3):
        print(f"score={score:.4f} source={doc.metadata.get('source')} :: {doc.page_content[:60]!r}")

    print("\n3) as_retriever")
    retriever = store.as_retriever(search_kwargs={"k": 2})
    got = retriever.invoke(query)
    print("retriever 返回", len(got), "条")


if __name__ == "__main__":
    main()
