"""按顺序运行全部离线实验。"""
from __future__ import annotations

import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SCRIPTS = [
    "01_handshake.py",
    "02_list_and_call_tools.py",
    "03_read_resources.py",
    "04_get_prompt.py",
    "05_error_paths.py",
]


def main() -> None:
    for name in SCRIPTS:
        print("\n" + "#" * 60, flush=True)
        print("运行", name, flush=True)
        print("#" * 60, flush=True)
        completed = subprocess.run(
            [sys.executable, str(ROOT / "scripts" / name)],
            cwd=ROOT,
        )
        if completed.returncode != 0:
            raise SystemExit(completed.returncode)


if __name__ == "__main__":
    main()
