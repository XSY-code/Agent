"""按顺序运行全部实验。实验 1、3 可离线；其余需要 LLM。"""
from __future__ import annotations

import runpy
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SCRIPTS = [
    "01_env_check.py",
    "02_build_index.py",
    "03_inspect_storage.py",
    "04_query_modes.py",
    "05_inspect_context.py",
    "06_update_and_delete.py",
]


def main() -> int:
    sys.path.insert(0, str(ROOT))
    for name in SCRIPTS:
        print("\n" + "#" * 70)
        print("运行", name)
        print("#" * 70)
        runpy.run_path(str(ROOT / "scripts" / name), run_name="__main__")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
