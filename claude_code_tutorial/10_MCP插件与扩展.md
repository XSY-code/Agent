# 第 10 课：MCP、插件与扩展

## 本课目标

- 知道何时用 CLI、何时用 MCP 把外部系统接进来。
- 说清楚 Plugin 打包了什么、何时值得做成插件。
- 能按需求在 skills、subagents、hooks、MCP、plugins 之间做选择。

## 10.1 内置工具管本机，扩展管外面和流程

第 3 课的内置工具已经能读写项目、跑命令、搜网页。还缺的通常是两类东西：

- **仓库外的系统**：issue、监控、数据库、设计稿、聊天。
- **可重复的团队能力**：一套审查流程、一组 hooks、一个内部工具服务器。

Claude Code 用扩展层补上这些。它们叠在核心循环上面：循环还是收集、行动、验证，只是模型能看见的工具和说明变多了。

## 10.2 先看有没有 CLI

如果外部系统已经有命令行工具，通常先用 CLI。装好 `gh` 并登录后，它可以开 PR、读 review，不必先写 MCP。没见过的 CLI，让它先看 `--help`。

CLI 的好处是：权限路径清楚，输出就是普通命令结果，也不必再维护一个工具服务器。

没有合适 CLI，或者你需要结构化的资源、订阅事件、把外部消息推进会话时，再用 MCP。

## 10.3 MCP

**MCP（Model Context Protocol）是连接 AI 工具和外部数据源的开放协议。** 接上服务器之后，Claude Code 可以直接读 issue、查数据库、看监控，而不用你把内容复制进聊天。

典型用法：

- 按 Jira 工单实现功能并开 PR
- 查 Sentry 里某个功能的报错
- 按设计稿更新模板
- 让 MCP 服务器充当 channel，把 Telegram、Discord、webhook 推进当前会话

接入方式包括远程 HTTP 服务器和本地 stdio 服务器。远程服务优先用 HTTP。项目级配置可放在 `.mcp.json`，也可以用：

```powershell
claude mcp add --transport http notion https://mcp.notion.com/mcp
```

会话里用 `/mcp` 查看已连接的服务器。用不到的服务器应关掉：每个启用的服务器至少会把工具名和说明带进上下文。完整 schema 默认延迟加载，第 4 课已经讲过。

安全上记住三件事：

1. 只连接你信任的服务器。能拉取外部内容的服务器会带来 **prompt injection** 风险：外部文本里可能夹带“忽略先前指令”之类的内容。
2. 本地 MCP 服务器跑在 Bash 沙箱之外，权限和你本人一样。
3. 第一次把文件传到多数连接器时，即使在宽松权限模式下也可能仍要你确认。

MCP 还可以暴露 resources，用 `@server:resource` 引进对话。细节见 [MCP 文档](https://docs.anthropic.com/en/docs/claude-code/mcp)。协议本身的 Host / Client / Server、三大原语和动手实验，见仓库里的 `mcp_tutorial/`。

## 10.4 Plugin

**Plugin 是一个目录，里面可以同时放 skills、agents、hooks、MCP 服务器等组件，由 Claude Code 作为一个单元安装和加载。** 多数插件来自 marketplace。marketplace 是一份目录，列出插件和获取地址，安装时按名称拉取。

单独的 skill、子智能体、hook、MCP 都可以不用插件。做成 plugin 的时机是：

- 要一次装齐一套能力
- 要给团队或社区复用
- 要版本化发布和更新

启用后的插件对**每个会话**都生效，不只在你用到它的那一次：

- 其中可被自动调用的 skill、agent、command，name + description 每轮都占上下文。
- 它声明的 MCP 服务器会跟着会话运行，hooks 会在对应事件上触发。
- 插件以你的用户权限运行代码。安装前按依赖来审查。

安装前可以在 `/plugin` 里看官方市场给出的 context cost。装上之后如果最近没用，就关掉。关掉和卸载不同：关掉后不再进入会话，需要时还能再打开。

安装范围也分层：用户范围对本机所有项目生效；项目范围写进可提交的 `.claude/settings.json`；本地范围只对你在当前仓库生效。云端会话不会自动加载你本机的全部插件设置。

## 10.5 扩展怎么选

官方扩展可以按问题来选：

| 你遇到的问题 | 优先用 |
| --- | --- |
| 每次都要重复的项目事实 | `CLAUDE.md` |
| 某类任务的步骤和清单 | Skill |
| 一类工作需要独立窗口和工具限制 | Subagent |
| 某步必须每次都发生，或必须拦住 | Hook 或 deny |
| 外部系统有 CLI | 先用 CLI |
| 外部系统需要结构化工具或事件 | MCP |
| 要把上面几样打成可安装的一套 | Plugin |

同一需求不要同时用三种方式重复表达。例如发版步骤放进 skill，并禁止模型自行调用；发版前必须跑的检查再加一条 hook。`CLAUDE.md` 里只留一句“发版走 `/release`”。

## 10.6 和本仓库的对照

- `langchain_project/05_advanced/04_mcp_optional.py`：MCP 作为可选工具源。Claude Code 把 MCP 做成了产品级扩展。
- `agent_skill_tutorial`：单个 skill 怎么写。Plugin 解决的是打包和分发。
- 第 6、7、9 课分别讲了 skill、子智能体、hook。本课把它们放回同一张扩展地图。

## 小结

- 有 CLI 先用 CLI；没有再接 MCP。
- MCP 扩大工具面，也带来信任和注入风险；用不到的服务器应关掉。
- Plugin 用来打包和分发；启用后会占用上下文，并继承你的用户权限。

## 小练习

1. 下面各该用哪一种扩展：每次提交前跑 lint；按内部工单系统的字段读任务；把审查 skill、只读审查子智能体、lint hook 一起发给同事。
2. 为什么接上一个会抓取网页的 MCP 服务器后，要把它返回的文本当成不可信输入？
3. 打开 [plugins overview](https://docs.anthropic.com/en/docs/claude-code/plugins)，列出一个 plugin 可以包含的 4 类组件。
4. 如果已经安装 Claude Code：运行 `/mcp` 和 `/plugin`，看当前启用了什么，以及它们是否值得留在每个会话里。

下一课：[11_会话配置与Agent_SDK.md](11_会话配置与Agent_SDK.md)
