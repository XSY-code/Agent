# -*- coding: utf-8 -*-
"""把 lightrag_tutorial 合成一份可打印的 HTML，再交给浏览器导出 PDF。"""

from __future__ import annotations

import html
import json
import re
import xml.etree.ElementTree as ET
from pathlib import Path

import markdown

ROOT = Path(__file__).resolve().parent
BUILD_DIR = ROOT / "_pdf_build"
HTML_PATH = BUILD_DIR / "tutorial.html"
STORAGE_DIR = ROOT / "rag_storage"
GRAPHML_NS = {"g": "http://graphml.graphdrawing.org/xmlns"}

LESSONS = [
    ("README.md", "readme", "教程索引", "LightRAG 中文课时"),
    ("01_什么是lightrag.md", "lesson-01", "第 1 课", "第 1 课：什么是 LightRAG"),
    ("02_安装与第一次问答.md", "lesson-02", "第 2 课", "第 2 课：安装与第一次问答"),
    ("03_索引产物.md", "lesson-03", "第 3 课", "第 3 课：索引产物"),
    ("04_查询模式.md", "lesson-04", "第 4 课", "第 4 课：查询模式"),
    ("05_更新删除与存储.md", "lesson-05", "第 5 课", "第 5 课：更新、删除与存储"),
    ("06_练习与检查清单.md", "lesson-06", "第 6 课", "第 6 课：练习与检查清单"),
]

DOC_FILES = [
    "data/docs/01_组织架构.txt",
    "data/docs/02_系统与供应商.txt",
    "data/docs/03_故障记录.txt",
    "data/docs/04_采购政策.txt",
    "data/docs/05_差旅报销.txt",
    "data/extra/06_法务会签.txt",
]

CODE_APPENDICES = [
    {
        "id": "appendix-c",
        "kicker": "附录 C",
        "title": "requirements.txt",
        "path": "requirements.txt",
        "lang": "text",
        "note": "本课依赖。LLM 走父目录 .env 的 OpenAI 兼容接口，Embedding 使用本机缓存的中文模型。",
    },
    {
        "id": "appendix-d",
        "kicker": "附录 D",
        "title": "common/paths.py",
        "path": "common/paths.py",
        "lang": "python",
        "note": "样例文档、补充文档、工作目录和仓库根路径。",
    },
    {
        "id": "appendix-e",
        "kicker": "附录 E",
        "title": "common/env.py",
        "path": "common/env.py",
        "lang": "python",
        "note": "加载父目录 .env，检查 LLM 配置是否齐全，不打印密钥。",
    },
    {
        "id": "appendix-f",
        "kicker": "附录 F",
        "title": "common/models.py",
        "path": "common/models.py",
        "lang": "python",
        "note": "本地中文 Embedding 与 DeepSeek 兼容的 LLM 调用封装。",
    },
    {
        "id": "appendix-g",
        "kicker": "附录 G",
        "title": "common/rag.py",
        "path": "common/rag.py",
        "lang": "python",
        "note": "创建 LightRAG 实例、初始化存储、插入样例文档，以及默认 QueryParam。",
    },
    {
        "id": "appendix-h",
        "kicker": "附录 H",
        "title": "scripts/01_env_check.py",
        "path": "scripts/01_env_check.py",
        "lang": "python",
        "note": "实验 1：检查包、LLM、本地 Embedding 和样例文档。",
    },
    {
        "id": "appendix-i",
        "kicker": "附录 I",
        "title": "scripts/02_build_index.py",
        "path": "scripts/02_build_index.py",
        "lang": "python",
        "note": "实验 2：把 5 篇样例写入 LightRAG，触发实体关系抽取。",
    },
    {
        "id": "appendix-j",
        "kicker": "附录 J",
        "title": "scripts/03_inspect_storage.py",
        "path": "scripts/03_inspect_storage.py",
        "lang": "python",
        "note": "实验 3：只读检查 rag_storage/ 里的 KV、图谱和文档状态。",
    },
    {
        "id": "appendix-k",
        "kicker": "附录 K",
        "title": "scripts/04_query_modes.py",
        "path": "scripts/04_query_modes.py",
        "lang": "python",
        "note": "实验 4：对比 naive / local / global / mix 的检索结果。",
    },
    {
        "id": "appendix-l",
        "kicker": "附录 L",
        "title": "scripts/05_inspect_context.py",
        "path": "scripts/05_inspect_context.py",
        "lang": "python",
        "note": "实验 5：把多跳题的检索上下文拆开看。",
    },
    {
        "id": "appendix-m",
        "kicker": "附录 M",
        "title": "scripts/06_update_and_delete.py",
        "path": "scripts/06_update_and_delete.py",
        "lang": "python",
        "note": "实验 6：增量插入补充文档，再按文档 ID 删除。",
    },
    {
        "id": "appendix-n",
        "kicker": "附录 N",
        "title": "scripts/run_all.py",
        "path": "scripts/run_all.py",
        "lang": "python",
        "note": "按顺序跑完全部实验。",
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
        ("appendix-a", "附录 A", "样例原文 data/docs 与 data/extra"),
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
        '<p class="note">前 5 篇是初始语料，人名、系统、供应商、故障和审批规则分散在不同文件里。'
        "第 6 篇只在增量更新实验中插入，用来观察新实体如何并入旧图。</p>"
    ]
    for rel in DOC_FILES:
        path = ROOT / rel
        parts.append(f"<h2>{html.escape(rel)}</h2>")
        parts.append(code_block(path.read_text(encoding="utf-8"), "text"))
    return "\n".join(parts)


def _load_json(name: str):
    path = STORAGE_DIR / name
    if not path.exists():
        return None
    return json.loads(path.read_text(encoding="utf-8"))


def _sep(text: str) -> str:
    return (text or "").replace("<SEP>", "；")


def _graph_data() -> tuple[list[dict], list[dict]]:
    path = STORAGE_DIR / "graph_chunk_entity_relation.graphml"
    if not path.exists():
        return [], []
    root = ET.parse(path).getroot()
    nodes = []
    for node in root.findall(".//g:node", GRAPHML_NS):
        data = {item.attrib.get("key"): (item.text or "") for item in node.findall("g:data", GRAPHML_NS)}
        nodes.append(
            {
                "id": node.attrib.get("id", ""),
                "type": data.get("d1", ""),
                "description": _sep(data.get("d2", "")),
                "file_path": _sep(data.get("d4", "")).replace("；", "、"),
            }
        )
    edges = []
    for edge in root.findall(".//g:edge", GRAPHML_NS):
        data = {item.attrib.get("key"): (item.text or "") for item in edge.findall("g:data", GRAPHML_NS)}
        edges.append(
            {
                "source": edge.attrib.get("source", ""),
                "target": edge.attrib.get("target", ""),
                "description": _sep(data.get("d8", "")),
                "file_path": _sep(data.get("d11", "")).replace("；", "、"),
            }
        )
    return nodes, edges


def index_summary_html() -> str:
    graph_path = STORAGE_DIR / "graph_chunk_entity_relation.graphml"
    docs_path = STORAGE_DIR / "kv_store_full_docs.json"
    if not graph_path.exists() or not docs_path.exists():
        return '<p class="note">尚未生成 rag_storage/。先运行 python scripts/02_build_index.py。</p>'

    files = sorted(p for p in STORAGE_DIR.iterdir() if p.is_file() and not p.name.startswith("."))
    docs = _load_json("kv_store_full_docs.json") or {}
    chunks = _load_json("kv_store_text_chunks.json") or {}
    status = _load_json("kv_store_doc_status.json") or {}
    nodes, edges = _graph_data()

    parts = [
        '<p class="note">下面是本机一次真实抽取后的索引摘要。向量字段和 LLM 缓存正文已省略，只保留教学需要对照的表结构。'
        "抽取结果会随模型变化，这里记录的是整理 PDF 时 rag_storage/ 中的内容。</p>",
        "<h2>落盘文件</h2>",
        "<table><thead><tr><th>文件</th><th>大小</th><th>作用</th></tr></thead><tbody>",
    ]
    roles = {
        "kv_store_full_docs.json": "KV：原文",
        "kv_store_text_chunks.json": "KV：文本块",
        "kv_store_full_entities.json": "KV：每篇文档抽出的实体名",
        "kv_store_full_relations.json": "KV：每篇文档抽出的关系对",
        "kv_store_entity_chunks.json": "KV：实体对应的文本块",
        "kv_store_relation_chunks.json": "KV：关系对应的文本块",
        "kv_store_llm_response_cache.json": "KV：抽取与问答缓存",
        "kv_store_doc_status.json": "Doc Status：文档处理状态",
        "vdb_chunks.json": "Vector：文本块向量",
        "vdb_entities.json": "Vector：实体向量",
        "vdb_relationships.json": "Vector：关系向量",
        "graph_chunk_entity_relation.graphml": "Graph：实体关系图",
        "kv_workspace_config.json": "工作区配置",
        "config_storage_anchor.json": "存储锚点",
    }
    for path in files:
        size = path.stat().st_size
        size_text = f"{size} B" if size < 1024 else f"{size / 1024:.1f} KB"
        parts.append(
            "<tr>"
            f"<td>{html.escape(path.name)}</td>"
            f"<td>{html.escape(size_text)}</td>"
            f"<td>{html.escape(roles.get(path.name, '本地状态'))}</td>"
            "</tr>"
        )
    parts.append("</tbody></table>")

    parts.extend(
        [
            "<h2>规模</h2>",
            "<table><thead><tr><th>对象</th><th>数量</th></tr></thead><tbody>",
            f"<tr><td>原文</td><td>{len(docs)}</td></tr>",
            f"<tr><td>文本块</td><td>{len(chunks)}</td></tr>",
            f"<tr><td>图谱节点</td><td>{len(nodes)}</td></tr>",
            f"<tr><td>图谱边</td><td>{len(edges)}</td></tr>",
            "</tbody></table>",
            "<h2>文档状态</h2>",
            "<table><thead><tr><th>文档 ID</th><th>状态</th><th>块数</th><th>文件</th></tr></thead><tbody>",
        ]
    )
    for doc_id, item in status.items():
        parts.append(
            "<tr>"
            f"<td>{html.escape(str(doc_id))}</td>"
            f"<td>{html.escape(str(item.get('status', '')))}</td>"
            f"<td>{html.escape(str(item.get('chunks_count', '')))}</td>"
            f"<td>{html.escape(str(item.get('file_path', '')))}</td>"
            "</tr>"
        )
    parts.append("</tbody></table>")

    parts.extend(
        [
            "<h2>实体</h2>",
            '<table class="entities"><thead><tr><th>名称</th><th>类型</th><th>说明</th></tr></thead><tbody>',
        ]
    )
    for node in nodes:
        source = f'<div class="src">来源：{html.escape(node["file_path"])}</div>' if node["file_path"] else ""
        parts.append(
            "<tr>"
            f"<td>{html.escape(node['id'])}</td>"
            f"<td>{html.escape(node['type'])}</td>"
            f"<td>{html.escape(node['description'])}{source}</td>"
            "</tr>"
        )
    parts.append("</tbody></table>")

    parts.extend(
        [
            "<h2>关系</h2>",
            '<table class="relations"><thead><tr><th>起点</th><th>终点</th><th>说明</th></tr></thead><tbody>',
        ]
    )
    for edge in edges:
        parts.append(
            "<tr>"
            f"<td>{html.escape(edge['source'])}</td>"
            f"<td>{html.escape(edge['target'])}</td>"
            f"<td>{html.escape(edge['description'])}</td>"
            "</tr>"
        )
    parts.append("</tbody></table>")
    parts.append(
        '<p class="note">多跳题「酒店查询失败后切换备用供应商该由谁批准」依赖这条链：'
        "故障记录连到途安信息与紧急采购，紧急采购再连到赵敏。附录里可以看到「赵敏 → 紧急采购」这条边已经抽出。</p>"
    )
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
  font-size: 9.2pt;
  page-break-inside: auto;
  table-layout: auto;
}
th, td {
  border: 1px solid #d9e2ec;
  padding: 6px 8px;
  vertical-align: top;
  text-align: left;
  word-break: break-word;
}
th { background: #e8eef4; color: #12263a; white-space: nowrap; }
tr { page-break-inside: avoid; }
table.entities td:nth-child(1),
table.entities td:nth-child(2),
table.relations td:nth-child(1),
table.relations td:nth-child(2) {
  white-space: nowrap;
  width: 1%;
}
.src {
  margin-top: 3px;
  color: #52606d;
  font-size: 8.4pt;
}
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

    chapters.append(section_html("appendix-a", "附录 A", "样例原文 data/docs 与 data/extra", docs_html()))
    chapters.append(section_html("appendix-b", "附录 B", "索引产物摘要（不含向量）", index_summary_html()))

    for item in CODE_APPENDICES:
        raw = (ROOT / item["path"]).read_text(encoding="utf-8")
        note = f'<p class="note">{html.escape(item["note"])}</p>'
        body = note + code_block(raw, item["lang"])
        chapters.append(section_html(item["id"], item["kicker"], item["title"], body))

    doc = f"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
  <meta charset="utf-8">
  <title>LightRAG 学习教程</title>
  <style>{CSS}</style>
</head>
<body>
  <section class="cover">
    <div class="cover-bar"></div>
    <p class="eyebrow">A G E N T 学 习 资 料</p>
    <h1>LightRAG 学习教程</h1>
    <p class="subtitle">用真实 SDK 跑通建索引、查询模式、检查产物和增量更新</p>
    <table class="meta">
      <tr><th>来源目录</th><td>lightrag_tutorial</td></tr>
      <tr><th>内容依据</th><td>LightRAG SDK 的索引、检索与存储方法</td></tr>
      <tr><th>内容构成</th><td>教程索引 + 第 1–6 课 + 样例原文、索引摘要与实验代码</td></tr>
      <tr><th>整理日期</th><td>2026-12-27</td></tr>
    </table>
    <p class="cover-note">本课时会真正调用 LLM 抽取实体关系，并使用 LightRAG 自己的存储与查询模式。语料继续使用虚构公司「星河科技」，方便和 GraphRAG 最小实验对照。附录 B 省略了向量字段，便于阅读表结构。</p>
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
