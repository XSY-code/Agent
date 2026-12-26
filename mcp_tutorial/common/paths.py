from __future__ import annotations

from pathlib import Path

TUTORIAL_ROOT = Path(__file__).resolve().parents[1]
REPO_ROOT = TUTORIAL_ROOT.parent
DATA_DIR = TUTORIAL_ROOT / "data"
DOCS_DIR = DATA_DIR / "docs"
EXAMPLES_DIR = TUTORIAL_ROOT / "examples"
SERVER_PATH = EXAMPLES_DIR / "xinghe_server.py"
