"""统计 CSV 文件的概况，可选按某一列分组汇总。

只使用 Python 标准库。

用法：
    python summarize_csv.py <csv文件路径>
    python summarize_csv.py <csv文件路径> --group-by <列名>

示例：
    python summarize_csv.py examples/data/sales.csv --group-by 地区
"""

import argparse
import csv
import sys
from collections import defaultdict
from pathlib import Path


def setup_stdout() -> None:
    """尽量让中文在 Windows 控制台正常显示。"""
    for stream in (sys.stdout, sys.stderr):
        try:
            stream.reconfigure(encoding="utf-8")
        except (AttributeError, ValueError):
            pass


def to_number(value: str):
    """能转成数字就返回 float，否则返回 None。"""
    value = value.strip()
    if value == "":
        return None
    try:
        return float(value)
    except ValueError:
        return None


def read_rows(path: Path):
    with path.open("r", encoding="utf-8-sig", newline="") as f:
        reader = csv.DictReader(f)
        if reader.fieldnames is None:
            return [], []
        rows = list(reader)
        return list(reader.fieldnames), rows


def numeric_columns(columns, rows):
    """一列中所有非空值都能转成数字，且至少有一个数字，就认为是数值列。"""
    result = []
    for col in columns:
        values = [r.get(col, "") or "" for r in rows]
        non_empty = [v for v in values if v.strip() != ""]
        if non_empty and all(to_number(v) is not None for v in non_empty):
            result.append(col)
    return result


def fmt(x: float) -> str:
    return str(int(x)) if float(x).is_integer() else f"{x:.2f}"


def stats_line(values) -> str:
    return (
        f"合计 {fmt(sum(values))}，平均 {fmt(sum(values) / len(values))}，"
        f"最小 {fmt(min(values))}，最大 {fmt(max(values))}"
    )


def main() -> int:
    setup_stdout()
    parser = argparse.ArgumentParser(description="统计 CSV 文件概况")
    parser.add_argument("csv_path", help="CSV 文件路径")
    parser.add_argument("--group-by", dest="group_by", help="按这一列分组汇总")
    args = parser.parse_args()

    path = Path(args.csv_path)
    if not path.is_file():
        print(f"错误：文件不存在：{path}")
        return 1

    try:
        columns, rows = read_rows(path)
    except UnicodeDecodeError:
        print("错误：无法按 UTF-8 解码文件，请把文件另存为 UTF-8 编码的 CSV。")
        return 1
    except csv.Error as exc:
        print(f"错误：无法解析 CSV 文件：{exc}")
        return 1

    if not columns:
        print("错误：文件为空，没有表头。")
        return 1

    print(f"文件：{path}")
    print(f"数据行数：{len(rows)}")
    print(f"列名：{', '.join(columns)}")

    print("缺失值：")
    any_missing = False
    for col in columns:
        missing = sum(1 for r in rows if (r.get(col) or "").strip() == "")
        if missing:
            any_missing = True
            print(f"  - {col}：{missing} 个")
    if not any_missing:
        print("  - 无")

    num_cols = numeric_columns(columns, rows)
    print("数值列统计：")
    if not num_cols:
        print("  - 没有数值列")
    for col in num_cols:
        values = [to_number(r.get(col) or "") for r in rows]
        values = [v for v in values if v is not None]
        print(f"  - {col}：{stats_line(values)}")

    if args.group_by:
        if args.group_by not in columns:
            print(f"错误：分组列不存在：{args.group_by}。可用列名：{', '.join(columns)}")
            return 1
        print(f"按“{args.group_by}”分组：")
        groups = defaultdict(list)
        for r in rows:
            key = (r.get(args.group_by) or "").strip() or "（空）"
            groups[key].append(r)
        for key in sorted(groups):
            members = groups[key]
            parts = [f"{len(members)} 行"]
            for col in num_cols:
                if col == args.group_by:
                    continue
                values = [to_number(r.get(col) or "") for r in members]
                values = [v for v in values if v is not None]
                if values:
                    parts.append(f"{col} 合计 {fmt(sum(values))}")
            print(f"  - {key}：{'，'.join(parts)}")

    return 0


if __name__ == "__main__":
    sys.exit(main())
