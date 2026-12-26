# 第 1 课：什么是 Deep Agents

## 本课目标

- 说清楚 Deep Agents 是什么、解决什么问题。
- 分清 LangChain、LangGraph、Deep Agents 三层各自负责什么。
- 认识 Deep Agents 的四层能力：执行环境、上下文管理、委派、控制。

## 1.1 Deep Agents 是什么

**Deep Agents 是一套面向复杂、多步骤任务的 agent harness（智能体运行外壳）。**

普通智能体的核心仍然是：模型看消息 → 决定是否调用工具 → 把工具结果写回消息 → 再循环，直到给出最终回答。Deep Agents 保留这个循环，并在外面预先装好一组适合长任务的能力：

- 用虚拟文件系统读写、检索、保存中间结果。
- 把过大的工具输出卸载到文件，对话过长时自动摘要。
- 把重活交给子智能体，主智能体只收回一份结果。
- 在敏感工具执行前暂停，等人批准。
- 按需加载 Skills，启动时加载 `AGENTS.md` 记忆。

官方把它定位成：在热门基准上可以和各家前沿模型自带的 harness 竞争，并且常常成本更低。对学习来说，更重要的是理解它**预先装了哪些能力**，以及这些能力分别对应哪些参数。

## 1.2 三层分工

LangChain 生态里有三层，学习时不要混在一起：

| 层 | 代表 | 你得到什么 | 什么时候用 |
| --- | --- | --- | --- |
| 框架 Framework | LangChain 的 `create_agent` | 模型、工具、提示词、中间件这些积木 | 任务清楚、想自己组装最小智能体 |
| 运行时 Runtime | LangGraph | 持久化、流式、人工中断、可恢复执行 | 需要精细控制状态和流程 |
| 外壳 Harness | Deep Agents | 预置文件系统、子智能体、上下文压缩、规划工具 | 任务长、步骤多、中间结果大 |

可以这样记：

1. LangGraph 负责把智能体**跑起来、存下来、中断后续跑**。
2. LangChain 负责提供**模型和工具这些积木**。
3. Deep Agents 在这两层之上，给出一套**开箱即用的长任务智能体**。

`create_deep_agent` 底层仍然会组装 LangChain 的 `create_agent`，并跑在 LangGraph 上。所以前面学过的 messages、`thread_id`、checkpointer、interrupt，在这里都会继续用到。

## 1.3 两种使用方式

同一套 harness 有两条落地路径：

- **Deep Agents SDK**：`pip install deepagents`，在自己的进程或容器里创建智能体。本教程走这条路，方便对照代码学习。
- **LangSmith Managed Agents**：由 LangSmith 托管 harness、Agent Server、沙箱和调度。适合上线，不必自己管基础设施。

先用 SDK 把概念跑通，再看第 10 课的上线要点。

## 1.4 四层核心能力

官方把能力分成四块，后面各课按这个顺序展开：

### 执行环境

智能体在这里采取行动：

- 自定义工具、API、数据库、MCP。
- 虚拟文件系统，背后可以换不同 backend。
- 路径级读写权限。
- 可选的沙箱命令执行，以及进程内 JavaScript 解释器。

### 上下文管理

控制智能体知道什么、能跑多久、跨会话记住什么：

- Skills：按需加载的领域说明。
- Memory：启动时加载的 `AGENTS.md`。
- 摘要和结果卸载：长对话、大工具结果自动压缩。
- Prompt caching：对支持的模型缓存静态提示词前缀。

### 委派

把大问题拆开：

- 任务规划：可选的 `write_todos`，用来维护待办清单。从 `deepagents` v0.7 起需要显式打开。
- 子智能体：内置 `task` 工具，把隔离的子任务交给子智能体。

### 控制

人在运行时介入：

- `interrupt_on`：指定工具调用前暂停。
- 文件系统权限：限制能读、能写哪些路径。

## 1.5 什么时候用 Deep Agents

适合：

- 研究、写报告、改代码、分析数据这类要很多步的任务。
- 工具输出很长，容易把上下文撑满。
- 需要把子任务隔离出去，或需要读写项目文件。
- 需要跨会话记住偏好和项目约定。

更适合继续用 LangChain `create_agent` 的情况：

- 单步问答，或工具很少、流程很短。
- 你想完全自己决定提示词和工具面，不需要文件系统和子智能体。

更适合直接写 LangGraph 的情况：

- 流程里有大量确定步骤，需要自己画节点和边。
- 需要精细控制状态机，而不是让模型自己规划。

## 1.6 和本仓库的对照

- `langchain_project/01_basics` 讲的工具循环，就是 Deep Agents 的内核。
- `langchain_project/05_advanced/05_multi_agent.py` 用图演示了路由和子智能体概念；Deep Agents 把子智能体做成了内置 `task` 工具。
- `agent_skill_tutorial` 讲的 `SKILL.md`，就是 Deep Agents `skills=` 要加载的文件。

## 小结

- Deep Agents 是长任务用的 harness，内核仍是工具调用循环。
- LangChain 提供积木，LangGraph 提供运行时，Deep Agents 提供预置能力。
- 四层能力是：执行环境、上下文管理、委派、控制。
- 本教程用 SDK 学习；上线可以继续自托管，也可以交给 LangSmith Managed Agents。

## 小练习

1. 用自己的话写出 LangChain、LangGraph、Deep Agents 各负责什么。
2. 举一个你自己的任务：它更适合 `create_agent`，还是更适合 Deep Agents？理由写两句。
3. 打开 [overview](https://docs.langchain.com/oss/python/deepagents/overview)，对照本课四层能力，标出你最不熟的一块，作为后面精读的起点。
