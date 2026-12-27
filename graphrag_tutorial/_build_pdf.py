# -*- coding: utf-8 -*-
"""把 graphrag_tutorial 合成一份可打印的 HTML，再交给浏览器导出 PDF。"""

from __future__ import annotations

import html
import json
import re
from pathlib import Path

import markdown

ROOT = Path(__file__).resolve().parent
BUILD_DIR = ROOT / "_pdf_build"
HTML_PATH = BUILD_DIR / "tutorial.html"
INDEX_PATH = ROOT / "index" / "graph_index.json"

LESSONS = [
    ("README.md", "readme", "教程索引", "GraphRAG 最小实验"),
    ("01_什么是graphrag.md", "lesson-01", "第 1 课", "第 1 课：什么是 GraphRAG"),
    ("02_建图与索引产物.md", "lesson-02", "第 2 课", "第 2 课：建图与索引产物"),
    ("03_检索模式与对比.md", "lesson-03", "第 3 课", "第 3 课：检索模式与对比"),
    ("04_练习与检查清单.md", "lesson-04", "第 4 课", "第 4 课：练习与检查清单"),
]

DOC_FILES = [
    "data/docs/01_组织架构.txt",
    "data/docs/02_系统与供应商.txt",
    "data/docs/03_故障记录.txt",
    "data/docs/04_采购政策.txt",
    "data/docs/05_差旅报销.txt",
]

CODE_APPENDICES = [
    {
        "id": "appendix-c",
        "kicker": "附录 C",
        "title": "common/seed_data.py",
        "path": "common/seed_data.py",
        "note": "教学用种子图：TextUnit、实体、关系和社区报告。对应官方 GraphRAG 抽取完成后的索引表。",
    },
    {
        "id": "appendix-d",
        "kicker": "附录 D",
        "title": "common/retrieve.py",
        "path": "common/retrieve.py",
        "note": "向量检索、Local Search、Global Search，以及上下文格式化。",
    },
    {
        "id": "appendix-e",
        "kicker": "附录 E",
        "title": "common/index_store.py",
        "path": "common/index_store.py",
        "note": "用种子图组装索引、落盘和加载，并提供邻居查询。",
    },
    {
        "id": "appendix-f",
        "kicker": "附录 F",
        "title": "common/embeddings.py",
        "path": "common/embeddings.py",
        "note": "离线哈希向量。语义弱，只保证实验可复现；正式项目应换成真实 embedding。",
    },
    {
        "id": "appendix-g",
        "kicker": "附录 G",
        "title": "common/llm.py",
        "path": "common/llm.py",
        "note": "可选生成阶段。只有检测到父目录 .env 中的模型配置时才会调用。",
    },
    {
        "id": "appendix-h",
        "kicker": "附录 H",
        "title": "common/paths.py",
        "path": "common/paths.py",
        "note": "文档、索引和仓库根路径。",
    },
    {
        "id": "appendix-i",
        "kicker": "附录 I",
        "title": "scripts/01_build_index.py",
        "path": "scripts/01_build_index.py",
        "note": "实验 1：读取样例文档，写入教学索引。",
    },
    {
        "id": "appendix-j",
        "kicker": "附录 J",
        "title": "scripts/02_inspect_index.py",
        "path": "scripts/02_inspect_index.py",
        "note": "实验 2：打印实体、关系、社区报告，以及「酒店查询失败」的 1 跳邻居。",
    },
    {
        "id": "appendix-k",
        "kicker": "附录 K",
        "title": "scripts/03_local_search.py",
        "path": "scripts/03_local_search.py",
        "note": "实验 3：对审批链问题做 Local Search。",
    },
    {
        "id": "appendix-l",
        "kicker": "附录 L",
        "title": "scripts/04_compare_retrieve.py",
        "path": "scripts/04_compare_retrieve.py",
        "note": "实验 4：对比直接定位题、多跳题和全局题。",
    },
    {
        "id": "appendix-m",
        "kicker": "附录 M",
        "title": "scripts/run_all.py",
        "path": "scripts/run_all.py",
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
    extra = [
        ("appendix-a", "附录 A", "样例原文 data/docs"),
        ("appendix-b", "附录 B", "索引产物摘要（不含向量）"),
    ]
    for item in CODE_APPENDICES:
        extra.append((item["id"], item["kicker"], item["title"]))
    for anchor, kicker, title in extra:
        rows.append(
            f'<a class="toc-row" href="#{anchor}"><span class="toc-kicker">{html.escape(kicker)}</span>'
            f'<span class="toc-title">{html.escape(title)}</span></a>'
        )
    return "\n".join(rows)


def docs_html() -> str:
    parts = [
        '<p class="note">这 5 篇短文是实验语料。人名、系统、供应商、故障和审批规则分散在不同文件里，多跳问题必须把它们连起来。</p>'
    ]
    for rel in DOC_FILES:
        path = ROOT / rel
        parts.append(f"<h2>{html.escape(rel)}</h2>")
        parts.append(code_block(path.read_text(encoding="utf-8"), "text"))
    return "\n".join(parts)


def _strip_embeddings(obj):
    if isinstance(obj, dict):
        return {k: _strip_embeddings(v) for k, v in obj.items() if k != "embedding"}
    if isinstance(obj, list):
        return [_strip_embeddings(v) for v in obj]
    return obj


def index_summary_html() -> str:
    if not INDEX_PATH.exists():
        return '<p class="note">尚未生成 index/graph_index.json。先运行 python scripts/01_build_index.py。</p>'

    index = _strip_embeddings(json.loads(INDEX_PATH.read_text(encoding="utf-8")))
    entities = {e["id"]: e for e in index["entities"]}

    parts = [
        '<p class="note">下面是运行实验 1 后的索引摘要。向量字段已省略，只保留教学需要对照的表结构。</p>',
        "<h2>规模</h2>",
        "<table><thead><tr><th>对象</th><th>数量</th></tr></thead><tbody>",
        f"<tr><td>Document</td><td>{len(index.get('documents', []))}</td></tr>",
        f"<tr><td>TextUnit</td><td>{len(index.get('text_units', []))}</td></tr>",
        f"<tr><td>Entity</td><td>{len(index.get('entities', []))}</td></tr>",
        f"<tr><td>Relationship</td><td>{len(index.get('relationships', []))}</td></tr>",
        f"<tr><td>Community</td><td>{len(index.get('communities', []))}</td></tr>",
        "</tbody></table>",
        "<h2>实体</h2>",
        "<table><thead><tr><th>ID</th><th>名称</th><th>类型</th><th>说明</th></tr></thead><tbody>",
    ]
    for ent in index["entities"]:
        parts.append(
            "<tr>"
            f"<td>{html.escape(ent['id'])}</td>"
            f"<td>{html.escape(ent['title'])}</td>"
            f"<td>{html.escape(ent['type'])}</td>"
            f"<td>{html.escape(ent['description'])}</td>"
            "</tr>"
        )
    parts.append("</tbody></table>")

    parts.extend(
        [
            "<h2>关系</h2>",
            "<table><thead><tr><th>ID</th><th>起点</th><th>关系</th><th>终点</th></tr></thead><tbody>",
        ]
    )
    for rel in index["relationships"]:
        src = entities.get(rel["source"], {}).get("title", rel["source"])
        tgt = entities.get(rel["target"], {}).get("title", rel["target"])
        parts.append(
            "<tr>"
            f"<td>{html.escape(rel['id'])}</td>"
            f"<td>{html.escape(src)}</td>"
            f"<td>{html.escape(rel['rel'])}</td>"
            f"<td>{html.escape(tgt)}</td>"
            "</tr>"
        )
    parts.append("</tbody></table>")

    parts.append("<h2>社区报告</h2>")
    for comm in index["communities"]:
        titles = [entities[i]["title"] for i in comm["entity_ids"] if i in entities]
        parts.append(f"<h3>{html.escape(comm['title'])}</h3>")
        parts.append(f"<p>成员：{html.escape('、'.join(titles))}</p>")
        parts.append(f"<p>{html.escape(comm['report'])}</p>")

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
  line-height: 1.7;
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
h2 { font-size: 13.5pt; margin: 18px 0 8px; color: #1f4e79; page-break-after: avoid; }
h3 { font-size: 12pt; margin: 14px 0 6px; color: #243b53; page-break-after: avoid; }
p, ul, ol, blockquote, table, pre { margin: 0 0 10px; }
ul, ol { padding-left: 1.4em; }
li { margin: 3px 0; }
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
    chapters.append(section_html("appendix-b", "附录 B", "索引产物摘要（不含向量）", index_summary_html()))

    for item in CODE_APPENDICES:
        raw = (ROOT / item["path"]).read_text(encoding="utf-8")
        note = f'<p class="note">{html.escape(item["note"])}</p>'
        lang = "python"
        body = note + code_block(raw, lang)
        chapters.append(section_html(item["id"], item["kicker"], item["title"], body))

    doc = f"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
  <meta charset="utf-8">
  <title>GraphRAG 学习教程</title>
  <style>{CSS}</style>
</head>
<body>
  <section class="cover">
    <div class="cover-bar"></div>
    <p class="eyebrow">A G E N T 学 习 资 料</p>
    <h1>GraphRAG 学习教程</h1>
    <p class="subtitle">用最小实验看懂建图、索引产物和 Local / Global Search</p>
    <table class="meta">
      <tr><th>来源目录</th><td>graphrag_tutorial</td></tr>
      <tr><th>内容依据</th><td>Microsoft GraphRAG 的索引与检索方法</td></tr>
      <tr><th>内容构成</th><td>教程索引 + 第 1–4 课 + 样例原文、索引摘要与实验代码</td></tr>
      <tr><th>整理日期</th><td>2026-12-27</td></tr>
    </table>
    <p class="cover-note">本实验对齐的是 GraphRAG 方法，不是官方完整流水线。索引用人工对齐的种子图，默认离线可跑。附录 B 省略了索引里的向量字段，便于阅读表结构。</p>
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
