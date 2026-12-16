"""pytest：RAG 入库与检索冒烟。"""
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


def test_similarity_search_returns_docs():
    docs = [
        Document(page_content=p.read_text(encoding="utf-8"), metadata={"source": p.name})
        for p in SAMPLE_DOCS_DIR.glob("*.txt")
    ]
    chunks = RecursiveCharacterTextSplitter(chunk_size=120, chunk_overlap=20).split_documents(docs)
    store = InMemoryVectorStore(embedding=LocalHashEmbeddings(dim=256))
    store.add_documents(chunks)
    hits = store.similarity_search("RAG 检索", k=2)
    assert len(hits) == 2
    assert all(isinstance(h.page_content, str) and h.page_content for h in hits)
