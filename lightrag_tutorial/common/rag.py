"""创建、初始化和关闭 LightRAG 实例。"""
from __future__ import annotations

from contextlib import asynccontextmanager
from typing import AsyncIterator

from lightrag import LightRAG, QueryParam
from lightrag.utils import setup_logger

from common.models import get_embedding_func, llm_model_func
from common.paths import DOCS_DIR, WORKING_DIR


def load_sample_documents() -> list[tuple[str, str, str]]:
    """返回 (doc_id, file_path, text)。"""
    docs: list[tuple[str, str, str]] = []
    for path in sorted(DOCS_DIR.glob("*.txt")):
        docs.append((path.stem, path.name, path.read_text(encoding="utf-8")))
    return docs


def index_ready() -> bool:
    graph = WORKING_DIR / "graph_chunk_entity_relation.graphml"
    docs = WORKING_DIR / "kv_store_full_docs.json"
    return graph.exists() and docs.exists()


def create_rag(*, log_level: str = "WARNING") -> LightRAG:
    WORKING_DIR.mkdir(parents=True, exist_ok=True)
    setup_logger("lightrag", level=log_level)
    return LightRAG(
        working_dir=str(WORKING_DIR),
        embedding_func=get_embedding_func(),
        llm_model_func=llm_model_func,
        llm_model_name="deepseek-chat",
        addon_params={"language": "Chinese"},
        chunk_token_size=800,
        chunk_overlap_token_size=80,
        entity_extract_max_gleaning=0,
        enable_llm_cache=True,
        enable_llm_cache_for_entity_extract=True,
    )


@asynccontextmanager
async def rag_session(*, log_level: str = "WARNING") -> AsyncIterator[LightRAG]:
    rag = create_rag(log_level=log_level)
    await rag.initialize_storages()
    try:
        yield rag
    finally:
        await rag.finalize_storages()


def make_query_param(mode: str = "mix", **overrides) -> QueryParam:
    params = {
        "mode": mode,
        "enable_rerank": False,
        "top_k": 8,
        "chunk_top_k": 4,
        "response_type": "Single Paragraph",
    }
    params.update(overrides)
    return QueryParam(**params)
