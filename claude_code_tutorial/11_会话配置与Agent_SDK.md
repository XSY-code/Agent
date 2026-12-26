# 第 11 课：会话、配置与 Agent SDK

## 本课目标

- 说清楚会话如何保存、恢复和分叉。
- 分清 settings 的用户、项目、本地、托管四层作用域。
- 知道 CLI 非交互模式和 Agent SDK 与交互式 Claude Code 共用哪一套能力。

## 11.1 会话

Claude Code 会把对话保存在本地。每条消息、每次工具调用和结果都会写入 `~/.claude/projects/` 下的 JSONL 文件，因此可以回退、恢复和分叉。它还会给编辑过的文件打 checkpoint，第 8 课已经讲过。

几个基本事实：

- **新会话是新窗口。** 不自动带上一次的聊天。跨会话知识靠 `CLAUDE.md` 和 auto memory。
- **会话绑在目录上。** `/resume` 默认列出当前 worktree 的会话。
- **换分支后，它看见的是新分支的文件，对话历史还在。** 所以并行改两个分支时用 worktree，让每个会话对着自己的目录。

恢复和分叉：

| 操作 | 效果 |
| --- | --- |
| `claude --continue` 或 `/resume` 最近一次 | 用同一个会话 ID 接着写 |
| `claude --resume` | 从列表里选一次会话 |
| `--fork-session` 或 `/branch` | 把历史复制到新会话 ID，原来的保持不变 |

同一会话如果在两个终端同时打开，以官方会话管理文档的说明为准，学习阶段避免这样用。

## 11.2 Settings 的作用域

Settings 是改变 Claude Code 行为的 JSON 配置：默认模型、哪些动作不用问、哪些文件不能读、hooks、插件等。权限规则是 settings 的一部分，第 8 课已经单独讲过。

本机交互入口（终端、VS Code、JetBrains、桌面应用的本地会话）读取同一批文件：

| 范围 | 文件 | 影响谁 | 适合放 |
| --- | --- | --- | --- |
| 用户 | `~/.claude/settings.json` | 你在这台机器上的所有项目 | 主题、默认模型、个人权限规则 |
| 项目共享 | `.claude/settings.json` | 在该目录工作的每个人；提交后给全组 | 团队权限、hooks、插件 |
| 项目本地 | `.claude/settings.local.json` | 只影响你在当前项目 | 个人覆盖；“don't ask again” 也常写到这里 |
| 托管 | `managed-settings.json` 等 | 组织部署到的所有人 | 安全策略、合规要求 |

Windows 上 `~/.claude` 就是 `%USERPROFILE%\.claude`。若设置了 `CLAUDE_CONFIG_DIR`，设置、会话历史和插件会改存到那个目录。

另外还有一份 `~/.claude.json`，由 Claude Code 自己维护，里面有账号信息、MCP 配置、每个项目的信任决定等。一般不用手改。

分层原则：

- 个人偏好放用户或 local。
- 团队规范、hooks、共享权限放可提交的项目 settings。
- 组织底线放托管设置。托管设置通常不能被个人文件推翻。

云端会话跑在另一台机器上，只读取其中一部分配置。本地装的插件、本地 settings，不会自动等于云端会话的环境。

用 `/status` 可以看当前设置来源。组织若下发了托管策略，`Setting sources` 会显示出来。

## 11.3 配置和记忆不要放错层

容易混的几类文件：

| 文件 | 性质 | 模型怎么对待 |
| --- | --- | --- |
| `CLAUDE.md` | 给模型看的说明 | 当作上下文阅读 |
| `.claude/settings.json` | 给外壳看的配置 | 由 Claude Code 执行 |
| `.claude/skills/` | 按需加载的流程 | 相关时再读 |
| `.mcp.json` | MCP 服务器列表 | 外壳负责连接 |

“提交前跑测试”如果只写在 `CLAUDE.md`，属于希望模型记得。同一句话如果做成 `Stop` hook 写进 settings，就变成外壳每次都检查。第 9 课的两类指令，在文件层面就是这样分开的。

## 11.4 Unix 风格的 CLI

Claude Code 可以组合进现有命令行：

```powershell
Get-Content app.log -Tail 200 | claude -p "如果看到异常就总结出来"
```

```powershell
git diff main --name-only | claude -p "审查这些改动里的正确性问题"
```

`claude -p` 跑完一轮就退出，适合 CI、预提交检查、批量处理。非交互场景通常还要显式给出权限模式和允许的工具，例如 CI 里用 `dontAsk`，只放行测试命令和读取。具体标志以官方 CLI 文档为准。

定时任务是另一层：云端计划任务、桌面端计划任务、会话内的 `/loop`。无人值守的提示要把成功标准和结果送到哪里写清楚，因为它中途不能靠追问你来补条件。

## 11.5 Agent SDK

**Agent SDK 把 Claude Code 的工具、循环和上下文管理做成库**，可在 Python 和 TypeScript 里调用。你在自己的进程里跑同一套能力：内置工具、hooks、子智能体、MCP、权限、会话、skills、plugins。

几条产品线的分工：

| 你想做的事 | 用什么 |
| --- | --- |
| 在终端里交互开发 | Claude Code CLI |
| 把同一套编码智能体嵌进自己的 Python / TypeScript 应用 | Agent SDK |
| 自己写工具循环，直接调 Claude API | Client SDK |
| 让托管服务替你跑循环和沙箱 | Managed Agents |

其他语言也可以把 CLI 当子进程，用 `-p` 加 JSON 输出驱动。

学习本仓库时可以这样对照：

- LangChain `create_agent`：你自己组装最小循环。
- Deep Agents：Python 里的长任务 harness。
- Agent SDK：把 Claude Code 这套成品外壳嵌进你的程序。

用 Agent SDK 做对外产品时，要遵守官方品牌和授权条款，不能把产品包装成 Claude Code 本身。细节见 [Agent SDK overview](https://docs.anthropic.com/en/docs/agent-sdk/overview)。

## 11.6 和本仓库的对照

- `langchain_project/06_langgraph/05_persistence.py`：用 checkpointer 恢复对话。Claude Code 把会话存成 JSONL，用 `--continue` / `--resume` 恢复。
- Deep Agents 第 10 课的 thread / user / assistant 作用域，对应这里 settings 的用户 / 项目 / 本地 / 托管分层。名字不同，都是在回答“这份配置影响谁”。
- 第 1 课说多种界面共用同一引擎。本课补上：CLI 脚本和 Agent SDK 也走这套引擎。

## 小结

- 会话可恢复、可分叉；新会话仍是空窗口，知识靠记忆文件续上。
- Settings 按用户、项目、本地、托管分层；给模型看的说明和给外壳看的配置要分开。
- `claude -p` 适合脚本；Agent SDK 适合把同一套能力嵌进自己的应用。

## 小练习

1. 为什么换一件无关任务时，`/clear` 通常比在旧会话里继续问更好？旧会话去哪找回？
2. 团队共享的 hook 应写进哪个 settings 文件？你个人的主题设置呢？
3. 判断该用 CLI 交互、`claude -p`，还是 Agent SDK：每天在仓库里改代码；CI 里审查 diff；在自己的内部平台里提供编码助手。
4. 如果已经安装 Claude Code：运行 `/status`，看 Setting sources；再试一次 `claude -p "用一句话说明这个目录是做什么的"`。

下一课：[12_练习与检查清单.md](12_练习与检查清单.md)
