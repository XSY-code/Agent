"""按 Agent Skills 规范（https://agentskills.io/specification）检查 skill 的格式。

只使用 Python 标准库。检查内容：
- SKILL.md 是否有 YAML frontmatter
- 是否有 name 和 description，且不为空
- name 的命名规则：1-64 个字符，只能是小写字母、数字、连字符，
  不以连字符开头或结尾，没有连续连字符，并与文件夹名一致
- description 不超过 1024 个字符
- compatibility 如提供，不超过 500 个字符

只检查格式，不评价 description 和正文写得好不好。

用法：
    python scripts/check_skills.py
    python scripts/check_skills.py 路径/到/skill目录
"""

import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from skill_utils import TUTORIAL_ROOT, find_skill_dirs, setup_stdout, split_skill_md, parse_frontmatter  # noqa: E402

NAME_RE = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")


def check(skill_dir: Path):
    errors = []
    warnings = []
    skill_md = skill_dir / "SKILL.md"
    text = skill_md.read_text(encoding="utf-8")
    fm_text, body = split_skill_md(text)
    if fm_text is None:
        return ["没有找到 YAML frontmatter（文件应以 --- 开头，并用 --- 结束 frontmatter）"], warnings
    fm = parse_frontmatter(fm_text)

    name = fm.get("name")
    if not isinstance(name, str) or not name:
        errors.append("缺少必填字段 name")
    else:
        if not 1 <= len(name) <= 64:
            errors.append(f"name 长度应为 1-64 个字符，当前 {len(name)}")
        if not NAME_RE.match(name):
            errors.append(f"name “{name}” 不符合命名规则（只能用小写字母、数字、连字符，不能以连字符开头或结尾，不能有连续连字符）")
        if name != skill_dir.name:
            errors.append(f"name “{name}” 与文件夹名 “{skill_dir.name}” 不一致")

    desc = fm.get("description")
    if not isinstance(desc, str) or not desc.strip():
        errors.append("缺少必填字段 description，或 description 为空")
    elif len(desc) > 1024:
        errors.append(f"description 超过 1024 个字符，当前 {len(desc)}")

    compat = fm.get("compatibility")
    if isinstance(compat, str) and len(compat) > 500:
        errors.append(f"compatibility 超过 500 个字符，当前 {len(compat)}")

    if not body.strip():
        warnings.append("正文为空")
    line_count = len(text.splitlines())
    if line_count > 500:
        warnings.append(f"SKILL.md 有 {line_count} 行，超过规范建议的 500 行")
    return errors, warnings


def main() -> int:
    setup_stdout()
    roots = [Path(p) for p in sys.argv[1:]] or [
        TUTORIAL_ROOT / "examples" / "skills",
        TUTORIAL_ROOT / "examples" / "bad",
    ]
    total = 0
    failed = 0
    for root in roots:
        dirs = find_skill_dirs(root)
        if not dirs:
            print(f"在 {root} 下没有找到包含 SKILL.md 的 skill 目录")
            failed += 1
            continue
        for d in dirs:
            total += 1
            errors, warnings = check(d)
            status = "通过" if not errors else "不通过"
            if errors:
                failed += 1
            print(f"[{status}] {d}")
            for e in errors:
                print(f"    错误：{e}")
            for w in warnings:
                print(f"    提醒：{w}")
    print(f"共检查 {total} 个 skill，{total - failed} 个通过，{failed} 个不通过")
    return 0 if failed == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
