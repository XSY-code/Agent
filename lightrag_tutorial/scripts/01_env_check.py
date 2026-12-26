"""
【实验 1】检查 LightRAG 运行环境

覆盖知识点：
- lightrag-hku 是否可导入
- LLM 配置是否齐全（不打印密钥）
- 本地 Embedding 模型是否可离线加载
- 默认存储目录 rag_storage/

运行：python scripts/01_env_check.py
（离线可跑；加载 Embedding 时会读本地缓存）
"""
from __future__ import annotations

import importlib.metadata as md
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from common.env import configure_stdio, has_llm_config, load_env
from common.models import EMBEDDING_DIM, EMBEDDING_MODEL_ID, embedding_model_ready
from common.paths import DOCS_DIR, WORKING_DIR


def pkg_ver(name: str) -> str:
    try:
        return md.version(name)
    except Exception:
        return "(未安装)"


def main() -> None:
    configure_stdio()
    load_env()
    print("=" * 60)
    print("1) Python 与关键包")
    print("=" * 60)
    print("Python:", sys.version.split()[0])
    for name in ["lightrag-hku", "openai", "sentence-transformers", "numpy"]:
        print(f"{name}: {pkg_ver(name)}")

    print("\n" + "=" * 60)
    print("2) 模型配置")
    print("=" * 60)
    print("LLM 已配置:" , "是" if has_llm_config() else "否")
    print("Embedding 模型:", EMBEDDING_MODEL_ID)
    print("本地缓存可用:", "是" if embedding_model_ready() else "否")
    print("向量维度:", EMBEDDING_DIM)

    if embedding_model_ready():
        from common.models import _encode_sync

        vec = _encode_sync(["赵敏是采购部经理"])
        print("试编码 shape:", tuple(vec.shape))

    print("\n" + "=" * 60)
    print("3) 样例文档与工作目录")
    print("=" * 60)
    docs = sorted(DOCS_DIR.glob("*.txt"))
    print(f"样例文档 {len(docs)} 篇：")
    for path in docs:
        print(f"- {path.name}")
    print("WORKING_DIR:", WORKING_DIR)
    print("\n下一步：配置好 LLM 后运行 python scripts/02_build_index.py")


if __name__ == "__main__":
    main()
