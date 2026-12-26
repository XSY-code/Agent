"""索引的构建、落盘与加载。"""
from __future__ import annotations

import json
from collections import defaultdict
from typing import Any

from common.embeddings import embed
from common.paths import DOCS_DIR, INDEX_DIR, INDEX_PATH
from common.seed_data import COMMUNITIES, ENTITIES, RELATIONSHIPS, TEXT_UNITS


def load_source_documents() -> list[dict[str, str]]:
    docs = []
    for path in sorted(DOCS_DIR.glob("*.txt")):
        docs.append({"source": path.name, "text": path.read_text(encoding="utf-8")})
    return docs


def _attach_embeddings(index: dict[str, Any]) -> dict[str, Any]:
    for ent in index["entities"]:
        blob = " ".join([ent["title"], ent["type"], ent["description"], *ent.get("aliases", [])])
        ent["embedding"] = embed(blob)
    for tu in index["text_units"]:
        tu["embedding"] = embed(tu["text"])
    for comm in index["communities"]:
        comm["embedding"] = embed(comm["title"] + " " + comm["report"])
    return index


def build_seed_index() -> dict[str, Any]:
    """用种子图组装 GraphRAG 风格索引。"""
    docs = load_source_documents()
    source_by_name = {d["source"]: d["text"] for d in docs}

    text_units = []
    for tu in TEXT_UNITS:
        item = dict(tu)
        # 检索和展示时尽量用完整原文，种子 text 只作摘要对照。
        item["full_text"] = source_by_name.get(tu["source"], tu["text"])
        text_units.append(item)

    entity_to_communities: dict[str, list[str]] = defaultdict(list)
    for comm in COMMUNITIES:
        for eid in comm["entity_ids"]:
            entity_to_communities[eid].append(comm["id"])

    index = {
        "meta": {
            "name": "xinghe-graphrag-seed",
            "mode": "seed",
            "note": "教学用种子图，对应 Microsoft GraphRAG 的实体/关系/社区/社区报告。",
        },
        "documents": docs,
        "text_units": text_units,
        "entities": [dict(e) for e in ENTITIES],
        "relationships": [dict(r) for r in RELATIONSHIPS],
        "communities": [dict(c) for c in COMMUNITIES],
        "entity_to_communities": dict(entity_to_communities),
    }
    return _attach_embeddings(index)


def save_index(index: dict[str, Any]) -> None:
    INDEX_DIR.mkdir(parents=True, exist_ok=True)
    INDEX_PATH.write_text(json.dumps(index, ensure_ascii=False, indent=2), encoding="utf-8")


def load_index() -> dict[str, Any]:
    if not INDEX_PATH.exists():
        index = build_seed_index()
        save_index(index)
        return index
    return json.loads(INDEX_PATH.read_text(encoding="utf-8"))


def entity_map(index: dict[str, Any]) -> dict[str, dict[str, Any]]:
    return {e["id"]: e for e in index["entities"]}


def text_unit_map(index: dict[str, Any]) -> dict[str, dict[str, Any]]:
    return {t["id"]: t for t in index["text_units"]}


def community_map(index: dict[str, Any]) -> dict[str, dict[str, Any]]:
    return {c["id"]: c for c in index["communities"]}


def neighbors(index: dict[str, Any], entity_id: str) -> list[tuple[dict[str, Any], str]]:
    """返回 (关系, 对端实体id)。图按无向扩展，贴近 Local Search 的 fan-out。"""
    out = []
    for rel in index["relationships"]:
        if rel["source"] == entity_id:
            out.append((rel, rel["target"]))
        elif rel["target"] == entity_id:
            out.append((rel, rel["source"]))
    return out
