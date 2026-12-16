"""项目路径常量。"""
from pathlib import Path

# langchain_project/ 根目录
PROJECT_ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = PROJECT_ROOT / "data"
SAMPLE_DOCS_DIR = DATA_DIR / "sample_docs"


def ensure_sys_path() -> None:
    """保证从任意工作目录运行课时脚本时能 import common。"""
    import sys

    root = str(PROJECT_ROOT)
    if root not in sys.path:
        sys.path.insert(0, root)
