"""
【实验 3】查看 LightRAG 落盘产物

覆盖知识点：
- 四类存储：KV / Vector / Graph / Doc Status
- 文本块、实体、关系如何分开保存
- 图谱文件 graph_chunk_entity_relation.graphml

运行：python scripts/03_inspect_storage.py
先完成实验 2。本脚本只读本地文件，不再调用 LLM。
"""
from __future__ import annotations

import json
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from common.env import configure_stdio
from common.paths import WORKING_DIR
from common.rag import index_ready

NS = {"g": "http://graphml.graphdrawing.org/xmlns"}


def load_json(name: str):
    path = WORKING_DIR / name
    if not path.exists():
        return None
    return json.loads(path.read_text(encoding="utf-8"))


def preview_mapping(title: str, data, limit: int = 5) -> None:
    print("\n" + "=" * 60)
    print(title)
    print("=" * 60)
    if not data:
        print("(无数据)")
        return
    print("条目数:", len(data))
    for i, (key, value) in enumerate(data.items()):
        if i >= limit:
            print("...")
            break
        if isinstance(value, dict):
            snippet = value.get("content") or value.get("description") or value.get("entity_name") or str(value)[:80]
        else:
            snippet = str(value)[:80]
        print(f"- {key}: {str(snippet).replace(chr(10), ' ')[:80]}")


def inspect_graph() -> None:
    path = WORKING_DIR / "graph_chunk_entity_relation.graphml"
    print("\n" + "=" * 60)
    print("GRAPH_STORAGE  graph_chunk_entity_relation.graphml")
    print("=" * 60)
    if not path.exists():
        print("(无图谱文件)")
        return
    root = ET.parse(path).getroot()
    nodes = root.findall(".//g:node", NS)
    edges = root.findall(".//g:edge", NS)
    print(f"节点 {len(nodes)}，边 {len(edges)}")
    print("部分节点:")
    for node in nodes[:12]:
        print("-", node.attrib.get("id"))
    print("部分关系:")
    for edge in edges[:8]:
        print(f"- {edge.attrib.get('source')} -> {edge.attrib.get('target')}")


def main() -> None:
    configure_stdio()
    if not index_ready():
        print("还没有索引。请先运行 python scripts/02_build_index.py")
        raise SystemExit(1)

    print("工作目录:", WORKING_DIR)
    print("目录内文件:")
    for path in sorted(WORKING_DIR.glob("*")):
        if path.is_file():
            print(f"- {path.name} ({path.stat().st_size} bytes)")

    preview_mapping("KV  full_docs", load_json("kv_store_full_docs.json"))
    preview_mapping("KV  text_chunks", load_json("kv_store_text_chunks.json"))
    preview_mapping("KV  full_entities", load_json("kv_store_full_entities.json"))
    preview_mapping("KV  full_relations", load_json("kv_store_full_relations.json"))
    preview_mapping("DOC_STATUS", load_json("kv_store_doc_status.json"))
    inspect_graph()

    print("\n对照记忆：")
    print("- KV 保存原文、文本块、抽取缓存")
    print("- Vector 保存块 / 实体 / 关系向量，文件名以 vdb_ 开头")
    print("- Graph 保存实体关系图")
    print("- Doc Status 保存每篇文档的处理状态")
    print("\n下一步：python scripts/04_query_modes.py")


if __name__ == "__main__":
    main()
