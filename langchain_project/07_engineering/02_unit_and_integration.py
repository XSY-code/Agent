"""
【第7部分·工程化】单元测试与集成测试说明 + 可运行自检

覆盖知识点：
- 单元测试：测工具/切分等纯逻辑
- 集成测试：真实调用模型（昂贵，可标记 skip）
- 本文件既可直接运行，也配合 pytest 测试模块

运行：python 07_engineering/02_unit_and_integration.py
或：pytest 07_engineering -q
"""
from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from langchain_text_splitters import RecursiveCharacterTextSplitter

from common.local_embeddings import LocalHashEmbeddings


def test_embeddings_dim_and_norm() -> None:
    emb = LocalHashEmbeddings(dim=64)
    v = emb.embed_query("hello 向量")
    assert len(v) == 64
    norm = sum(x * x for x in v) ** 0.5
    assert abs(norm - 1.0) < 1e-6


def test_splitter_produces_multiple_chunks() -> None:
    text = ("段落A。" * 20) + "\n\n" + ("段落B。" * 20)
    chunks = RecursiveCharacterTextSplitter(chunk_size=50, chunk_overlap=10).split_text(text)
    assert len(chunks) >= 2


def main() -> None:
    test_embeddings_dim_and_norm()
    test_splitter_produces_multiple_chunks()
    print("自检通过：embeddings 维度/范数、切分多块。")
    print("更完整用例见 07_engineering/test_*.py ，运行: pytest 07_engineering -q")


if __name__ == "__main__":
    main()
