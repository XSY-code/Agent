"""
【第4部分·RAG】接入智能体的两种用法

覆盖知识点：
- 用法A：检索做成工具，由智能体决定何时查
- 用法B：固定先检索再回答（管道式）

运行：python 04_rag/06_rag_agent.py
需要 LLM 才能完整演示生成；检索部分离线也会先跑通。
"""
from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from langchain.agents import create_agent
from langchain.tools import tool
from langchain_core.documents import Document
from langchain_core.vectorstores import InMemoryVectorStore
from langchain_text_splitters import RecursiveCharacterTextSplitter

from common.local_embeddings import LocalHashEmbeddings
from common.model import get_chat_model, require_llm_or_explain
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


STORE = build_store()


@tool
def search_knowledge(query: str) -> str:
    """在本地知识库中语义检索相关段落。"""
    hits = STORE.similarity_search(query, k=3)
    parts = []
    for i, h in enumerate(hits, 1):
        parts.append(f"[{i}] ({h.metadata.get('source')})\n{h.page_content}")
    return "\n\n".join(parts) if parts else "未检索到内容"


def pipeline_answer(question: str) -> str:
    """用法B：固定先检索，再把上下文塞进提示（有模型才生成）。"""
    ctx = search_knowledge.invoke({"query": question})
    print("【管道检索上下文】\n", ctx[:500], "...\n")
    if not require_llm_or_explain("04_rag/06_rag_agent/pipeline"):
        return "(无 LLM，仅完成检索)"
    model = get_chat_model(temperature=0)
    msg = model.invoke(
        [
            {
                "role": "system",
                "content": "只根据给定上下文回答；上下文没有的信息就说不知道。",
            },
            {
                "role": "user",
                "content": f"上下文:\n{ctx}\n\n问题:{question}",
            },
        ]
    )
    return str(msg.content)


def main() -> None:
    question = "一线城市酒店报销上限？"
    print("=" * 60)
    print("用法B：固定检索 → 生成")
    print("=" * 60)
    print(pipeline_answer(question))

    print("\n" + "=" * 60)
    print("用法A：检索作为工具的 Agent")
    print("=" * 60)
    if not require_llm_or_explain("04_rag/06_rag_agent/agent"):
        return
    agent = create_agent(
        model=get_chat_model(temperature=0),
        tools=[search_knowledge],
        system_prompt="回答政策问题前必须调用 search_knowledge，并引用检索内容。",
    )
    result = agent.invoke({"messages": [{"role": "user", "content": question}]})
    print(result["messages"][-1].content)


if __name__ == "__main__":
    main()
