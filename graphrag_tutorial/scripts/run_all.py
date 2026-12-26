"""按顺序运行全部离线实验。"""
from __future__ import annotations

import runpy
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SCRIPTS = [
    "01_build_index.py",
    "02_inspect_index.py",
    "03_local_search.py",
    "04_compare_retrieve.py",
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
