"""
【实验 3】Local Search：从实体入口沿图扩展

覆盖知识点：
- 入口实体
- 多跳扩展
- 把实体、关系、原文、社区报告组装成上下文

运行：python scripts/03_local_search.py
（离线可跑）
"""
from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from common.index_store import load_index
from common.retrieve import format_local_context, local_search


QUESTION = "星河差旅系统酒店查询失败后，若要切换备用供应商，应该由谁批准？"


def main() -> None:
    index = load_index()
    result = local_search(index, QUESTION, k_entities=3, hops=2)
    print("问题:", QUESTION)
    print()
    print(format_local_context(result))


if __name__ == "__main__":
    main()
