# 学习 MCP 教程

本教程整理学习 **MCP（Model Context Protocol）** 需要掌握的知识点。MCP 是连接 AI 应用和外部数据源、工具的开放协议：Host 负责连接和权限，Server 负责暴露 tools、resources、prompts。

内容对照当前官方规范 [MCP Specification 2025-11-25](https://modelcontextprotocol.io/specification/2025-11-25)。讲解用中文。配套实验只用 Python 标准库，离线即可运行。语料继续使用虚构公司「星河科技」，方便和 `graphrag_tutorial/`、`lightrag_tutorial/` 对照。

## 学习目标

学完后你应该能够：

1. 说清楚 MCP 解决什么问题，以及 Host、Client、Server 各自负责什么。
2. 按生命周期完成一次握手：`initialize` → `notifications/initialized` → 运行 → 关闭。
3. 分清 Tools、Resources、Prompts 分别给谁用，以及 `list` / `call` / `read` / `get` 怎么配合。
4. 说明 stdio 和 Streamable HTTP 各自适用的场景，以及 stdio 服务器为什么不能往 stdout 打日志。
5. 读懂并改一个最小 stdio 服务器，用本教程客户端完成发现、调用和读资源。
6. 把 MCP 接到 Claude Code、LangChain 或 Deep Agents 时，知道配置入口和工具如何进入模型。
7. 识别信任边界：外部返回内容、本地服务器权限、远程 OAuth，以及协议错误和工具执行错误的差别。

## 建议学习顺序

| 顺序 | 文件 | 内容 | 配套动手 |
| --- | --- | --- | --- |
| 0 | [README.md](README.md) | 教程索引（本文件） | 先跑一次 `python scripts/run_all.py` |
| 1 | [01_什么是MCP.md](01_什么是MCP.md) | 协议定位、三角色、和工具 / Skill / CLI 的分工 | 浏览 `data/docs/` |
| 2 | [02_架构与生命周期.md](02_架构与生命周期.md) | 两层结构、JSON-RPC、能力协商、握手 | `python scripts/01_handshake.py --echo` |
| 3 | [03_三大原语.md](03_三大原语.md) | Tools、Resources、Prompts | 实验 2、3、4 |
| 4 | [04_传输层.md](04_传输层.md) | stdio、Streamable HTTP、会话与版本头 | 对照 `examples/xinghe_server.py` |
| 5 | [05_最小服务器与客户端.md](05_最小服务器与客户端.md) | 教学服务器、客户端、两类错误 | 实验 5，阅读 `common/` |
| 6 | [06_Host如何消费MCP.md](06_Host如何消费MCP.md) | Claude Code、LangChain、Deep Agents、官方 SDK | 看 `.mcp.json` 示例 |
| 7 | [07_安全与鉴权.md](07_安全与鉴权.md) | 同意、注入、权限、OAuth | 审查示例配置 |
| 8 | [08_客户端能力与进阶.md](08_客户端能力与进阶.md) | Sampling、Roots、Elicitation、通知、工具设计 | 对照 `examples/bad_tools.md` |
| 9 | [09_练习与检查清单.md](09_练习与检查清单.md) | 综合练习、审查清单、参考答案 | 给服务器加一个工具 |

每一课的结构相同：本课目标 → 讲解 → 动手 → 小结 → 小练习。

## 前置知识

开始前建议已经掌握：

- 智能体的工具循环：模型看消息 → 决定是否调用工具 → 把结果写回。见 `langchain_project/02_core/03_tools.py`。
- JSON 对象、函数参数、命令行运行 Python 脚本。
- 若已学过 Skill，会更容易理解 description 为什么决定“什么时候用”。见 `agent_skill_tutorial/`。

本教程的动手实验**不需要**安装 `mcp`、LangChain 或 Claude Code。第 6 课会说明这些产品入口；真正接到 Host 时再按那一课安装。

## 知识点与文件对照表

| 知识点 | 讲解文件 | 示例 / 脚本 | 官方文档 |
| --- | --- | --- | --- |
| MCP 是上下文交换协议 | 01 | — | [specification](https://modelcontextprotocol.io/specification/2025-11-25) |
| Host / Client / Server | 01、02 | — | [architecture](https://modelcontextprotocol.io/specification/2025-11-25/architecture) |
| JSON-RPC 请求、响应、通知 | 02 | `scripts/01_handshake.py --echo` | [lifecycle](https://modelcontextprotocol.io/specification/2025-11-25/basic/lifecycle) |
| 能力协商与协议版本 | 02 | `examples/xinghe_server.py` | lifecycle |
| Tools：`tools/list`、`tools/call` | 03、05 | `scripts/02_list_and_call_tools.py` | [tools](https://modelcontextprotocol.io/specification/2025-11-25/server/tools) |
| Resources：URI、`resources/read` | 03 | `scripts/03_read_resources.py` | [resources](https://modelcontextprotocol.io/specification/2025-11-25/server/resources) |
| Prompts：用户可选模板 | 03 | `scripts/04_get_prompt.py` | [prompts](https://modelcontextprotocol.io/specification/2025-11-25/server/prompts) |
| stdio 与 Streamable HTTP | 04 | `xinghe_server.py` | [transports](https://modelcontextprotocol.io/specification/2025-11-25/basic/transports) |
| 协议错误 vs `isError` | 05、08 | `scripts/05_error_paths.py` | tools |
| Host 接入与延迟加载 | 06 | `examples/mcp.json.example` | [Claude Code MCP](https://docs.anthropic.com/en/docs/claude-code/mcp) |
| 信任、注入、本地权限 | 07 | — | specification 安全原则 |
| HTTP 授权与 OAuth 2.1 | 07 | — | [authorization](https://modelcontextprotocol.io/specification/2025-11-25/basic/authorization) |
| Sampling / Roots / Elicitation | 08 | — | [sampling](https://modelcontextprotocol.io/specification/2025-11-25/client/sampling) |
| 工具 description 与拆分 | 08 | `examples/bad_tools.md` | tools |

## 目录结构

```
mcp_tutorial/
├── README.md
├── 01_什么是MCP.md
├── 02_架构与生命周期.md
├── 03_三大原语.md
├── 04_传输层.md
├── 05_最小服务器与客户端.md
├── 06_Host如何消费MCP.md
├── 07_安全与鉴权.md
├── 08_客户端能力与进阶.md
├── 09_练习与检查清单.md
├── data/docs/                      星河科技内部资料
├── examples/
│   ├── xinghe_server.py            教学用 stdio 服务器
│   ├── mcp.json.example            Host 配置示例
│   └── bad_tools.md                故意写坏的工具定义
├── common/
│   ├── jsonrpc.py                  JSON-RPC 编解码
│   ├── stdio_client.py             最小 stdio 客户端
│   ├── paths.py
│   └── env.py
└── scripts/
    ├── 01_handshake.py
    ├── 02_list_and_call_tools.py
    ├── 03_read_resources.py
    ├── 04_get_prompt.py
    ├── 05_error_paths.py
    └── run_all.py
```

## 如何运行脚本

需要 Python 3.10 或更高版本，不需要安装第三方库。先进入本教程目录：

```powershell
cd D:\code\Agent\mcp_tutorial
```

如果 `python` 命令不可用，把下面命令里的 `python` 换成 `py`。

1. 一次跑完全部实验：

   ```powershell
   python scripts/run_all.py
   ```

2. 看原始握手消息：

   ```powershell
   python scripts/01_handshake.py --echo
   ```

3. 分步运行：

   ```powershell
   python scripts/02_list_and_call_tools.py
   python scripts/03_read_resources.py
   python scripts/04_get_prompt.py
   python scripts/05_error_paths.py
   ```

如果在 PowerShell 里中文输出显示成乱码，先执行 `[Console]::OutputEncoding = [System.Text.Encoding]::UTF8` 再运行。

## 说明

- `examples/xinghe_server.py` 是教学实现，用来看清协议消息。生产环境请改用官方 SDK。
- `examples/bad_tools.md` 是故意写坏的反面示例，不要照着接到真实 Host。
- 本教程服务器只实现了入门所需的方法，没有实现分页、订阅、Sampling。这些放在第 8 课建立印象。

## 和现有目录的关系

- `langchain_project/02_core/03_tools.py`：本地工具循环。MCP 把同样的“发现工具 → 调用工具”换成跨进程协议。
- `langchain_project/05_advanced/04_mcp_optional.py`：把远端 MCP 工具转成 LangChain 工具。
- `agent_skill_tutorial/`：Skill 管“这类任务怎么做”。MCP 管“能连到哪个外部系统”。
- `claude_code_tutorial/10_MCP插件与扩展.md`：成品 Host 里何时用 CLI、何时用 MCP。
- `deepagents_tutorial/04_工具与执行环境.md`：MCP 工具和自定义工具走同一个 `tools=` 入口。

## 官方文档入口

- 规范总览：https://modelcontextprotocol.io/specification/2025-11-25
- 架构：https://modelcontextprotocol.io/docs/2025-11-25/learn/architecture
- 生命周期：https://modelcontextprotocol.io/specification/2025-11-25/basic/lifecycle
- 传输：https://modelcontextprotocol.io/specification/2025-11-25/basic/transports
- 授权：https://modelcontextprotocol.io/specification/2025-11-25/basic/authorization
- 写服务器：https://modelcontextprotocol.io/docs/2025-11-25/develop/build-server
