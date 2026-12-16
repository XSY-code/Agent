"""
本地可运行的简易 Embeddings，不依赖付费 Embedding API。

实现思路：字符 n-gram 哈希到固定维度，再做 L2 归一化。
- 优点：离线、无密钥、足够演示「向量化 → 入库 → 相似度检索」整条链路
- 缺点：语义质量远低于 sentence-transformers / OpenAI embeddings
正式项目请换成真实 embedding 模型（见 04_rag 课时说明）。
"""
from __future__ import annotations

import hashlib
import math
import re
from typing import List

from langchain_core.embeddings import Embeddings


def _tokenize(text: str) -> list[str]:
    text = text.lower()
    text = re.sub(r"\s+", " ", text).strip()
    # 中英混合：按字/词粗切
    parts = re.findall(r"[\u4e00-\u9fff]|[a-z0-9]+", text)
    grams: list[str] = []
    for p in parts:
        if len(p) == 1:
            grams.append(p)
        else:
            grams.append(p)
            for i in range(len(p) - 1):
                grams.append(p[i : i + 2])
    # bigrams of tokens
    for i in range(len(parts) - 1):
        grams.append(parts[i] + "_" + parts[i + 1])
    return grams or ["_empty_"]


class LocalHashEmbeddings(Embeddings):
    """固定维度的本地哈希向量。"""

    def __init__(self, dim: int = 256):
        self.dim = dim

    def _embed_one(self, text: str) -> list[float]:
        vec = [0.0] * self.dim
        for g in _tokenize(text):
            h = hashlib.md5(g.encode("utf-8")).hexdigest()
            idx = int(h[:8], 16) % self.dim
            sign = 1.0 if int(h[8:10], 16) % 2 == 0 else -1.0
            vec[idx] += sign
        # L2 normalize
        norm = math.sqrt(sum(x * x for x in vec)) or 1.0
        return [x / norm for x in vec]

    def embed_documents(self, texts: List[str]) -> List[List[float]]:
        return [self._embed_one(t) for t in texts]

    def embed_query(self, text: str) -> List[float]:
        return self._embed_one(text)
