"""演示 agent skill 的渐进式加载。

只使用 Python 标准库。过程分三步：
1. 扫描示例 skill，只读取并显示每个 skill 的 name 和 description（第 1 层）。
2. 把用户请求和各个 description 比较，选出最匹配的 skill。
3. 只加载被选中 skill 的 SKILL.md 正文（第 2 层），并列出正文引用的辅助文件（第 3 层，按需读取）。

注意：这里的匹配算法是按关键词重合度打分的简化模拟，
真实的 agent 由模型根据语义判断是否使用某个 skill。

用法：
    python scripts/progressive_disclosure_demo.py
    python scripts/progressive_disclosure_demo.py "统计一下 sales.csv"
    python scripts/progressive_disclosure_demo.py --test
    python scripts/progressive_disclosure_demo.py --skills 某个目录 "请求"
"""

import argparse
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from skill_utils import (  # noqa: E402
    DEFAULT_SKILLS_DIR,
    TUTORIAL_ROOT,
    find_skill_dirs,
    read_body,
    read_frontmatter,
    setup_stdout,
)

DEFAULT_REQUEST = "帮我写一份本周周报"
TEST_FILE = TUTORIAL_ROOT / "examples" / "trigger_tests.json"

# 匹配时忽略的常见虚词（按二元组过滤）
STOP_BIGRAMS = {
    "用户", "要求", "使用", "当用", "时使", "时候", "一个", "这个", "一下",
    "帮我", "什么", "怎么", "可以", "需要", "进行", "或者", "以及", "用于",
    "根据", "提供", "包含", "内容", "不用于",
}
ASCII_STOP = {"the", "a", "an", "to", "of", "and", "or", "when", "use", "for"}

# 得分达到该值才认为匹配
THRESHOLD = 0.12


def features(text: str) -> set:
    """把文本切成特征：英文/数字单词 + 中文相邻两字组成的二元组。"""
    text = text.lower()
    feats = set()
    for word in re.findall(r"[a-z0-9]+", text):
        if word not in ASCII_STOP:
            feats.add(word)
    for chunk in re.findall(r"[\u4e00-\u9fff]+", text):
        if len(chunk) == 1:
            feats.add(chunk)
        for i in range(len(chunk) - 1):
            bg = chunk[i:i + 2]
            if bg not in STOP_BIGRAMS:
                feats.add(bg)
    return feats


def score(request: str, description: str) -> float:
    """请求中的特征有多大比例出现在 description 中。"""
    req = features(request)
    if not req:
        return 0.0
    desc = features(description)
    return len(req & desc) / len(req)


def scan_catalog(skills_root: Path, verbose: bool = True):
    """第 1 层：只读取 name 和 description。"""
    catalog = []
    for d in find_skill_dirs(skills_root):
        fm = read_frontmatter(d / "SKILL.md")
        catalog.append({
            "dir": d,
            "name": fm.get("name", d.name),
            "description": fm.get("description", ""),
        })
    if verbose:
        print("=" * 60)
        print(f"第 1 层：扫描 {skills_root}")
        print(f"发现 {len(catalog)} 个 skill。此时只读取 name 和 description，不读取正文：")
        for item in catalog:
            print(f"  - {item['name']}：{item['description']}")
    return catalog


def match(request: str, catalog, verbose: bool = True):
    scored = sorted(
        ((score(request, item["description"]), item) for item in catalog),
        key=lambda x: x[0],
        reverse=True,
    )
    if verbose:
        print("-" * 60)
        print(f"匹配请求：{request}")
        for s, item in scored:
            print(f"  - {item['name']}：得分 {s:.2f}")
    if scored and scored[0][0] >= THRESHOLD:
        return scored[0][1]
    return None


REF_PATTERN = re.compile(r"(?:references|scripts|assets)/[\w\-./]+?\.(?:md|py|txt|json|csv|ya?ml)")


def load_skill(item, verbose: bool = True) -> str:
    """第 2 层：加载被选中 skill 的正文。"""
    body = read_body(item["dir"] / "SKILL.md")
    refs = []
    for m in REF_PATTERN.findall(body):
        if m not in refs:
            refs.append(m)
    if verbose:
        print("-" * 60)
        print(f"第 2 层：选中 skill “{item['name']}”，现在才加载它的 SKILL.md 正文：")
        print()
        print(body)
        print()
        print("-" * 60)
        if refs:
            print("第 3 层：正文引用了以下辅助文件，它们只在执行过程中需要时才读取：")
            for r in refs:
                exists = (item["dir"] / r).is_file()
                print(f"  - {r}{'' if exists else '（文件不存在）'}")
        else:
            print("第 3 层：这个 skill 的正文没有引用辅助文件。")
    return body


def run_once(request: str, skills_root: Path) -> None:
    catalog = scan_catalog(skills_root)
    chosen = match(request, catalog)
    if chosen is None:
        print("-" * 60)
        print("没有 skill 与这个请求匹配，因此不加载任何 SKILL.md 正文。")
        return
    load_skill(chosen)


def run_tests(skills_root: Path) -> int:
    catalog = scan_catalog(skills_root, verbose=False)
    cases = json.loads(TEST_FILE.read_text(encoding="utf-8"))["cases"]
    print(f"触发测试：共 {len(cases)} 条用例，skill 目录：{skills_root}")
    passed = 0
    for case in cases:
        chosen = match(case["request"], catalog, verbose=False)
        actual = chosen["name"] if chosen else None
        expected = case.get("expected")
        ok = actual == expected
        passed += ok
        show = lambda x: x if x else "（不触发）"
        print(f"  [{'通过' if ok else '失败'}] {case['request']}  期望：{show(expected)}  实际：{show(actual)}")
    print(f"结果：{passed}/{len(cases)} 通过")
    return 0 if passed == len(cases) else 1


def main() -> int:
    setup_stdout()
    parser = argparse.ArgumentParser(description="演示 agent skill 的渐进式加载")
    parser.add_argument("request", nargs="?", default=DEFAULT_REQUEST, help="要匹配的用户请求")
    parser.add_argument("--skills", default=str(DEFAULT_SKILLS_DIR), help="skill 所在目录")
    parser.add_argument("--test", action="store_true", help="运行 examples/trigger_tests.json 中的全部用例")
    args = parser.parse_args()

    skills_root = Path(args.skills)
    if not skills_root.exists():
        print(f"错误：目录不存在：{skills_root}")
        return 1
    if args.test:
        return run_tests(skills_root)
    run_once(args.request, skills_root)
    return 0


if __name__ == "__main__":
    sys.exit(main())
