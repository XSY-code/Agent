"""批量运行不依赖 LLM 的课时，用于冒烟验证。"""
from __future__ import annotations

import runpy
import sys
import traceback
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

OFFLINE = [
    "01_basics/01_env_and_ecosystem.py",
    "02_core/02_messages.py",
    "02_core/03_tools.py",
    "04_rag/01_concepts_and_load.py",
    "04_rag/02_chunking.py",
    "04_rag/03_embeddings_and_store.py",
    "04_rag/04_query_and_retrieve.py",
    "04_rag/05_retrieval_quality.py",
    "05_advanced/03_guardrails.py",
    "05_advanced/04_mcp_optional.py",
    "05_advanced/05_multi_agent.py",
    "06_langgraph/01_graph_basics.py",
    "06_langgraph/02_state_and_reducers.py",
    "06_langgraph/03_nodes_and_edges.py",
    "06_langgraph/04_send_and_command.py",
    "06_langgraph/05_persistence.py",
    "06_langgraph/06_interrupt_and_retry.py",
    "07_engineering/01_observability.py",
    "07_engineering/02_unit_and_integration.py",
    "07_engineering/03_evaluation.py",
]


def main() -> int:
    failed = []
    for rel in OFFLINE:
        path = ROOT / rel
        print("\n" + "#" * 70)
        print("RUN", rel)
        print("#" * 70)
        try:
            runpy.run_path(str(path), run_name="__main__")
        except SystemExit as e:
            if e.code not in (0, None):
                failed.append((rel, f"SystemExit {e.code}"))
        except Exception:
            traceback.print_exc()
            failed.append((rel, "exception"))
    print("\n=== SUMMARY ===")
    print("total", len(OFFLINE), "failed", len(failed))
    for rel, why in failed:
        print("FAIL", rel, why)
    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main())
