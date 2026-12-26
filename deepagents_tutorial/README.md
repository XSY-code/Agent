# 学习 Deep Agents 教程

本教程整理学习 **LangChain Deep Agents** 需要掌握的知识点。Deep Agents 是面向复杂、多步骤任务的 agent harness（智能体运行外壳）：在 LangChain 的工具循环和 LangGraph 的运行时之上，内置虚拟文件系统、上下文压缩、子智能体委派和人工审批。

内容对照当前官方文档目录（[Deep Agents overview](https://docs.langchain.com/oss/python/deepagents/overview)）。讲解用中文，示例代码以 Python 为准。本仓库已有的 LangChain 课时在 `langchain_project/`，Agent Skill 教程在 `agent_skill_tutorial/`，学 Deep Agents 前建议先掌握这两部分的基础。

## 学习目标

学完后你应该能够：

1. 说清楚 Deep Agents、LangChain、LangGraph 三层分别解决什么问题，以及什么时候该用哪一层。
2. 用 `create_deep_agent` 创建智能体，配置模型、工具、系统提示词，并完成一次 `invoke`。
3. 理解内置文件系统工具、可插拔 backend、路径权限，以及沙箱和解释器各自适用的场景。
4. 用 Skills 做按需知识加载，用 `AGENTS.md` 做跨会话记忆，并说明二者和系统提示词的区别。
5. 说清楚长任务里上下文如何被卸载、摘要和隔离，以及子智能体、任务清单各自何时启用。
6. 配置人工审批、流式输出、容错中间件，并知道上线时 `thread_id`、`context`、记忆作用域要怎么配。

## 建议学习顺序

| 顺序 | 文件 | 内容 | 建议先复习 |
| --- | --- | --- | --- |
| 0 | [README.md](README.md) | 教程索引（本文件） | — |
| 1 | [01_什么是Deep_Agents.md](01_什么是Deep_Agents.md) | harness 定位、四层能力、和 LangChain / LangGraph 的分工 | `langchain_project` 入门 |
| 2 | [02_安装与第一个deep_agent.md](02_安装与第一个deep_agent.md) | 安装、模型要求、`create_deep_agent`、`invoke` | `02_core`、`common/model.py` |
| 3 | [03_模型与核心参数.md](03_模型与核心参数.md) | `provider:model`、模型实例、`create_deep_agent` 参数、结构化输出 | `02_core/01_models.py` |
| 4 | [04_工具与执行环境.md](04_工具与执行环境.md) | 自定义工具、MCP、内置文件系统工具、流式输出 | `02_core/03_tools.py` |
| 5 | [05_后端权限与沙箱.md](05_后端权限与沙箱.md) | Backend、权限规则、沙箱、解释器 | — |
| 6 | [06_Skills与Memory.md](06_Skills与Memory.md) | 渐进式加载、`AGENTS.md`、记忆作用域 | `agent_skill_tutorial` |
| 7 | [07_上下文工程.md](07_上下文工程.md) | 输入上下文、运行时上下文、卸载、摘要、隔离 | `05_advanced/01_context_engineering.py` |
| 8 | [08_子智能体与任务规划.md](08_子智能体与任务规划.md) | `task` 工具、同步/异步子智能体、`write_todos` | `05_advanced/05_multi_agent.py` |
| 9 | [09_人工介入与流式输出.md](09_人工介入与流式输出.md) | `interrupt_on`、四种决策、子图流式、评分量表 | `05_advanced/02_human_in_the_loop.py` |
| 10 | [10_中间件容错与生产.md](10_中间件容错与生产.md) | 中间件栈、重试/回退/限流、上线作用域 | `03_capabilities/05_middleware.py` |
| 11 | [11_练习与检查清单.md](11_练习与检查清单.md) | 综合练习、审查清单 | — |

每一课的结构相同：本课目标 → 讲解 → 和本仓库的对照 → 小结 → 小练习。

## 前置知识

开始前建议已经掌握：

- Python 3.11+，能安装包、配置 `.env`。
- LangChain 基础：模型、消息、`@tool`、`create_agent`、短期记忆 `thread_id`。见 `langchain_project/01_basics` 到 `03_capabilities`。
- Agent Skill：`SKILL.md` 的 `name` / `description`、渐进式加载。见 `agent_skill_tutorial`。
- 了解 LangGraph 的 checkpointer、interrupt 即可，不必先会手写复杂图。见 `langchain_project/06_langgraph`。

本机当前模型配置是父目录 `.env` 里的 DeepSeek（`LLM_MODEL` / `LLM_API_KEY` / `LLM_API_BASE`）。Deep Agents 要求模型支持 **tool calling**。官方示例多用 `provider:model` 字符串；本仓库继续用已初始化的 `ChatDeepSeek` 实例即可，见第 2、3 课。

安装：

```powershell
python -m pip install deepagents
```

本机目前还没有安装 `deepagents`。学到第 2 课再装即可。

## 知识点与文件对照表

### 一、入门与定位

| 知识点 | 讲解文件 | 官方文档 |
| --- | --- | --- |
| Deep Agents 是 agent harness | 01 | [overview](https://docs.langchain.com/oss/python/deepagents/overview) |
| LangChain / LangGraph / Deep Agents 分工 | 01 | [products](https://docs.langchain.com/oss/python/concepts/products) |
| SDK 自托管 vs LangSmith Managed Agents | 01、10 | overview、[going to production](https://docs.langchain.com/oss/python/deepagents/going-to-production) |
| 安装、模型必须支持 tool calling | 02 | [quickstart](https://docs.langchain.com/oss/python/deepagents/quickstart) |
| `create_deep_agent` + `invoke` 的 messages | 02 | quickstart |
| 模型字符串、模型实例、运行时换模型 | 03 | [models](https://docs.langchain.com/oss/python/deepagents/models) |
| `create_deep_agent` 主要参数 | 03 | [customization](https://docs.langchain.com/oss/python/deepagents/customization) |
| `response_format` 结构化输出 | 03 | customization |

### 二、执行环境

| 知识点 | 讲解文件 | 官方文档 |
| --- | --- | --- |
| 自定义工具、LangChain 工具、MCP | 04 | [tools](https://docs.langchain.com/oss/python/deepagents/tools) |
| 内置工具：`ls` / `read_file` / `write_file` / `edit_file` / `delete` / `glob` / `grep` / `execute` / `task` | 04 | overview、tools |
| 多模态文件读取 | 04 | [multimodal](https://docs.langchain.com/oss/python/deepagents/multimodal) |
| Backend：State / Filesystem / Store / Composite / Sandbox | 05 | [backends](https://docs.langchain.com/oss/python/deepagents/backends) |
| 路径权限：`allow` / `deny` / `interrupt`，先匹配先生效 | 05 | [permissions](https://docs.langchain.com/oss/python/deepagents/permissions) |
| 沙箱里的 `execute`；`LocalShellBackend` 只适合受控开发 | 05 | [sandboxes](https://docs.langchain.com/oss/python/deepagents/sandboxes) |
| 解释器：QuickJS 里编排工具，中间结果不进上下文 | 05 | [interpreters](https://docs.langchain.com/oss/python/deepagents/interpreters) |

### 三、上下文管理

| 知识点 | 讲解文件 | 官方文档 |
| --- | --- | --- |
| Skills 三层加载；主智能体与子智能体的 skill 隔离 | 06 | [skills](https://docs.langchain.com/oss/python/deepagents/skills) |
| Memory：`AGENTS.md` 启动时加载，可用 `edit_file` 更新 | 06 | [memory](https://docs.langchain.com/oss/python/deepagents/memory) |
| 智能体级记忆 vs 用户级记忆 | 06 | memory |
| 输入上下文：系统提示词 + memory + skills + 工具说明 | 07 | [context engineering](https://docs.langchain.com/oss/python/deepagents/context-engineering) |
| 运行时 `context` / `context_schema` | 07、10 | context engineering |
| 大结果卸载到文件；接近窗口上限时自动摘要 | 07 | context engineering |
| 检索 / RAG：2-Step、Agentic、Hybrid | 07 | [retrieval](https://docs.langchain.com/oss/python/deepagents/retrieval) |
| Harness profile / Provider profile | 03、10 | [profiles](https://docs.langchain.com/oss/python/deepagents/profiles) |

### 四、委派与控制

| 知识点 | 讲解文件 | 官方文档 |
| --- | --- | --- |
| 默认同步 `general-purpose` 子智能体；`task` 工具 | 08 | [subagents](https://docs.langchain.com/oss/python/deepagents/subagents) |
| 自定义 `SubAgent` / `CompiledSubAgent` | 08 | subagents |
| `isolated` 与 `fork` 两种上下文模式 | 08 | subagents |
| 异步子智能体：启动、查询、更新、取消 | 08 | [async subagents](https://docs.langchain.com/oss/python/deepagents/async-subagents) |
| 任务规划：`TodoListMiddleware` + `write_todos`（v0.7 起需显式开启） | 08 | overview |
| 人工介入：`interrupt_on`，approve / edit / reject / respond | 09 | [human-in-the-loop](https://docs.langchain.com/oss/python/deepagents/human-in-the-loop) |
| 流式：`stream_mode`、`subgraphs=True`、命名空间 | 09 | [streaming](https://docs.langchain.com/oss/python/deepagents/streaming) |
| 评分量表：`RubricMiddleware` 按标准迭代 | 09 | [rubric](https://docs.langchain.com/oss/python/deepagents/rubric) |

### 五、工程化与上线

| 知识点 | 讲解文件 | 官方文档 |
| --- | --- | --- |
| 默认中间件栈及插入位置 | 10 | customization |
| 重试、工具错误回传、模型回退、调用上限 | 10 | [fault tolerance](https://docs.langchain.com/oss/python/deepagents/fault-tolerance) |
| 生产调用：`thread_id` + `context` | 10 | going to production |
| Thread / User / Assistant 三种作用域 | 10 | going to production |
| LangSmith 追踪、前端、ACP / AG-UI | 10 | [frontend](https://docs.langchain.com/oss/python/deepagents/frontend/overview) |
| 综合练习与审查清单 | 11 | — |

## 目录结构

```
deepagents_tutorial/
├── README.md
├── 01_什么是Deep_Agents.md
├── 02_安装与第一个deep_agent.md
├── 03_模型与核心参数.md
├── 04_工具与执行环境.md
├── 05_后端权限与沙箱.md
├── 06_Skills与Memory.md
├── 07_上下文工程.md
├── 08_子智能体与任务规划.md
├── 09_人工介入与流式输出.md
├── 10_中间件容错与生产.md
└── 11_练习与检查清单.md
```

本教程以知识点讲解为主。动手时把示例保存成 `.py` 再运行；密钥继续放在 `D:\code\Agent\.env`，不要写进代码。

## 和现有目录的关系

- `langchain_project/`：LangChain / LangGraph 基础。Deep Agents 的模型、工具、记忆、HITL、中间件都建立在这些概念上。
- `agent_skill_tutorial/`：Skill 的写法。Deep Agents 的 `skills=` 直接消费同一套 `SKILL.md` 规范。
- 父目录 `.env`：继续提供 DeepSeek 配置，本教程不改动该文件。

## 官方文档入口

- 总览：https://docs.langchain.com/oss/python/deepagents/overview
- 快速开始：https://docs.langchain.com/oss/python/deepagents/quickstart
- 定制：https://docs.langchain.com/oss/python/deepagents/customization
- API：https://reference.langchain.com/python/deepagents
- 文档索引：https://docs.langchain.com/llms.txt
