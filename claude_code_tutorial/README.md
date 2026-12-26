# 学习 Claude Code 教程

本教程整理学习 **Claude Code** 需要掌握的设计思想。Claude Code 是 Anthropic 的编码智能体外壳（agentic harness）：模型负责推理，工具负责行动，外壳负责给模型工具、管理上下文、执行权限。

内容对照当前官方文档（[Claude Code overview](https://docs.anthropic.com/en/docs/claude-code/overview)、[How Claude Code works](https://docs.anthropic.com/en/docs/claude-code/how-claude-code-works)）。讲解用中文。本仓库已有的 LangChain 课时在 `langchain_project/`，Agent Skill 教程在 `agent_skill_tutorial/`，Deep Agents 教程在 `deepagents_tutorial/`。学 Claude Code 前建议先掌握工具循环和 Skill 的渐进式加载。

## 学习目标

学完后你应该能够：

1. 说清楚 Claude Code 的三层结构：模型、工具、外壳，以及 agentic loop 的三个阶段。
2. 分清内置工具、权限、沙箱各自管什么，以及权限规则为什么由外壳执行。
3. 说明上下文窗口里有什么、为什么要按需加载，以及压缩之后哪些内容会回来。
4. 把事实写进 `CLAUDE.md`，把流程写进 Skills，把绝不能破的规则写成 hook 或 deny。
5. 用子智能体隔离大段搜索，用 worktree 并行改代码。
6. 用 MCP 接外部系统，用 Plugin 打包扩展，并知道 Agent SDK 和 CLI 共用同一套引擎。

## 建议学习顺序

| 顺序 | 文件 | 内容 | 建议先复习 |
| --- | --- | --- | --- |
| 0 | [README.md](README.md) | 教程索引（本文件） | — |
| 1 | [01_什么是Claude_Code.md](01_什么是Claude_Code.md) | harness 定位、三层结构、和本仓库其他教程的关系 | `langchain_project` 入门 |
| 2 | [02_安装与第一次会话.md](02_安装与第一次会话.md) | 安装、登录、第一次提问、常用命令 | — |
| 3 | [03_核心循环与工具.md](03_核心循环与工具.md) | 收集 / 行动 / 验证、内置工具分类、给它一个可运行的检查 | `02_core/03_tools.py` |
| 4 | [04_上下文窗口.md](04_上下文窗口.md) | 启动加载、按需加载、压缩、`/context` | `05_advanced/01_context_engineering.py` |
| 5 | [05_记忆CLAUDE.md与规则.md](05_记忆CLAUDE.md与规则.md) | `CLAUDE.md` 分层、auto memory、`.claude/rules/` | `deepagents_tutorial` 第 6 课 |
| 6 | [06_Skills.md](06_Skills.md) | 渐进式加载、和记忆的分工、动态注入 | `agent_skill_tutorial` |
| 7 | [07_子智能体与并行.md](07_子智能体与并行.md) | 内置 / 自定义子智能体、worktree、后台会话 | `deepagents_tutorial` 第 8 课 |
| 8 | [08_权限与沙箱.md](08_权限与沙箱.md) | 权限模式、allow/ask/deny、Bash 沙箱、checkpoints | `deepagents_tutorial` 第 5 课 |
| 9 | [09_Hooks与确定性规则.md](09_Hooks与确定性规则.md) | 非确定 vs 确定、生命周期、Stop hook | `03_capabilities/05_middleware.py` |
| 10 | [10_MCP插件与扩展.md](10_MCP插件与扩展.md) | MCP、Plugin、marketplace、扩展怎么选 | `05_advanced/04_mcp_optional.py` |
| 11 | [11_会话配置与Agent_SDK.md](11_会话配置与Agent_SDK.md) | 会话、settings 作用域、CLI 管道、Agent SDK | — |
| 12 | [12_练习与检查清单.md](12_练习与检查清单.md) | 综合练习、审查清单 | — |

每一课的结构相同：本课目标 → 讲解 → 和本仓库的对照 → 小结 → 小练习。

## 前置知识

开始前建议已经掌握：

- 智能体的工具循环：模型看消息 → 决定是否调用工具 → 把结果写回 → 再循环。见 `langchain_project/02_core`。
- Agent Skill：`SKILL.md` 的 `name` / `description`、渐进式加载。见 `agent_skill_tutorial`。
- 了解 Deep Agents 的 harness 概念即可，便于对照。见 `deepagents_tutorial/01_什么是Deep_Agents.md`。

本机当前**还没有安装** Claude Code。第 1、3–12 课可以先读设计思想；动手从第 2 课安装开始。Claude Code 默认使用 Claude 账号或 Anthropic API，和本仓库 `.env` 里的 DeepSeek 配置是两套入口。

Windows 安装（PowerShell）：

```powershell
irm https://claude.ai/install.ps1 | iex
```

装好后新开一个终端，运行 `claude --version`。原生 Windows 建议同时安装 Git for Windows，这样 Claude Code 能使用 Bash 工具；否则会改用 PowerShell 工具。

## 知识点与文件对照表

### 一、入门与定位

| 知识点 | 讲解文件 | 官方文档 |
| --- | --- | --- |
| Claude Code 是 agentic harness | 01 | [overview](https://docs.anthropic.com/en/docs/claude-code/overview) |
| 模型推理、工具行动、外壳管理上下文 | 01、03 | [how it works](https://docs.anthropic.com/en/docs/claude-code/how-claude-code-works) |
| 安装、登录、第一次会话 | 02 | [quickstart](https://docs.anthropic.com/en/docs/claude-code/quickstart) |
| 多种界面共用同一引擎 | 01、11 | overview |

### 二、循环、工具与上下文

| 知识点 | 讲解文件 | 官方文档 |
| --- | --- | --- |
| 收集上下文 → 行动 → 验证 | 03 | how it works |
| 内置工具分类与工具名 | 03 | [tools reference](https://docs.anthropic.com/en/docs/claude-code/tools-reference) |
| 给智能体一个 pass/fail 检查 | 03、09 | [best practices](https://docs.anthropic.com/en/docs/claude-code/best-practices) |
| 上下文窗口里有什么 | 04 | [context window](https://docs.anthropic.com/en/docs/claude-code/context-window) |
| 自动压缩、`/compact`、`/clear` | 04 | how it works、context window |
| MCP 工具延迟加载 | 04、10 | how it works、[MCP](https://docs.anthropic.com/en/docs/claude-code/mcp) |

### 三、记忆与扩展

| 知识点 | 讲解文件 | 官方文档 |
| --- | --- | --- |
| `CLAUDE.md` / `AGENTS.md`、auto memory | 05 | [memory](https://docs.anthropic.com/en/docs/claude-code/memory) |
| 子目录记忆按需加载、`.claude/rules/` | 05 | memory |
| Skills 渐进式加载、`disable-model-invocation` | 06 | [skills](https://docs.anthropic.com/en/docs/claude-code/skills) |
| 子智能体隔离上下文 | 07 | [subagents](https://docs.anthropic.com/en/docs/claude-code/sub-agents) |
| worktree、后台会话、agent teams | 07 | [common workflows](https://docs.anthropic.com/en/docs/claude-code/common-workflows) |
| MCP 接外部系统 | 10 | MCP |
| Plugin 打包 skills / agents / hooks / MCP | 10 | [plugins](https://docs.anthropic.com/en/docs/claude-code/plugins) |

### 四、控制与工程化

| 知识点 | 讲解文件 | 官方文档 |
| --- | --- | --- |
| 权限模式、deny → ask → allow | 08 | [permissions](https://docs.anthropic.com/en/docs/claude-code/permissions)、[permission modes](https://docs.anthropic.com/en/docs/claude-code/permission-modes) |
| Bash 沙箱、checkpoints | 08 | [sandboxing](https://docs.anthropic.com/en/docs/claude-code/sandboxing) |
| 非确定指令 vs 确定配置 | 09 | best practices |
| Hooks 生命周期 | 09 | [hooks guide](https://docs.anthropic.com/en/docs/claude-code/hooks-guide)、[hooks reference](https://docs.anthropic.com/en/docs/claude-code/hooks) |
| 会话 resume / fork、settings 作用域 | 11 | [settings](https://docs.anthropic.com/en/docs/claude-code/settings) |
| `claude -p`、Agent SDK | 11 | [Agent SDK](https://docs.anthropic.com/en/docs/agent-sdk/overview) |
| 综合练习与审查清单 | 12 | — |

## 目录结构

```
claude_code_tutorial/
├── README.md
├── 01_什么是Claude_Code.md
├── 02_安装与第一次会话.md
├── 03_核心循环与工具.md
├── 04_上下文窗口.md
├── 05_记忆CLAUDE.md与规则.md
├── 06_Skills.md
├── 07_子智能体与并行.md
├── 08_权限与沙箱.md
├── 09_Hooks与确定性规则.md
├── 10_MCP插件与扩展.md
├── 11_会话配置与Agent_SDK.md
├── 12_练习与检查清单.md
└── examples/
    ├── CLAUDE.md
    └── .claude/
        ├── settings.json
        ├── rules/python.md
        ├── skills/lesson-notes/SKILL.md
        └── agents/code-reviewer.md
```

`examples/` 是一份最小项目配置，学到第 5–9 课时可以对照阅读，也可以复制到练习目录里试用。

## 和现有目录的关系

- `langchain_project/`：工具循环、消息、中间件。Claude Code 的内核仍是这条循环。
- `agent_skill_tutorial/`：Skill 写法。Claude Code 的 `.claude/skills/` 消费同一套 `SKILL.md` 规范。
- `deepagents_tutorial/`：另一套长任务 harness。对照着看，能比较成品编码外壳和可组装的 Python harness。
- `graphrag_tutorial/`：检索实验，和本教程的编码智能体外壳相互独立。
- `mcp_tutorial/`：MCP 协议本身。本教程第 10 课讲的是 Claude Code 如何消费 MCP。

## 官方文档入口

- 总览：https://docs.anthropic.com/en/docs/claude-code/overview
- 工作原理：https://docs.anthropic.com/en/docs/claude-code/how-claude-code-works
- 最佳实践：https://docs.anthropic.com/en/docs/claude-code/best-practices
- 快速开始：https://docs.anthropic.com/en/docs/claude-code/quickstart
- Agent SDK：https://docs.anthropic.com/en/docs/agent-sdk/overview
