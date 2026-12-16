"""
【第4部分·RAG】文档切分

可以按字符、token、按文档结构、按句子切分

覆盖知识点：
- RecursiveCharacterTextSplitter：chunk_size / chunk_overlap
- 按字符切分；可选按 token（需 tiktoken，可选）
- 切分取舍：太大不准，太小缺上下文

运行：python 04_rag/02_chunking.py
（离线可跑）
"""
from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from langchain_text_splitters import RecursiveCharacterTextSplitter

from common.paths import SAMPLE_DOCS_DIR


def main() -> None:
    text = (SAMPLE_DOCS_DIR / "rag_faq.txt").read_text(encoding="utf-8")
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=120,
        chunk_overlap=30,
        separators=["\n\n", "\n", "。", "？", " ", ""],
    )
    chunks = splitter.split_text(text)
    print(f"原文 {len(text)} 字符 → {len(chunks)} 块\n")
    for i, c in enumerate(chunks):
        print(f"--- chunk[{i}] ({len(c)} chars) ---")
        print(c)
        print()

    # 可选：按 token 切分
    try:
        tok_splitter = RecursiveCharacterTextSplitter.from_tiktoken_encoder(
            chunk_size=50,
            chunk_overlap=10,
        )
        tok_chunks = tok_splitter.split_text(text)
        print(f"tiktoken 路径：{len(tok_chunks)} 块（已安装 tiktoken）")
    except Exception as e:  # noqa: BLE001
        print("tiktoken 可选路径未启用:", type(e).__name__, "-", e)
        print("如需：pip install tiktoken")


if __name__ == "__main__":
    main()
