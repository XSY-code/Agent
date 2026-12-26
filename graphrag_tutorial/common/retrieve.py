"""向量检索、Local Search、Global Search。"""
from __future__ import annotations

from typing import Any

from common.embeddings import cosine, embed
from common.index_store import community_map, entity_map, neighbors, text_unit_map


def vector_search(index: dict[str, Any], query: str, k: int = 2) -> list[dict[str, Any]]:
    """经典 RAG：把每篇文档当成一块，按向量相似度取 top-k。"""
    q = embed(query)
    scored = []
    for tu in index["text_units"]:
        text = tu.get("full_text") or tu["text"]
        scored.append(
            {
                "id": tu["id"],
                "source": tu["source"],
                "text": text,
                "score": cosine(q, tu.get("embedding") or embed(text)),
            }
        )
    scored.sort(key=lambda x: x["score"], reverse=True)
    return scored[:k]


# 公司/部门节点度数高，只收录、不继续向外扩散，避免 2 跳扫到全图。
HUB_ENTITY_IDS = {"e_xinghe", "e_travel_dept", "e_proc_dept", "e_fin_dept"}


def _keyword_hit_len(query: str, ent: dict[str, Any]) -> int:
    names = [ent["title"], *ent.get("aliases", [])]
    hits = [name for name in names if name and name in query]
    return max((len(name) for name in hits), default=0)


def _entity_score(query: str, q_vec: list[float], ent: dict[str, Any]) -> float:
    hit_len = _keyword_hit_len(query, ent)
    semantic = cosine(q_vec, ent.get("embedding") or embed(ent["title"] + ent["description"]))
    # 标题/别名命中优先，长匹配优于短匹配。
    return hit_len * 10.0 + semantic


def pick_seed_entities(index: dict[str, Any], query: str, k: int = 3) -> list[dict[str, Any]]:
    q_vec = embed(query)
    ranked = []
    for ent in index["entities"]:
        ranked.append({**ent, "score": _entity_score(query, q_vec, ent)})
    ranked.sort(key=lambda x: x["score"], reverse=True)

    keyword_hits = [e for e in ranked if _keyword_hit_len(query, e) > 0]
    if keyword_hits:
        return keyword_hits[:k]
    # 没有标题命中时只取最相近的 1 个入口，避免弱向量把无关实体带进来。
    return ranked[:1]


def local_search(
    index: dict[str, Any],
    query: str,
    k_entities: int = 3,
    hops: int = 2,
) -> dict[str, Any]:
    """
    简化版 Local Search：
    1. 用问题找到入口实体
    2. 沿关系扩展 hops 跳
    3. 收集实体、关系、原文 TextUnit、社区报告
    """
    seeds = pick_seed_entities(index, query, k=k_entities)
    selected_ids = {e["id"] for e in seeds}
    frontier = set(selected_ids)
    collected_rels: dict[str, dict[str, Any]] = {}

    for _ in range(hops):
        nxt = set()
        for eid in frontier:
            if eid in HUB_ENTITY_IDS and eid not in {e["id"] for e in seeds}:
                continue
            for rel, other in neighbors(index, eid):
                collected_rels[rel["id"]] = rel
                if other not in selected_ids:
                    nxt.add(other)
        selected_ids.update(nxt)
        frontier = nxt

    entities = entity_map(index)
    tus = text_unit_map(index)
    comms = community_map(index)

    related_tu_ids: list[str] = []
    for eid in selected_ids:
        for tid in entities[eid].get("text_unit_ids", []):
            if tid not in related_tu_ids:
                related_tu_ids.append(tid)
    for rel in collected_rels.values():
        for tid in rel.get("text_unit_ids", []):
            if tid not in related_tu_ids:
                related_tu_ids.append(tid)

    related_comm_ids: list[str] = []
    mapping = index.get("entity_to_communities", {})
    for eid in selected_ids:
        for cid in mapping.get(eid, []):
            if cid not in related_comm_ids:
                related_comm_ids.append(cid)

    return {
        "query": query,
        "seed_entities": seeds,
        "entities": [entities[i] for i in selected_ids],
        "relationships": list(collected_rels.values()),
        "text_units": [tus[i] for i in related_tu_ids],
        "communities": [comms[i] for i in related_comm_ids],
    }


def global_search(index: dict[str, Any], query: str) -> dict[str, Any]:
    """
    简化版 Global Search：全局问题不靠原文 top-k，
    而是把某一层的社区报告全部交给后续汇总。
    """
    reports = []
    q_vec = embed(query)
    for comm in index["communities"]:
        reports.append(
            {
                "id": comm["id"],
                "title": comm["title"],
                "report": comm["report"],
                "score": cosine(q_vec, comm.get("embedding") or embed(comm["report"])),
            }
        )
    reports.sort(key=lambda x: x["score"], reverse=True)
    return {"query": query, "community_reports": reports}


def format_vector_hits(hits: list[dict[str, Any]]) -> str:
    parts = []
    for i, hit in enumerate(hits, 1):
        parts.append(f"[{i}] ({hit['source']}, score={hit['score']:.3f})\n{hit['text']}")
    return "\n\n".join(parts)


def format_local_context(result: dict[str, Any]) -> str:
    lines = ["## 入口实体"]
    for e in result["seed_entities"]:
        lines.append(f"- {e['title']} ({e['type']}) score={e['score']:.3f}")

    lines.append("\n## 扩展后的实体")
    for e in sorted(result["entities"], key=lambda x: x["title"]):
        lines.append(f"- {e['title']} ({e['type']}): {e['description']}")

    emap = {e["id"]: e["title"] for e in result["entities"]}
    # 关系两端可能都在扩展集中
    lines.append("\n## 关系")
    for rel in result["relationships"]:
        src = emap.get(rel["source"], rel["source"])
        tgt = emap.get(rel["target"], rel["target"])
        lines.append(f"- {src} -[{rel['rel']}]-> {tgt}: {rel['description']}")

    lines.append("\n## 关联原文")
    for tu in result["text_units"]:
        text = tu.get("full_text") or tu["text"]
        lines.append(f"[{tu['source']}]\n{text}")

    lines.append("\n## 社区报告")
    for comm in result["communities"]:
        lines.append(f"[{comm['title']}] {comm['report']}")
    return "\n".join(lines)


def format_global_context(result: dict[str, Any]) -> str:
    parts = []
    for i, item in enumerate(result["community_reports"], 1):
        parts.append(f"[{i}] {item['title']}\n{item['report']}")
    return "\n\n".join(parts)


def context_covers(text: str, facts: list[str]) -> dict[str, bool]:
    return {fact: fact in text for fact in facts}
