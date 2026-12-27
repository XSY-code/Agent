# -*- coding: utf-8 -*-
"""把 mcp_tutorial 合成一份可打印的 HTML，再交给浏览器导出 PDF。"""

from __future__ import annotations

import html
import re
from pathlib import Path

import markdown

ROOT = Path(__file__).resolve().parent
BUILD_DIR = ROOT / "_pdf_build"
HTML_PATH = BUILD_DIR / "tutorial.html"

LESSONS = [
    ("README.md", "readme", "教程索引", "学习 MCP 教程"),
    ("01_什么是MCP.md", "lesson-01", "第 1 课", "第 1 课：什么是 MCP"),
    ("02_架构与生命周期.md", "lesson-02", "第 2 课", "第 2 课：架构与生命周期"),
    ("03_三大原语.md", "lesson-03", "第 3 课", "第 3 课：三大原语"),
    ("04_传输层.md", "lesson-04", "第 4 课", "第 4 课：传输层"),
    ("05_最小服务器与客户端.md", "lesson-05", "第 5 课", "第 5 课：最小服务器与客户端"),
    ("06_Host如何消费MCP.md", "lesson-06", "第 6 课", "第 6 课：Host 如何消费 MCP"),
    ("07_安全与鉴权.md", "lesson-07", "第 7 课", "第 7 课：安全与鉴权"),
    ("08_客户端能力与进阶.md", "lesson-08", "第 8 课", "第 8 课：客户端能力与进阶"),
    ("09_练习与检查清单.md", "lesson-09", "第 9 课", "第 9 课：练习与检查清单"),
]

DOC_FILES = [
    "data/docs/01_组织架构.txt",
    "data/docs/02_系统与供应商.txt",
    "data/docs/03_故障记录.txt",
    "data/docs/04_采购政策.txt",
    "data/docs/05_差旅报销.txt",
]

APPENDICES = [
    {
        "id": "appendix-b",
        "kicker": "附录 B",
        "title": "examples/bad_tools.md",
        "path": "examples/bad_tools.md",
        "kind": "markdown",
        "note": "第 3 课和第 8 课的反面示例：description 太空、万能工具、业务失败却抛协议错误。不要接到真实 Host。",
    },
    {
        "id": "appendix-c",
        "kicker": "附录 C",
        "title": "examples/mcp.json.example",
        "path": "examples/mcp.json.example",
        "kind": "code",
        "lang": "json",
        "note": "Claude Code 项目级配置示例。把脚本路径改成你机器上的绝对路径后再使用。",
    },
    {
        "id": "appendix-d",
        "kicker": "附录 D",
        "title": "examples/xinghe_server.py",
        "path": "examples/xinghe_server.py",
        "kind": "code",
        "lang": "python",
        "note": "教学用 stdio 服务器。声明 tools / resources / prompts，日志只写 stderr。生产环境请改用官方 SDK。",
    },
    {
        "id": "appendix-e",
        "kicker": "附录 E",
        "title": "common/jsonrpc.py",
        "path": "common/jsonrpc.py",
        "kind": "code",
        "lang": "python",
        "note": "最小 JSON-RPC 2.0 编解码：request、notification、result、error。",
    },
    {
        "id": "appendix-f",
        "kicker": "附录 F",
        "title": "common/stdio_client.py",
        "path": "common/stdio_client.py",
        "kind": "code",
        "lang": "python",
        "note": "最小 stdio 客户端：拉起子进程、握手、按 id 等待响应。",
    },
    {
        "id": "appendix-g",
        "kicker": "附录 G",
        "title": "common/paths.py",
        "path": "common/paths.py",
        "kind": "code",
        "lang": "python",
        "note": "教程根目录、资料目录和教学服务器路径。",
    },
    {
        "id": "appendix-h",
        "kicker": "附录 H",
        "title": "common/env.py",
        "path": "common/env.py",
        "kind": "code",
        "lang": "python",
        "note": "Windows 控制台尽量用 UTF-8 打印中文。",
    },
    {
        "id": "appendix-i",
        "kicker": "附录 I",
        "title": "scripts/01_handshake.py",
        "path": "scripts/01_handshake.py",
        "kind": "code",
        "lang": "python",
        "note": "实验 1：完成 initialize 握手。加 --echo 可打印原始 JSON-RPC 消息。",
    },
    {
        "id": "appendix-j",
        "kicker": "附录 J",
        "title": "scripts/02_list_and_call_tools.py",
        "path": "scripts/02_list_and_call_tools.py",
        "kind": "code",
        "lang": "python",
        "note": "实验 2：tools/list 与 tools/call。",
    },
    {
        "id": "appendix-k",
        "kicker": "附录 K",
        "title": "scripts/03_read_resources.py",
        "path": "scripts/03_read_resources.py",
        "kind": "code",
        "lang": "python",
        "note": "实验 3：resources/list 与 resources/read。",
    },
    {
        "id": "appendix-l",
        "kicker": "附录 L",
        "title": "scripts/04_get_prompt.py",
        "path": "scripts/04_get_prompt.py",
        "kind": "code",
        "lang": "python",
        "note": "实验 4：prompts/list 与 prompts/get。",
    },
    {
        "id": "appendix-m",
        "kicker": "附录 M",
        "title": "scripts/05_error_paths.py",
        "path": "scripts/05_error_paths.py",
        "kind": "code",
        "lang": "python",
        "note": "实验 5：区分协议错误和工具执行错误。",
    },
    {
        "id": "appendix-n",
        "kicker": "附录 N",
        "title": "scripts/run_all.py",
        "path": "scripts/run_all.py",
        "kind": "code",
        "lang": "python",
        "note": "按顺序跑完全部离线实验。",
    },
]

LINK_MAP = {filename: anchor for filename, anchor, *_ in LESSONS}
MD = markdown.Markdown(extensions=["tables", "fenced_code", "sane_lists", "nl2br"])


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


def preprocess(text: str) -> str:
    text = text.replace("\r\n", "\n")
    text = re.sub(r"^(\s*)- \[ \] ", r"\1- ☐ ", text, flags=re.M)
    text = re.sub(r"^(\s*)- \[x\] ", r"\1- ☑ ", text, flags=re.M | re.I)
    return rewrite_links(text)


def code_block(content: str, lang: str = "") -> str:
    cls = f' class="language-{html.escape(lang)}"' if lang else ""
    return f"<pre><code{cls}>{html.escape(content.rstrip())}\n</code></pre>"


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
    extra = [("appendix-a", "附录 A", "样例原文 data/docs")]
    for item in APPENDICES:
        extra.append((item["id"], item["kicker"], item["title"]))
    for anchor, kicker, title in extra:
        rows.append(
            f'<a class="toc-row" href="#{anchor}"><span class="toc-kicker">{html.escape(kicker)}</span>'
            f'<span class="toc-title">{html.escape(title)}</span></a>'
        )
    return "\n".join(rows)


def docs_html() -> str:
    parts = [
        '<p class="note">这 5 篇短文是教学服务器暴露的内部资料。工具、资源和提示模板都围绕这些原文展开。</p>'
    ]
    for rel in DOC_FILES:
        path = ROOT / rel
        parts.append(f"<h2>{html.escape(rel)}</h2>")
        parts.append(code_block(path.read_text(encoding="utf-8"), "text"))
    return "\n".join(parts)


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
"""


def build() -> Path:
    BUILD_DIR.mkdir(exist_ok=True)
    chapters = []

    for filename, anchor, kicker, title in LESSONS:
        raw = (ROOT / filename).read_text(encoding="utf-8")
        raw = re.sub(r"^# .+\n+", "", raw, count=1)
        body = render_markdown(preprocess(raw))
        chapters.append(section_html(anchor, kicker, title, body))

    chapters.append(section_html("appendix-a", "附录 A", "样例原文 data/docs", docs_html()))

    for item in APPENDICES:
        raw = (ROOT / item["path"]).read_text(encoding="utf-8")
        note = f'<p class="note">{html.escape(item["note"])}</p>'
        if item["kind"] == "markdown":
            body_src = re.sub(r"^# .+\n+", "", raw, count=1)
            body = note + render_markdown(preprocess(body_src))
        else:
            body = note + code_block(raw, item.get("lang", ""))
        chapters.append(section_html(item["id"], item["kicker"], item["title"], body))

    doc = f"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
  <meta charset="utf-8">
  <title>MCP 学习教程</title>
  <style>{CSS}</style>
</head>
<body>
  <section class="cover">
    <div class="cover-bar"></div>
    <p class="eyebrow">A G E N T 学 习 资 料</p>
    <h1>MCP 学习教程</h1>
    <p class="subtitle">用最小实验看懂 Host、Client、Server 和三大原语</p>
    <table class="meta">
      <tr><th>来源目录</th><td>mcp_tutorial</td></tr>
      <tr><th>内容依据</th><td>MCP Specification 2025-11-25</td></tr>
      <tr><th>内容构成</th><td>教程索引 + 第 1–9 课 + 样例原文、示例与实验代码</td></tr>
      <tr><th>整理日期</th><td>2026-12-27</td></tr>
    </table>
    <p class="cover-note">讲解用中文。配套实验只用 Python 标准库，离线即可运行。examples/bad_tools.md 是故意写坏的反面示例，仅供对照。教学服务器用来看清协议消息，生产环境请改用官方 SDK。</p>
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
