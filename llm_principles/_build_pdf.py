# -*- coding: utf-8 -*-
"""把 llm_principles 合成一份可打印的 HTML，再交给浏览器导出 PDF。"""

from __future__ import annotations

import html
import re
from pathlib import Path

import markdown

ROOT = Path(__file__).resolve().parent
BUILD_DIR = ROOT / "_pdf_build"
HTML_PATH = BUILD_DIR / "tutorial.html"

LESSONS = [
    ("README.md", "readme", "教程索引", "学习 LLM 底层原理"),
    ("01_学习地图与前置知识.md", "lesson-01", "第 1 课", "第 1 课：学习地图与前置知识"),
    ("02_神经网络与训练基础.md", "lesson-02", "第 2 课", "第 2 课：神经网络与训练基础"),
    ("03_从语言模型到Attention.md", "lesson-03", "第 3 课", "第 3 课：从语言模型到 Attention"),
    ("04_Tokenizer与Embedding.md", "lesson-04", "第 4 课", "第 4 课：Tokenizer 与 Embedding"),
    ("05_Transformer架构.md", "lesson-05", "第 5 课", "第 5 课：Transformer 架构"),
    ("06_预训练与Scaling.md", "lesson-06", "第 6 课", "第 6 课：预训练与 Scaling"),
    ("07_后训练与对齐.md", "lesson-07", "第 7 课", "第 7 课：后训练与对齐"),
    ("08_推理生成与采样.md", "lesson-08", "第 8 课", "第 8 课：推理、生成与采样"),
    ("09_推理加速与服务.md", "lesson-09", "第 9 课", "第 9 课：推理加速与服务"),
    ("10_现代架构变体.md", "lesson-10", "第 10 课", "第 10 课：现代架构变体"),
    ("11_能力边界与可解释性.md", "lesson-11", "第 11 课", "第 11 课：能力边界与可解释性"),
    ("12_练习与检查清单.md", "lesson-12", "第 12 课", "第 12 课：练习与检查清单"),
]

LINK_MAP = {filename: anchor for filename, anchor, *_ in LESSONS}
MD = markdown.Markdown(extensions=["tables", "fenced_code", "sane_lists", "nl2br"])

GREEK = {
    "theta": "θ",
    "eta": "η",
    "sigma": "σ",
    "nabla": "∇",
    "alpha": "α",
    "beta": "β",
    "lambda": "λ",
}
SYMBOLS = {
    "ldots": "…",
    "cdots": "⋯",
    "mid": "∣",
    "times": "×",
    "approx": "≈",
    "leftarrow": "←",
    "to": "→",
    "infty": "∞",
    "top": "⊤",
    "cdot": "·",
    "quad": "&nbsp;&nbsp;",
    ",": "&thinsp;",
    ";": "&nbsp;",
    "!": "",
}
OPERATORS = {
    "prod": "∏",
    "sum": "∑",
    "log": "log",
    "softmax": "softmax",
}


def reset_md() -> None:
    MD.reset()


def render_markdown(text: str) -> str:
    reset_md()
    return MD.convert(text)


def rewrite_links(text: str) -> str:
    def repl(match: re.Match[str]) -> str:
        label, target = match.group(1), match.group(2)
        name = Path(target).name
        if name in LINK_MAP:
            return f"[{label}](#{LINK_MAP[name]})"
        return match.group(0)

    return re.sub(r"\[([^\]]+)\]\(([^)]+)\)", repl, text)


class LatexRenderer:
    def __init__(self, source: str) -> None:
        self.s = source.strip()
        self.i = 0

    def peek(self) -> str:
        return self.s[self.i] if self.i < len(self.s) else ""

    def get(self) -> str:
        ch = self.peek()
        self.i += 1
        return ch

    def skip_space(self) -> None:
        while self.i < len(self.s) and self.s[self.i] in " \t\n":
            self.i += 1

    def parse(self) -> str:
        return self.parse_until("")

    def parse_until(self, stop: str) -> str:
        parts: list[str] = []
        while self.i < len(self.s):
            if stop and self.s.startswith(stop, self.i):
                break
            parts.append(self.parse_atom())
        return "".join(parts)

    def parse_atom(self) -> str:
        self.skip_space()
        ch = self.peek()
        if not ch:
            return ""
        if ch == "{":
            self.get()
            inner = self.parse_until("}")
            if self.peek() == "}":
                self.get()
            return self.attach_scripts(inner)
        if ch == "\\":
            return self.attach_scripts(self.parse_command())
        if ch in "^_":
            return self.parse_script_only()
        self.get()
        return self.attach_scripts(html.escape(ch))

    def parse_script_only(self) -> str:
        return self.attach_scripts("")

    def parse_command(self) -> str:
        self.get()  # backslash
        if self.peek() in SYMBOLS:
            token = self.get()
            return SYMBOLS[token]
        name = []
        while self.peek().isalpha():
            name.append(self.get())
        cmd = "".join(name)
        if cmd in {"left", "right"}:
            self.skip_space()
            delim = self.get() if self.peek() else ""
            return html.escape(delim) if delim != "." else ""
        if cmd in {"mathrm", "text", "operatorname"}:
            return f'<span class="mathrm">{self.parse_text_group()}</span>'
        if cmd == "frac":
            num = self.parse_required_group()
            den = self.parse_required_group()
            return (
                '<span class="frac"><span class="num">'
                + num
                + '</span><span class="den">'
                + den
                + "</span></span>"
            )
        if cmd == "sqrt":
            return '<span class="sqrt"><span class="sqrt-mark">√</span><span class="sqrt-body">' + self.parse_required_group() + "</span></span>"
        if cmd == "hat":
            return '<span class="hat">' + self.parse_required_group() + "</span>"
        if cmd in GREEK:
            return GREEK[cmd]
        if cmd in OPERATORS:
            return f'<span class="mop">{OPERATORS[cmd]}</span>'
        if cmd in SYMBOLS:
            return SYMBOLS[cmd]
        return html.escape(cmd)

    def parse_text_group(self) -> str:
        self.skip_space()
        if self.peek() != "{":
            return html.escape(self.get()) if self.peek() else ""
        self.get()
        chars: list[str] = []
        while self.i < len(self.s) and self.peek() != "}":
            chars.append(self.get())
        if self.peek() == "}":
            self.get()
        return html.escape("".join(chars))

    def parse_required_group(self) -> str:
        self.skip_space()
        if self.peek() == "{":
            self.get()
            inner = self.parse_until("}")
            if self.peek() == "}":
                self.get()
            return inner
        return self.parse_atom()

    def parse_script_arg(self) -> str:
        self.skip_space()
        if self.peek() == "{":
            self.get()
            inner = self.parse_until("}")
            if self.peek() == "}":
                self.get()
            return inner
        if self.peek() == "\\":
            return self.parse_command()
        ch = self.get()
        return html.escape(ch)

    def attach_scripts(self, base: str) -> str:
        sub = ""
        sup = ""
        while True:
            self.skip_space()
            if self.peek() == "_":
                self.get()
                sub = self.parse_script_arg()
                continue
            if self.peek() == "^":
                self.get()
                sup = self.parse_script_arg()
                continue
            break
        if not sub and not sup:
            return base
        out = base
        if sub:
            out += f"<sub>{sub}</sub>"
        if sup:
            out += f"<sup>{sup}</sup>"
        return out


def render_latex(source: str) -> str:
    return LatexRenderer(source).parse()


def extract_math(text: str) -> tuple[str, list[str]]:
    slots: list[str] = []

    def keep(rendered: str) -> str:
        slots.append(rendered)
        return f"@@MATH{len(slots) - 1}@@"

    def display_repl(match: re.Match[str]) -> str:
        body = render_latex(match.group(1))
        return keep(f'<div class="math-display">{body}</div>')

    def inline_repl(match: re.Match[str]) -> str:
        body = render_latex(match.group(1))
        return keep(f'<span class="math-inline">{body}</span>')

    text = re.sub(r"\\\[(.*?)\\\]", display_repl, text, flags=re.S)
    text = re.sub(r"\\\((.*?)\\\)", inline_repl, text, flags=re.S)
    return text, slots


def restore_math(html_text: str, slots: list[str]) -> str:
    def repl(match: re.Match[str]) -> str:
        return slots[int(match.group(1))]

    return re.sub(r"@@MATH(\d+)@@", repl, html_text)


def protect_fences(text: str) -> tuple[str, list[str]]:
    fences: list[str] = []

    def repl(match: re.Match[str]) -> str:
        fences.append(match.group(0))
        return f"@@FENCE{len(fences) - 1}@@"

    return re.sub(r"```.*?```", repl, text, flags=re.S), fences


def restore_fences(text: str, fences: list[str]) -> str:
    def repl(match: re.Match[str]) -> str:
        return fences[int(match.group(1))]

    return re.sub(r"@@FENCE(\d+)@@", repl, text)


def preprocess(text: str) -> tuple[str, list[str]]:
    text = text.replace("\r\n", "\n")
    text = re.sub(r"^(\s*)- \[ \] ", r"\1- ☐ ", text, flags=re.M)
    text = re.sub(r"^(\s*)- \[x\] ", r"\1- ☑ ", text, flags=re.M | re.I)
    text = rewrite_links(text)
    text, fences = protect_fences(text)
    text, slots = extract_math(text)
    text = restore_fences(text, fences)
    return text, slots


def section_html(anchor: str, kicker: str, title: str, body: str) -> str:
    return f"""
<section class="chapter" id="{html.escape(anchor)}">
  <p class="kicker">{html.escape(kicker)}</p>
  <h1>{html.escape(title)}</h1>
  {body}
</section>
"""


def toc_html() -> str:
    rows = []
    for _filename, anchor, kicker, title in LESSONS:
        rows.append(
            f'<a class="toc-row" href="#{anchor}"><span class="toc-kicker">{html.escape(kicker)}</span>'
            f'<span class="toc-title">{html.escape(title)}</span></a>'
        )
    return "\n".join(rows)


CSS = """
@page {
  size: A4;
  margin: 16mm 15mm 18mm 15mm;
  @bottom-center {
    content: counter(page);
    font-family: "Microsoft YaHei", "微软雅黑", sans-serif;
    font-size: 9pt;
    color: #6b7280;
  }
}
* { box-sizing: border-box; }
html, body {
  margin: 0;
  padding: 0;
  background: #fff;
  color: #1f2933;
  font-family: "Microsoft YaHei", "微软雅黑", "Noto Sans SC", sans-serif;
  font-size: 10.5pt;
  line-height: 1.62;
}
.cover {
  page-break-after: always;
  min-height: 250mm;
  padding: 28mm 8mm 12mm;
  position: relative;
}
.cover-bar {
  position: absolute;
  left: 0;
  top: 0;
  bottom: 0;
  width: 8px;
  background: #1f4e79;
}
.eyebrow {
  letter-spacing: 0.28em;
  color: #1f4e79;
  font-size: 11pt;
  margin: 0 0 18mm;
}
.cover h1 {
  font-size: 28pt;
  line-height: 1.25;
  margin: 0 0 8px;
  color: #12263a;
}
.cover .subtitle {
  font-size: 13pt;
  color: #3d4c5c;
  margin: 0 0 16mm;
}
.meta {
  width: 100%;
  border-collapse: collapse;
  margin-top: 8mm;
}
.meta th, .meta td {
  text-align: left;
  padding: 7px 0;
  border-bottom: 1px solid #d9e2ec;
  vertical-align: top;
}
.meta th {
  width: 28%;
  color: #52606d;
  font-weight: 600;
}
.cover-note {
  margin-top: 16mm;
  color: #52606d;
  font-size: 10pt;
}
.toc { page-break-after: always; }
.toc h1 { margin-top: 0; }
.toc-row {
  display: flex;
  gap: 12px;
  padding: 6px 0;
  border-bottom: 1px solid #edf2f7;
  color: inherit;
  text-decoration: none;
}
.toc-kicker {
  width: 88px;
  flex: none;
  color: #1f4e79;
  font-weight: 700;
}
.chapter { page-break-before: always; }
.kicker {
  color: #1f4e79;
  font-weight: 700;
  letter-spacing: 0.08em;
  margin: 0 0 4px;
}
h1 { font-size: 18pt; line-height: 1.35; margin: 0 0 12px; color: #12263a; }
h2 { font-size: 13.5pt; margin: 14px 0 6px; color: #1f4e79; page-break-after: avoid; }
h3 { font-size: 12pt; margin: 12px 0 6px; color: #243b53; page-break-after: avoid; }
p, ul, ol, blockquote, table, pre { margin: 0 0 8px; }
ul, ol { padding-left: 1.4em; }
li { margin: 2px 0; }
p, li { orphans: 3; widows: 3; }
blockquote {
  border-left: 3px solid #1f4e79;
  padding: 4px 12px;
  color: #334e68;
  background: #f5f8fb;
}
a { color: #1f4e79; }
code {
  font-family: Consolas, "Cascadia Mono", "Microsoft YaHei", monospace;
  font-size: 9.2pt;
  background: #f0f4f8;
  padding: 0 4px;
  border-radius: 3px;
}
pre {
  background: #f7f9fb;
  border: 1px solid #d9e2ec;
  border-radius: 6px;
  padding: 10px 12px;
  overflow: hidden;
  white-space: pre-wrap;
  word-break: break-word;
  page-break-inside: auto;
}
pre code {
  background: transparent;
  padding: 0;
  font-size: 8.8pt;
  line-height: 1.55;
}
table {
  width: 100%;
  border-collapse: collapse;
  font-size: 9.4pt;
  page-break-inside: auto;
}
th, td {
  border: 1px solid #d9e2ec;
  padding: 6px 8px;
  vertical-align: top;
  text-align: left;
}
th { background: #e8eef4; color: #12263a; }
tr { page-break-inside: avoid; }
hr { border: 0; border-top: 1px solid #d9e2ec; margin: 16px 0; }
.note {
  background: #f5f8fb;
  border: 1px solid #d9e2ec;
  border-radius: 6px;
  padding: 8px 12px;
  color: #334e68;
}
.math-inline, .math-display, .mathrm, .mop {
  font-family: "Cambria Math", "Times New Roman", "Microsoft YaHei", serif;
}
.math-inline { white-space: nowrap; }
.math-display {
  display: block;
  text-align: center;
  margin: 10px 0 12px;
  font-size: 12.5pt;
  line-height: 1.8;
  page-break-inside: avoid;
}
.frac {
  display: inline-flex;
  flex-direction: column;
  align-items: center;
  vertical-align: middle;
  margin: 0 3px;
  line-height: 1.15;
}
.frac .num {
  border-bottom: 1px solid currentColor;
  padding: 0 5px 1px;
}
.frac .den { padding: 1px 5px 0; }
.sqrt { white-space: nowrap; }
.sqrt-mark { margin-right: 1px; }
.sqrt-body {
  border-top: 1px solid currentColor;
  padding: 0 2px;
}
.hat { position: relative; }
.hat::before {
  content: "^";
  position: absolute;
  left: 0.15em;
  top: -0.7em;
  font-size: 0.8em;
}
sub, sup { font-size: 0.75em; }
"""


def build() -> Path:
    BUILD_DIR.mkdir(exist_ok=True)
    chapters = []

    for filename, anchor, kicker, title in LESSONS:
        raw = (ROOT / filename).read_text(encoding="utf-8")
        raw = re.sub(r"^# .+\n+", "", raw, count=1)
        prepared, slots = preprocess(raw)
        body = restore_math(render_markdown(prepared), slots)
        chapters.append(section_html(anchor, kicker, title, body))

    doc = f"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
  <meta charset="utf-8">
  <title>LLM 底层原理学习教程</title>
  <style>{CSS}</style>
</head>
<body>
  <section class="cover">
    <div class="cover-bar"></div>
    <p class="eyebrow">A G E N T 学 习 资 料</p>
    <h1>LLM 底层原理学习教程</h1>
    <p class="subtitle">从下一词预测到 Transformer、训练、对齐与推理</p>
    <table class="meta">
      <tr><th>来源目录</th><td>llm_principles</td></tr>
      <tr><th>内容构成</th><td>教程索引 + 第 1–12 课</td></tr>
      <tr><th>学习目标</th><td>能把幻觉、上下文窗口、工具调用、温度还原到模型机制</td></tr>
      <tr><th>整理日期</th><td>2026-12-27</td></tr>
    </table>
    <p class="cover-note">讲解用中文。每一课按必须掌握、建议掌握、了解即可分层。本仓库其他模块默认把 LLM 当成会预测下一个 token 的黑盒；本教程专门打开这个黑盒。</p>
  </section>
  <section class="toc" id="toc">
    <h1>目录</h1>
    {toc_html()}
  </section>
  {''.join(chapters)}
</body>
</html>
"""
    HTML_PATH.write_text(doc, encoding="utf-8")
    return HTML_PATH


if __name__ == "__main__":
    path = build()
    print(path)
