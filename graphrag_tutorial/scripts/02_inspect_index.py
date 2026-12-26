"""
【实验 2】检查索引产物

覆盖知识点：
- 实体、关系、溯源 TextUnit
- 社区与社区报告
- 从某个实体看出去的邻居

运行：python scripts/02_inspect_index.py
（离线可跑）
"""
from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from common.index_store import entity_map, load_index, neighbors


def main() -> None:
    index = load_index()
    entities = entity_map(index)

    print("=" * 60)
    print("实体")
    print("=" * 60)
    for ent in index["entities"]:
        print(f"- {ent['title']} [{ent['type']}] {ent['description']}")

    print("\n" + "=" * 60)
    print("关系")
    print("=" * 60)
    for rel in index["relationships"]:
        src = entities[rel["source"]]["title"]
        tgt = entities[rel["target"]]["title"]
        print(f"- {src} -[{rel['rel']}]-> {tgt}")

    print("\n" + "=" * 60)
    print("社区报告")
    print("=" * 60)
    for comm in index["communities"]:
        titles = [entities[i]["title"] for i in comm["entity_ids"]]
        print(f"\n[{comm['title']}] 成员: {', '.join(titles)}")
        print(comm["report"])

    focus = "e_incident"
    print("\n" + "=" * 60)
    print(f"从「{entities[focus]['title']}」看出去的 1 跳邻居")
    print("=" * 60)
    for rel, other in neighbors(index, focus):
        print(f"- {rel['rel']}: {entities[other]['title']}  |  {rel['description']}")


if __name__ == "__main__":
    main()
