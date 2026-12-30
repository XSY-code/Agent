# 高级 AI Agent 架构师 · 面试整理

对照岗位：**高级 AI Agent 架构师**（杭州 · 15-20K · 13 薪 · 3-5 年 · 本科）。

本目录按 JD 拆成专题。每题给出：**考查点、参考答案、加分点、常见追问**。答案按「架构师口述」来写，面试时先给结论，再补 2～3 个落地细节。

本仓库已有的学习材料可对照复习：

- LLM 底层原理：`llm_principles/`
- LangChain / LangGraph：`langchain_project/`
- Deep Agents：`deepagents_tutorial/`
- MCP：`mcp_tutorial/`
- GraphRAG / LightRAG：`graphrag_tutorial/`、`lightrag_tutorial/`
- Agent Skill：`agent_skill_tutorial/`
- Claude Code 外壳思想：`claude_code_tutorial/`

---

## 岗位在考什么

JD 可以收成四条主线：

| 主线 | JD 原文要点 | 面试官真正想确认的事 |
| --- | --- | --- |
| Agent 内核 | 推理、搜索、发布、运行时、全生命周期 | 你能不能把 Agent 从 Demo 做成可上线系统 |
| 集群与运行时 | 模型、Prompt、知识库、工具/MCP、工作流、记忆、任务调度、多 Agent | 你能不能设计平台能力，而不只是调一个框架 |
| 平台运营 | 监控、日志追踪、告警、异常恢复、灰度、权限 | 你有没有生产意识：可观测、可回滚、可隔离 |
| 工程底座 | Java / Go / Python 至少两种；分布式、微服务、缓存、MQ、数据库、高并发高可用 | Agent 平台本质仍是后端系统，模型只是其中一层 |

JD 点名的技术栈：

- 语言与中间件：Python、Java、Go、微服务、Docker、Elasticsearch、PostgreSQL、MySQL、Redis、MongoDB
- LLM：Prompt Engineering、Function Calling、MCP、RAG、向量检索、推理评测、模型服务
- 框架：Deep Agents、LangGraph、LangChain、AgentScope

---

## 文件索引

| 顺序 | 文件 | 覆盖范围 | 建议用时 |
| --- | --- | --- | --- |
| 0 | [README.md](README.md) | 岗位对照与复习路径（本文件） | 10 分钟 |
| 1 | [01_岗位解读与开场.md](01_岗位解读与开场.md) | 自我介绍、项目深挖、为什么匹配这个岗 | 40 分钟 |
| 2 | [02_语言与系统设计.md](02_语言与系统设计.md) | Java / Go / Python、系统设计基本功 | 60 分钟 |
| 3 | [03_分布式与中间件.md](03_分布式与中间件.md) | 微服务、缓存、MQ、数据库、ES、Docker、高可用 | 70 分钟 |
| 4 | [04_LLM_Prompt_FunctionCalling.md](04_LLM_Prompt_FunctionCalling.md) | LLM 体系、Prompt、Function Calling、评测、模型服务 | 70 分钟 |
| 5 | [05_RAG与向量检索.md](05_RAG与向量检索.md) | RAG、切分、混合检索、重排、GraphRAG、评测 | 60 分钟 |
| 6 | [06_MCP与工具安全.md](06_MCP与工具安全.md) | MCP 协议、工具设计、注入与权限 | 50 分钟 |
| 7 | [07_Agent框架对比.md](07_Agent框架对比.md) | LangChain、LangGraph、Deep Agents、AgentScope | 70 分钟 |
| 8 | [08_Agent内核与多Agent.md](08_Agent内核与多Agent.md) | 推理循环、记忆、工作流、任务调度、多 Agent | 70 分钟 |
| 9 | [09_平台工程可观测与安全.md](09_平台工程可观测与安全.md) | 监控追踪、灰度、权限、异常恢复、发布 | 50 分钟 |
| 10 | [10_系统设计场景题.md](10_系统设计场景题.md) | 现场设计题：Agent 平台、知识库、多 Agent 协作 | 80 分钟 |
| 11 | [11_模拟面试与自检清单.md](11_模拟面试与自检清单.md) | 一轮完整模拟、答题清单、不会时怎么答 | 40 分钟 |

---

## 建议复习路径

按「先能讲清楚，再能画架构，最后能扛追问」来排：

1. **第 1 天**：`01` + `04` + `08`。先把 Agent 主线讲顺，这是这个岗的主战场。
2. **第 2 天**：`07` + `06` + `05`。框架对比、MCP、RAG，JD 里写得很具体。
3. **第 3 天**：`02` + `03`。补工程底座。这个岗标题是架构师，分布式题几乎必问。
4. **第 4 天**：`09` + `10`。平台运营和系统设计，用来拉开和普通 Agent 开发的差距。
5. **第 5 天**：`11` 完整模拟一遍，把答不顺的题回对应专题重看。

每题建议按这个节奏练：

1. 先自己讲 60～90 秒。
2. 对照参考答案，补上漏掉的关键词。
3. 再答一遍「常见追问」。
4. 最后用自己的项目举一个例子，避免只背概念。

---

## 答题结构（建议固定用）

1. **一句话结论**：先回答「是什么 / 怎么选 / 怎么做」。
2. **拆开讲**：原理、关键组件、适用边界。
3. **落地细节**：超时、重试、幂等、权限、观测，至少点到两处。
4. **取舍**：什么时候不用这个方案。
5. **项目映射**：用自己做过的事证明，而不是停在名词。

---

## 使用说明

- 答案是面试口述稿，不是官方文档摘录。框架 API 以你面试前核对的版本为准。
- Deep Agents 细节可对照 `deepagents_tutorial/`；MCP 细节可对照 `mcp_tutorial/`。
- 项目经历请换成你自己的真实案例。没有生产经验时，用本仓库做过的实验，并明确说「这是学习项目，生产上我会补哪些能力」。
