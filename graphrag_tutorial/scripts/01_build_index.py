"""
【实验 1】从样例文档构建教学索引

覆盖知识点：
- Document / TextUnit / Entity / Relationship / Community / Community Report
- 种子图如何对应原文
- 索引落盘位置

运行：python scripts/01_build_index.py
（离线可跑）
"""
from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from common.index_store import build_seed_index, load_source_documents, save_index
from common.paths import INDEX_PATH


def main() -> None:
    docs = load_source_documents()
    print(f"加载了 {len(docs)} 篇文档：")
    for d in docs:
        print(f"- {d['source']} ({len(d['text'])} 字)")

    index = build_seed_index()
    save_index(index)
    print("\n索引已写入:", INDEX_PATH)
    print(f"TextUnit: {len(index['text_units'])}")
    print(f"Entity: {len(index['entities'])}")
    print(f"Relationship: {len(index['relationships'])}")
    print(f"Community: {len(index['communities'])}")
    print("\n说明：本实验用人工对齐的种子图，模拟 GraphRAG 抽取完成后的索引。")
    print("真实系统会用 LLM 从 TextUnit 抽取实体和关系，再做社区发现与报告生成。")


if __name__ == "__main__":
    main()
