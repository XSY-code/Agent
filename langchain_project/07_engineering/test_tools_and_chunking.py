"""pytest 用例：工具元数据、本地向量、切分、图路由。"""
from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from langchain.tools import tool
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langgraph.graph import END, START, StateGraph

from common.local_embeddings import LocalHashEmbeddings
from common.paths import DATA_DIR, SAMPLE_DOCS_DIR


@tool
def _add(a: int, b: int) -> int:
    """相加。"""
    return a + b


def test_tool_invoke_and_schema():
    assert _add.invoke({"a": 2, "b": 3}) == 5
    assert "相加" in (_add.description or "")


def test_sample_docs_exist():
    files = list(SAMPLE_DOCS_DIR.glob("*.txt"))
    assert len(files) >= 3


def test_local_embeddings_stable_dim():
    emb = LocalHashEmbeddings(dim=128)
    a = emb.embed_documents(["你好世界", "LangChain"])
    assert len(a) == 2 and len(a[0]) == 128


def test_recursive_splitter():
    text = (SAMPLE_DOCS_DIR / "langchain_intro.txt").read_text(encoding="utf-8")
    chunks = RecursiveCharacterTextSplitter(chunk_size=80, chunk_overlap=20).split_text(text)
    assert len(chunks) >= 1


def test_min_graph():
    from typing import TypedDict

    class S(TypedDict):
        x: int

    def n(s: S) -> S:
        return {"x": s["x"] + 1}

    app = StateGraph(S).add_node("n", n).add_edge(START, "n").add_edge("n", END).compile()
    assert app.invoke({"x": 1})["x"] == 2


def test_notes_for_tools_readable():
    p = DATA_DIR / "sample_notes_for_tools.txt"
    assert p.is_file()
    assert "工具" in p.read_text(encoding="utf-8")
