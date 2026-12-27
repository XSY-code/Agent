# -*- coding: utf-8 -*-
"""把 langchain_project 合成一份可打印的 HTML，再交给浏览器导出 PDF。"""

from __future__ import annotations

import html
import re
from pathlib import Path

import markdown

ROOT = Path(__file__).resolve().parent
BUILD_DIR = ROOT / "_pdf_build"
HTML_PATH = BUILD_DIR / "tutorial.html"
MD = markdown.Markdown(extensions=["tables", "fenced_code", "sane_lists", "nl2br"])

PARTS = [
    {
        "id": "part-01",
        "kicker": "第 1 部分",
        "title": "入门基础",
        "intro": """
本部分建立整体图景：环境与依赖、API Key 的存放方式、LangChain / LangGraph / LangSmith 的分工，以及智能体「模型反复调用工具直到完成任务」的工作方式。

对应课时：

- `01_basics/01_env_and_ecosystem.py`：环境、生态、智能体循环（离线可跑）
- `01_basics/02_first_agent_invoke.py`：第一次 `create_agent` 与 `invoke`（需要 LLM）

小练习：给 `02_first_agent_invoke.py` 再加一个「当前时间」工具并成功调用。
""",
        "lessons": [
            ("01_basics/01_env_and_ecosystem.py", "lesson-01-01", "1.1", "环境、生态分工与智能体工作方式"),
            ("01_basics/02_first_agent_invoke.py", "lesson-01-02", "1.2", "第一次调用智能体"),
        ],
    },
    {
        "id": "part-02",
        "kicker": "第 2 部分",
        "title": "核心组件",
        "intro": """
本部分拆开智能体的四块积木：模型、消息、工具、`create_agent`，以及系统提示词如何约束行为。

对应课时：

- `02_core/01_models.py`：模型初始化与 invoke / stream / batch
- `02_core/02_messages.py`：四种消息角色与 dict 写法
- `02_core/03_tools.py`：`@tool`、schema、错误返回
- `02_core/04_create_agent.py`：组装模型、工具与提示词
- `02_core/05_system_prompt.py`：松散提示与约束提示对比

小练习：改写严格提示词，让模型拒绝回答诗歌请求。
""",
        "lessons": [
            ("02_core/01_models.py", "lesson-02-01", "2.1", "模型 Models"),
            ("02_core/02_messages.py", "lesson-02-02", "2.2", "消息 Messages"),
            ("02_core/03_tools.py", "lesson-02-03", "2.3", "工具 Tools"),
            ("02_core/04_create_agent.py", "lesson-02-04", "2.4", "智能体 create_agent"),
            ("02_core/05_system_prompt.py", "lesson-02-05", "2.5", "系统提示词"),
        ],
    },
    {
        "id": "part-03",
        "kicker": "第 3 部分",
        "title": "常用能力",
        "intro": """
本部分覆盖生产里最常用的能力：短期记忆、长期记忆、结构化输出、流式输出和中间件。

对应课时：

- `03_capabilities/01_short_term_memory.py`：checkpointer + thread_id
- `03_capabilities/02_long_term_memory.py`：store 跨会话保存偏好
- `03_capabilities/03_structured_output.py`：Pydantic + ToolStrategy
- `03_capabilities/04_streaming.py`：updates / messages / 组合模式
- `03_capabilities/05_middleware.py`：重试、错误处理、调用上限、自定义中间件

小练习：用两个 thread_id 验证短期记忆隔离；用同一 user_id 验证长期偏好跨 thread。
""",
        "lessons": [
            ("03_capabilities/01_short_term_memory.py", "lesson-03-01", "3.1", "短期记忆"),
            ("03_capabilities/02_long_term_memory.py", "lesson-03-02", "3.2", "长期记忆"),
            ("03_capabilities/03_structured_output.py", "lesson-03-03", "3.3", "结构化输出"),
            ("03_capabilities/04_streaming.py", "lesson-03-04", "3.4", "流式输出"),
            ("03_capabilities/05_middleware.py", "lesson-03-05", "3.5", "中间件 Middleware"),
        ],
    },
    {
        "id": "part-04",
        "kicker": "第 4 部分",
        "title": "检索与知识库（RAG）",
        "intro": """
本部分走完 RAG 全链路：加载文档、切分、向量化、入库、检索、提升质量，以及把检索接到智能体上的两种用法。

默认使用 `LocalHashEmbeddings`，完全离线，便于学流程；语义弱于真实 embedding 模型。生产请换成真实向量模型。

对应课时：

- `04_rag/01_concepts_and_load.py`：Document 与 metadata
- `04_rag/02_chunking.py`：RecursiveCharacterTextSplitter
- `04_rag/03_embeddings_and_store.py`：向量化入库
- `04_rag/04_query_and_retrieve.py`：similarity_search 与 retriever
- `04_rag/05_retrieval_quality.py`：过滤、改写、MMR 等
- `04_rag/06_rag_agent.py`：检索作工具 vs 固定先检索再生成

小练习：改 `company_policy.txt` 几条规则，看检索是否跟上。
""",
        "lessons": [
            ("04_rag/01_concepts_and_load.py", "lesson-04-01", "4.1", "概念与 Document 加载"),
            ("04_rag/02_chunking.py", "lesson-04-02", "4.2", "文档切分"),
            ("04_rag/03_embeddings_and_store.py", "lesson-04-03", "4.3", "向量化与入库"),
            ("04_rag/04_query_and_retrieve.py", "lesson-04-04", "4.4", "查询与检索"),
            ("04_rag/05_retrieval_quality.py", "lesson-04-05", "4.5", "提升检索质量"),
            ("04_rag/06_rag_agent.py", "lesson-04-06", "4.6", "RAG 接入智能体"),
        ],
    },
    {
        "id": "part-05",
        "kicker": "第 5 部分",
        "title": "进阶控制",
        "intro": """
本部分讨论如何把智能体管住：给对上下文、在危险操作前停下来等人、拦截不合规输入输出、接入 MCP，以及用路由拆成多个专员。

对应课时：

- `05_advanced/01_context_engineering.py`：上下文工程清单
- `05_advanced/02_human_in_the_loop.py`：approve / edit / reject / respond
- `05_advanced/03_guardrails.py`：输入护栏与输出打码
- `05_advanced/04_mcp_optional.py`：MCP 接入（缺包则跳过）
- `05_advanced/05_multi_agent.py`：路由到天气 / 政策 / 综合专员

协议本身和离线实验见仓库里的 `mcp_tutorial/`。

小练习：在 HITL 课把 approve 改成 reject，观察后续回复。
""",
        "lessons": [
            ("05_advanced/01_context_engineering.py", "lesson-05-01", "5.1", "上下文工程"),
            ("05_advanced/02_human_in_the_loop.py", "lesson-05-02", "5.2", "人工介入 HITL"),
            ("05_advanced/03_guardrails.py", "lesson-05-03", "5.3", "安全护栏 Guardrails"),
            ("05_advanced/04_mcp_optional.py", "lesson-05-04", "5.4", "MCP 接入（可选）"),
            ("05_advanced/05_multi_agent.py", "lesson-05-05", "5.5", "多智能体模式"),
        ],
    },
    {
        "id": "part-06",
        "kicker": "第 6 部分",
        "title": "LangGraph",
        "intro": """
LangGraph 用状态图描述流程。本部分从最小可运行图开始，依次讲状态合并、条件边、并行分发、持久化，以及中断恢复与历史回溯。

对应课时（全部可离线运行）：

- `06_langgraph/01_graph_basics.py`：StateGraph、compile、START / END
- `06_langgraph/02_state_and_reducers.py`：reducer 与 add_messages
- `06_langgraph/03_nodes_and_edges.py`：普通边与条件边
- `06_langgraph/04_send_and_command.py`：Send 并行、Command 跳转
- `06_langgraph/05_persistence.py`：内存 / Sqlite checkpointer 与 store
- `06_langgraph/06_interrupt_and_retry.py`：interrupt、resume、历史快照

小练习：给条件边再加一个「负数」分支。
""",
        "lessons": [
            ("06_langgraph/01_graph_basics.py", "lesson-06-01", "6.1", "图的基本概念"),
            ("06_langgraph/02_state_and_reducers.py", "lesson-06-02", "6.2", "状态与 reducer"),
            ("06_langgraph/03_nodes_and_edges.py", "lesson-06-03", "6.3", "节点与边"),
            ("06_langgraph/04_send_and_command.py", "lesson-06-04", "6.4", "Send 与 Command"),
            ("06_langgraph/05_persistence.py", "lesson-06-05", "6.5", "持久化"),
            ("06_langgraph/06_interrupt_and_retry.py", "lesson-06-06", "6.6", "中断、回溯与容错"),
        ],
    },
    {
        "id": "part-07",
        "kicker": "第 7 部分",
        "title": "工程化",
        "intro": """
本部分把学习项目收束到可观测、可测试、可评估。LangSmith 追踪在无密钥时安全跳过；单元测试不依赖真实模型调用。

对应课时与测试：

- `07_engineering/01_observability.py`：LangSmith tracing
- `07_engineering/02_unit_and_integration.py`：单元测试与集成测试
- `07_engineering/03_evaluation.py`：检索用例评估
- `07_engineering/test_rag_store.py`、`test_tools_and_chunking.py`：pytest 用例

部署 / Studio：把智能体做成服务、用 LangSmith Studio 可视化调试，属于上线阶段；本仓库以本地可运行课为主。

小练习：给 `test_rag_store.py` 再加一个「酒店 600」断言。
""",
        "lessons": [
            ("07_engineering/01_observability.py", "lesson-07-01", "7.1", "观测与 LangSmith"),
            ("07_engineering/02_unit_and_integration.py", "lesson-07-02", "7.2", "单元测试与集成测试"),
            ("07_engineering/03_evaluation.py", "lesson-07-03", "7.3", "评估 Evaluation"),
        ],
    },
]

APPENDICES = [
    {
        "id": "appendix-a",
        "kicker": "附录 A",
        "title": "公共模块 common/",
        "note": "所有课时共用的路径、模型加载和本地 embedding。密钥不会被打印。",
        "files": [
            ("common/__init__.py", "python"),
            ("common/paths.py", "python"),
            ("common/model.py", "python"),
            ("common/local_embeddings.py", "python"),
        ],
    },
    {
        "id": "appendix-b",
        "kicker": "附录 B",
        "title": "示例数据 data/",
        "note": "RAG、工具课和评估用例使用的虚构文档。工具课读取 sample_notes_for_tools.txt，避免与 notes.txt 撞名。",
        "files": [
            ("data/sample_docs/company_policy.txt", "text"),
            ("data/sample_docs/langchain_intro.txt", "text"),
            ("data/sample_docs/rag_faq.txt", "text"),
            ("data/sample_notes_for_tools.txt", "text"),
        ],
    },
    {
        "id": "appendix-c",
        "kicker": "附录 C",
        "title": "依赖、脚本与测试",
        "note": "requirements.txt 锁定与当前学习环境对齐的版本。离线课可用 scripts/run_offline_lessons.py 批量冒烟。",
        "files": [
            ("requirements.txt", "text"),
            ("scripts/run_offline_lessons.py", "python"),
            ("07_engineering/test_tools_and_chunking.py", "python"),
            ("07_engineering/test_rag_store.py", "python"),
        ],
    },
    {
        "id": "appendix-d",
        "kicker": "附录 D",
        "title": "学习笔记 notes.txt",
        "note": "按官方文档目录整理的七大部分知识点原文，作为本项目的学习提纲。",
        "files": [
            ("notes.txt", "text"),
        ],
    },
]


def reset_md() -> None:
    MD.reset()


def protect_windows_paths(text: str) -> str:
    """Markdown 会把 \\. 当成转义点号，Windows 路径需先包进代码标记。"""
    return re.sub(
        r"[A-Za-z]:\\[^\s）)】（(，。；、]+",
        lambda m: f"`{m.group(0)}`",
        text,
    )


def render_markdown(text: str) -> str:
    reset_md()
    return MD.convert(protect_windows_paths(text))


def code_block(content: str, lang: str = "") -> str:
    cls = f' class="language-{html.escape(lang)}"' if lang else ""
    return f"<pre><code{cls}>{html.escape(content.rstrip())}\n</code></pre>"


def extract_docstring(source: str) -> str:
    match = re.match(r'\s*"""(.*?)"""', source, flags=re.S)
    if not match:
        match = re.match(r"\s*'''(.*?)'''", source, flags=re.S)
    if not match:
        return ""
    return match.group(1).strip()


def docstring_to_markdown(doc: str) -> str:
    lines = []
    for raw in doc.splitlines():
        line = raw.rstrip()
        if line.startswith("【") and "】" in line:
            continue
        if line.startswith("覆盖知识点"):
            lines.append("### 覆盖知识点")
            continue
        if line.startswith("运行：") or line.startswith("需要：") or line.startswith("（") or line.startswith("说明："):
            lines.append(line)
            lines.append("")
            continue
        if line.startswith("- "):
            lines.append(line)
            continue
        if not line:
            lines.append("")
            continue
        lines.append(line)
    return "\n".join(lines).strip()


def section_html(anchor: str, kicker: str, title: str, body: str) -> str:
    return f"""
<section class="chapter" id="{html.escape(anchor)}">
  <p class="kicker">{html.escape(kicker)}</p>
  <h1>{html.escape(title)}</h1>
  {body}
</section>
"""


def toc_html() -> str:
    rows = [
        '<a class="toc-row" href="#guide"><span class="toc-kicker">导读</span>'
        '<span class="toc-title">项目说明与学习路径</span></a>',
        '<a class="toc-row" href="#outline"><span class="toc-kicker">提纲</span>'
        '<span class="toc-title">七大部分知识点对照</span></a>',
    ]
    for part in PARTS:
        rows.append(
            f'<a class="toc-row toc-part" href="#{part["id"]}">'
            f'<span class="toc-kicker">{html.escape(part["kicker"])}</span>'
            f'<span class="toc-title">{html.escape(part["title"])}</span></a>'
        )
        for _path, anchor, num, title in part["lessons"]:
            rows.append(
                f'<a class="toc-row toc-lesson" href="#{anchor}">'
                f'<span class="toc-kicker">{html.escape(num)}</span>'
                f'<span class="toc-title">{html.escape(title)}</span></a>'
            )
    for item in APPENDICES:
        rows.append(
            f'<a class="toc-row" href="#{item["id"]}">'
            f'<span class="toc-kicker">{html.escape(item["kicker"])}</span>'
            f'<span class="toc-title">{html.escape(item["title"])}</span></a>'
        )
    return "\n".join(rows)


def lesson_body(rel_path: str) -> str:
    source = (ROOT / rel_path).read_text(encoding="utf-8")
    doc = extract_docstring(source)
    parts = [
        f'<p class="file-path">源文件：<code>{html.escape(rel_path)}</code></p>',
    ]
    if doc:
        parts.append(render_markdown(docstring_to_markdown(doc)))
    parts.append("<h2>完整源码</h2>")
    parts.append(code_block(source, "python"))
    return "\n".join(parts)


def appendix_body(item: dict) -> str:
    chunks = [f'<p class="note">{html.escape(item["note"])}</p>']
    for rel_path, lang in item["files"]:
        raw = (ROOT / rel_path).read_text(encoding="utf-8")
        chunks.append(f"<h2>{html.escape(rel_path)}</h2>")
        if rel_path.endswith(".txt") and rel_path == "notes.txt":
            chunks.append(render_markdown(raw))
        elif rel_path.endswith(".txt") and not rel_path.endswith("requirements.txt"):
            chunks.append(code_block(raw, "text"))
        else:
            chunks.append(code_block(raw, lang))
    return "\n".join(chunks)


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
  padding: 5px 0;
  border-bottom: 1px solid #edf2f7;
  color: inherit;
  text-decoration: none;
}
.toc-part { margin-top: 6px; }
.toc-lesson { padding-left: 12px; }
.toc-kicker {
  width: 78px;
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
.file-path {
  color: #52606d;
  font-size: 10pt;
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
  font-size: 8.4pt;
  line-height: 1.5;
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

    readme = (ROOT / "README.md").read_text(encoding="utf-8")
    readme = re.sub(r"^# .+\n+", "", readme, count=1)
    chapters.append(section_html("guide", "导读", "项目说明与学习路径", render_markdown(readme)))

    notes = (ROOT / "notes.txt").read_text(encoding="utf-8")
    chapters.append(section_html("outline", "提纲", "七大部分知识点对照", render_markdown(notes)))

    for part in PARTS:
        chapters.append(
            section_html(part["id"], part["kicker"], part["title"], render_markdown(part["intro"]))
        )
        for rel_path, anchor, num, title in part["lessons"]:
            chapters.append(
                section_html(anchor, f"课时 {num}", title, lesson_body(rel_path))
            )

    for item in APPENDICES:
        chapters.append(section_html(item["id"], item["kicker"], item["title"], appendix_body(item)))

    doc = f"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
  <meta charset="utf-8">
  <title>LangChain 系统学习教程</title>
  <style>{CSS}</style>
</head>
<body>
  <section class="cover">
    <div class="cover-bar"></div>
    <p class="eyebrow">A G E N T 学 习 资 料</p>
    <h1>LangChain 系统学习教程</h1>
    <p class="subtitle">从 create_agent 到 RAG、LangGraph 与工程化的动手课时</p>
    <table class="meta">
      <tr><th>来源目录</th><td>langchain_project</td></tr>
      <tr><th>内容依据</th><td>LangChain / LangGraph 官方文档与本仓库课时脚本</td></tr>
      <tr><th>内容构成</th><td>导读 + 知识点提纲 + 7 大部分 32 课 + 公共模块、示例数据、测试与笔记</td></tr>
      <tr><th>运行环境</th><td>Python 3.11+，LangChain 1.3.x，默认 DeepSeek</td></tr>
      <tr><th>整理日期</th><td>2026-12-27</td></tr>
    </table>
    <p class="cover-note">讲解用中文，示例代码以 Python 为准。模型配置读取父目录 .env 中的 LLM_MODEL / LLM_API_KEY / LLM_API_BASE，课时脚本不会打印密钥。未配置 LLM 时，需要模型的课时会跳过调用；离线课可照常运行。</p>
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
