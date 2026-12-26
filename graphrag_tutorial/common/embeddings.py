"""
本地哈希向量，与 langchain_project 的 LocalHashEmbeddings 同一思路。
离线可跑；语义弱，正式项目请换真实 embedding。
"""
from __future__ import annotations

import hashlib
import math
import re


def tokenize(text: str) -> list[str]:
    text = text.lower()
    text = re.sub(r"\s+", " ", text).strip()
    parts = re.findall(r"[\u4e00-\u9fff]|[a-z0-9]+", text)
    grams: list[str] = []
    for p in parts:
        grams.append(p)
        if len(p) > 1:
            grams.extend(p[i : i + 2] for i in range(len(p) - 1))
    grams.extend(parts[i] + "_" + parts[i + 1] for i in range(len(parts) - 1))
    return grams or ["_empty_"]


def embed(text: str, dim: int = 256) -> list[float]:
    vec = [0.0] * dim
    for g in tokenize(text):
        h = hashlib.md5(g.encode("utf-8")).hexdigest()
        idx = int(h[:8], 16) % dim
        sign = 1.0 if int(h[8:10], 16) % 2 == 0 else -1.0
        vec[idx] += sign
    norm = math.sqrt(sum(x * x for x in vec)) or 1.0
    return [x / norm for x in vec]


def cosine(a: list[float], b: list[float]) -> float:
    return sum(x * y for x, y in zip(a, b))
