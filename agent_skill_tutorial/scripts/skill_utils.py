"""公共函数：解析 SKILL.md 的 frontmatter，扫描 skill 目录。

只使用 Python 标准库。frontmatter 解析只支持本教程示例用到的简单写法：
单行的 key: value，以及 metadata 下面缩进的一层键值。
"""

import sys
from pathlib import Path

TUTORIAL_ROOT = Path(__file__).resolve().parent.parent
DEFAULT_SKILLS_DIR = TUTORIAL_ROOT / "examples" / "skills"


def setup_stdout() -> None:
    """尽量让中文在 Windows 控制台正常显示。"""
    for stream in (sys.stdout, sys.stderr):
        try:
            stream.reconfigure(encoding="utf-8")
        except (AttributeError, ValueError):
            pass


def _strip_quotes(value: str) -> str:
    value = value.strip()
    if len(value) >= 2 and value[0] == value[-1] and value[0] in "'\"":
        return value[1:-1]
    return value


def split_skill_md(text: str):
    """把 SKILL.md 拆成 (frontmatter 文本, 正文)。没有 frontmatter 时返回 (None, 原文)。"""
    text = text.lstrip("\ufeff")
    lines = text.splitlines()
    if not lines or lines[0].strip() != "---":
        return None, text
    for i in range(1, len(lines)):
        if lines[i].strip() == "---":
            return "\n".join(lines[1:i]), "\n".join(lines[i + 1:]).strip()
    return None, text


def parse_frontmatter(fm_text: str) -> dict:
    data = {}
    current_map = None
    for raw in fm_text.splitlines():
        if not raw.strip() or raw.strip().startswith("#"):
            continue
        if raw[0] in " \t" and current_map is not None:
            if ":" in raw:
                k, v = raw.strip().split(":", 1)
                current_map[k.strip()] = _strip_quotes(v)
            continue
        if ":" not in raw:
            continue
        key, value = raw.split(":", 1)
        key = key.strip()
        if value.strip() == "":
            current_map = {}
            data[key] = current_map
        else:
            data[key] = _strip_quotes(value)
            current_map = None
    return data


def read_frontmatter(skill_md: Path) -> dict:
    """只解析 frontmatter。演示脚本用它模拟“只看到 name 和 description”。"""
    text = skill_md.read_text(encoding="utf-8")
    fm_text, _ = split_skill_md(text)
    if fm_text is None:
        return {}
    return parse_frontmatter(fm_text)


def read_body(skill_md: Path) -> str:
    text = skill_md.read_text(encoding="utf-8")
    _, body = split_skill_md(text)
    return body


def find_skill_dirs(root: Path):
    """返回 root 本身（如果它是 skill）或 root 下一级、以及再下一级中含 SKILL.md 的目录。"""
    root = Path(root)
    if (root / "SKILL.md").is_file():
        return [root]
    found = []
    if not root.is_dir():
        return found
    for child in sorted(root.iterdir()):
        if not child.is_dir():
            continue
        if (child / "SKILL.md").is_file():
            found.append(child)
        else:
            for grand in sorted(child.iterdir()):
                if grand.is_dir() and (grand / "SKILL.md").is_file():
                    found.append(grand)
    return found
