"""
【第2部分·核心组件】工具（Tools）

覆盖知识点：
- @tool 定义工具；参数类型与 docstring 是给模型的说明书
- 自定义工具名/描述；工具返回值与错误处理
- 读取本地文件的实用工具
- ToolRuntime / 上下文的概念提示（进阶在第3、5部分展开）

运行：python 02_core/03_tools.py
"""
from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from langchain.tools import tool

from common.paths import DATA_DIR, PROJECT_ROOT


@tool
def add(a: float, b: float) -> float:
    """计算两个数的和。"""
    return a + b


@tool("read_text_file", description="读取本地 UTF-8 文本文件并返回内容。")
def read_text_file(path: str) -> str:
    """读取本地文本文件。"""
    p = Path(path)
    if not p.is_file():
        # 返回可读错误，便于模型或调用方处理
        return f"错误：文件不存在 → {p}"
    try:
        return p.read_text(encoding="utf-8")
    except Exception as e:  # noqa: BLE001
        return f"错误：读取失败 → {type(e).__name__}: {e}"


@tool
def list_dir(path: str) -> str:
    """列出目录下的文件名（非递归）。"""
    p = Path(path)
    if not p.is_dir():
        return f"错误：不是目录 → {p}"
    names = sorted(x.name for x in p.iterdir())
    return "\n".join(names) if names else "(空目录)"


def main() -> None:
    print("=" * 60)
    print("1) 工具元数据（模型看到的 name / description / schema）")
    print("=" * 60)
    for t in (add, read_text_file, list_dir):
        print(f"- name={t.name}")
        print(f"  description={t.description}")
        print(f"  args_schema={t.args_schema.model_json_schema() if t.args_schema else None}")

    print("\n" + "=" * 60)
    print("2) 直接调用工具（不经过模型）")
    print("=" * 60)
    print("add.invoke({a: 1.5, b: 2.5}) =", add.invoke({"a": 1.5, "b": 2.5}))

    sample = DATA_DIR / "sample_notes_for_tools.txt"
    print("read_text_file →")
    print(read_text_file.invoke({"path": str(sample)}))

    print("list_dir(data/sample_docs) →")
    print(list_dir.invoke({"path": str(DATA_DIR / "sample_docs")}))

    print("\n不存在的文件 →")
    print(read_text_file.invoke({"path": str(PROJECT_ROOT / "no_such_file.txt")}))

    print("\n下一步：把这些工具传给 create_agent（见 02_core/04_create_agent.py）")


if __name__ == "__main__":
    main()
