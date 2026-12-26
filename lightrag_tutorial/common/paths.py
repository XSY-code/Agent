"""路径常量。"""
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = PROJECT_ROOT / "data"
DOCS_DIR = DATA_DIR / "docs"
EXTRA_DIR = DATA_DIR / "extra"
WORKING_DIR = PROJECT_ROOT / "rag_storage"
REPO_ROOT = PROJECT_ROOT.parent
