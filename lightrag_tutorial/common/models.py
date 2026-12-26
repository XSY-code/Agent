"""
LightRAG 需要两类模型函数：

- llm_model_func：抽取、关键词、最终作答都走它
- embedding_func：文本块 / 实体 / 关系向量化

本课默认：
- LLM 复用父目录 .env 的 DeepSeek（OpenAI 兼容接口）
- Embedding 使用本机已缓存的 BAAI/bge-small-zh-v1.5，离线加载
"""
from __future__ import annotations

import asyncio
import os
from functools import lru_cache
from pathlib import Path
from typing import Any

import numpy as np

from common.env import load_env

EMBEDDING_MODEL_ID = "BAAI/bge-small-zh-v1.5"
EMBEDDING_DIM = 512
EMBEDDING_MAX_TOKENS = 512


def _snapshot_dir() -> Path | None:
    env_path = os.environ.get("LIGHTRAG_EMBEDDING_PATH")
    if env_path:
        path = Path(env_path)
        return path if path.exists() else None

    hub = Path.home() / ".cache" / "huggingface" / "hub" / "models--BAAI--bge-small-zh-v1.5" / "snapshots"
    if not hub.exists():
        return None
    snaps = sorted((p for p in hub.iterdir() if p.is_dir()), key=lambda p: p.stat().st_mtime, reverse=True)
    for snap in snaps:
        if (snap / "model.safetensors").exists() or (snap / "pytorch_model.bin").exists():
            return snap
    return None


def embedding_model_ready() -> bool:
    return _snapshot_dir() is not None


@lru_cache(maxsize=1)
def _load_embedder():
    os.environ.setdefault("HF_HUB_OFFLINE", "1")
    os.environ.setdefault("TRANSFORMERS_OFFLINE", "1")
    from sentence_transformers import SentenceTransformer

    snap = _snapshot_dir()
    if snap is None:
        raise RuntimeError(
            "未找到本地 Embedding 模型 BAAI/bge-small-zh-v1.5。"
            "请确认 HuggingFace 缓存存在，或设置 LIGHTRAG_EMBEDDING_PATH 指向模型目录。"
        )
    return SentenceTransformer(str(snap), local_files_only=True)


def _encode_sync(texts: list[str]) -> np.ndarray:
    model = _load_embedder()
    vectors = model.encode(texts, normalize_embeddings=True)
    array = np.asarray(vectors, dtype=np.float32)
    if array.ndim == 1:
        array = array.reshape(1, -1)
    return array


async def embedding_func(texts: list[str], embedding_dim: int | None = None) -> np.ndarray:
    """LightRAG 要求返回 shape=(len(texts), dim) 的二维数组。"""
    _ = embedding_dim
    return await asyncio.to_thread(_encode_sync, texts)


def get_embedding_func():
    from lightrag.utils import wrap_embedding_func_with_attrs

    wrapped = wrap_embedding_func_with_attrs(
        embedding_dim=EMBEDDING_DIM,
        max_token_size=EMBEDDING_MAX_TOKENS,
        model_name=EMBEDDING_MODEL_ID,
    )(embedding_func)
    return wrapped


async def llm_model_func(
    prompt: str,
    system_prompt: str | None = None,
    history_messages: list[dict[str, Any]] | None = None,
    keyword_extraction: bool = False,
    **kwargs: Any,
) -> str:
    """把 LightRAG 的调用转到当前 .env 里的 OpenAI 兼容接口。"""
    load_env()
    from lightrag.llm.openai import openai_complete_if_cache

    allowed = {}
    for key in ("max_tokens", "response_format", "temperature", "timeout"):
        if key in kwargs and kwargs[key] is not None:
            allowed[key] = kwargs[key]

    return await openai_complete_if_cache(
        os.environ["LLM_MODEL"],
        prompt,
        system_prompt=system_prompt,
        history_messages=history_messages or [],
        keyword_extraction=keyword_extraction,
        base_url=os.environ["LLM_API_BASE"],
        api_key=os.environ["LLM_API_KEY"],
        **allowed,
    )
