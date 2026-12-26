"""
【实验 6】增量插入与按文档删除

覆盖知识点：
- 新文档走同一套抽取流程后并入旧图
- adelete_by_doc_id 会重建受影响的实体和关系
- 图谱更新不必推倒整个索引

运行：python scripts/06_update_and_delete.py
需要 LLM。
"""
from __future__ import annotations

import asyncio
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from common.env import configure_stdio, require_llm_or_explain
from common.paths import EXTRA_DIR
from common.rag import index_ready, make_query_param, rag_session

EXTRA_ID = "06_法务会签"
QUESTION = "合同变更需要谁会签？"


async def run() -> None:
    extra_path = EXTRA_DIR / "06_法务会签.txt"
    extra_text = extra_path.read_text(encoding="utf-8")

    async with rag_session() as rag:
        before = await rag.get_graph_labels()
        print("插入前实体数:", len(before))
        print("插入前是否已有「周琪」:", "周琪" in before)

        print("\n增量插入", extra_path.name)
        await rag.ainsert(extra_text, ids=[EXTRA_ID], file_paths=[extra_path.name])
        after_insert = await rag.get_graph_labels()
        print("插入后实体数:", len(after_insert))
        print("插入后是否已有「周琪」:", "周琪" in after_insert)

        result = await rag.aquery_data(QUESTION, param=make_query_param("mix"))
        entities = [item.get("entity_name") for item in (result.get("data") or {}).get("entities") or []]
        print("查询命中实体:", "、".join(entities[:10]) or "(无)")

        answer = await rag.aquery(QUESTION, param=make_query_param("mix"))
        print("回答:", answer)

        print("\n删除文档", EXTRA_ID)
        deletion = await rag.adelete_by_doc_id(EXTRA_ID)
        print("删除结果:", getattr(deletion, "status", deletion))
        after_delete = await rag.get_graph_labels()
        print("删除后实体数:", len(after_delete))
        print("删除后是否还保留「周琪」:", "周琪" in after_delete)
        print("说明：若「周琪」只出现在这篇补充文档里，删除后通常会从图谱中消失。")


def main() -> None:
    configure_stdio()
    if not require_llm_or_explain("06_update_and_delete"):
        raise SystemExit(1)
    if not index_ready():
        print("还没有索引。请先运行 python scripts/02_build_index.py")
        raise SystemExit(1)
    asyncio.run(run())
    print("\n下一步：阅读 06_练习与检查清单.md")


if __name__ == "__main__":
    main()
