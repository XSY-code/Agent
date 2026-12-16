"""
【第4部分·RAG】概念与 Document 加载

覆盖知识点：
- Document / embedding / 向量库 / 检索器 各自是什么
- 把文本变成 Document，并附带 metadata（来源等）
- 整条 RAG 链路预告：加载 → 切分 → 向量化 → 入库 → 检索 → 生成

运行：python 04_rag/01_concepts_and_load.py
（离线可跑）
"""
from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from langchain_core.documents import Document

from common.paths import SAMPLE_DOCS_DIR


def load_text_documents(folder: Path) -> list[Document]:
    docs: list[Document] = []
    for path in sorted(folder.glob("*.txt")):
        docs.append(
            Document(
                page_content=path.read_text(encoding="utf-8"),
                metadata={"source": str(path.name), "path": str(path)},
            )
        )
    return docs


def main() -> None:
    print(
        """
RAG 链路：
  原始文件 → Document(page_content, metadata)
           → 切分成小块（chunk）
           → Embedding 变成向量
           → 写入 VectorStore
           → 用问题检索 top-k 块
           →（可选）交给 Agent/LLM 生成答案
"""
    )
    docs = load_text_documents(SAMPLE_DOCS_DIR)
    print(f"加载了 {len(docs)} 篇 Document：")
    for d in docs:
        print(f"- {d.metadata['source']}: {len(d.page_content)} 字符; preview={d.page_content[:40]!r}...")


if __name__ == "__main__":
    main()
