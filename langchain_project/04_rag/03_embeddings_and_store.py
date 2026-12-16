"""
【第4部分·RAG】向量化与入库

覆盖知识点：
- Embeddings 接口；本地 LocalHashEmbeddings（无付费 API）
- InMemoryVectorStore 写入文档
- 权衡说明：本地哈希 vs 真实语义模型

运行：python 04_rag/03_embeddings_and_store.py
（离线可跑）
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
    raw_docs: list[Document] = []
    for path in sorted(SAMPLE_DOCS_DIR.glob("*.txt")):
        raw_docs.append(
            Document(page_content=path.read_text(encoding="utf-8"), metadata={"source": path.name})
        )
    splitter = RecursiveCharacterTextSplitter(chunk_size=160, chunk_overlap=40)
    chunks = splitter.split_documents(raw_docs)
    embeddings = LocalHashEmbeddings(dim=256)
    store = InMemoryVectorStore(embedding=embeddings)
    store.add_documents(chunks)
    print(f"写入 {len(chunks)} 个 chunk 到 InMemoryVectorStore")
    return store


def main() -> None:
    print(
        """
Embedding 选择：
- 本课默认 LocalHashEmbeddings：离线免费，适合学流程，语义弱
- 生产可换 OpenAIEmbeddings / 本地 sentence-transformers 等
"""
    )
    store = build_store()
    # 简单自检：嵌入查询向量维度
    emb = LocalHashEmbeddings(dim=256)
    v = emb.embed_query("什么是 RAG")
    print("query 向量维度:", len(v), "L2范数约1:", round(sum(x*x for x in v) ** 0.5, 4))
    print("store 类型:", type(store).__name__)


if __name__ == "__main__":
    main()
