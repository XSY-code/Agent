"""
【实验 2】把样例文档写入 LightRAG

覆盖知识点：
- initialize_storages / ainsert / finalize_storages
- 自定义文档 ID 与 file_paths 溯源
- 索引阶段会调用 LLM 做实体关系抽取

运行：python scripts/02_build_index.py
需要 LLM。首次运行会按文本块抽取图谱，耗时取决于模型速度。
"""
from __future__ import annotations

import asyncio
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from common.env import configure_stdio, require_llm_or_explain
from common.models import embedding_model_ready
from common.paths import WORKING_DIR
from common.rag import index_ready, load_sample_documents, rag_session


async def build() -> None:
    docs = load_sample_documents()
    print(f"准备写入 {len(docs)} 篇文档到 {WORKING_DIR}")
    async with rag_session(log_level="INFO") as rag:
        ids = [doc_id for doc_id, _, _ in docs]
        texts = [text for _, _, text in docs]
        file_paths = [name for _, name, _ in docs]
        track_id = await rag.ainsert(texts, ids=ids, file_paths=file_paths)
        labels = await rag.get_graph_labels()
        print("track_id:", track_id)
        print("图谱实体数:", len(labels))
        print("部分实体:", "、".join(labels[:12]) if labels else "(空)")


def main() -> None:
    configure_stdio()
    if not require_llm_or_explain("02_build_index"):
        raise SystemExit(1)
    if not embedding_model_ready():
        print("未找到本地 Embedding 模型，无法建索引。先运行 python scripts/01_env_check.py")
        raise SystemExit(1)
    if index_ready():
        print("检测到已有索引：", WORKING_DIR)
        print("如需重建，请先删除 rag_storage/ 后再运行本脚本。")
        print("继续复用现有索引做增量检查...")
    asyncio.run(build())
    print("\n索引已就绪。下一步：python scripts/03_inspect_storage.py")


if __name__ == "__main__":
    main()
