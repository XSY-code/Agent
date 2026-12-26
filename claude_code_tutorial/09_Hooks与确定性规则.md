# 第 9 课：Hooks 与确定性规则

## 本课目标

- 分清非确定指令和确定配置分别适合什么。
- 认识 hooks 的生命周期，能读懂一条 `PreToolUse` 或 `Stop` 配置。
- 知道何时该把 `CLAUDE.md` 里的句子改成 hook。

## 9.1 两种指令

你给 Claude Code 的每一条要求，都属于下面两类之一：

1. **非确定**：你写下说明，由模型阅读后决定怎么做。提示词、`CLAUDE.md`、skill 都属于这一类。模型通常会遵守，当前模型也善于理解意图，但它没有义务在每一轮都执行。
2. **确定**：你写下配置，由 Claude Code 外壳执行。hook、deny 规则、托管设置属于这一类。无论模型这一轮记不记得，外壳都会执行。

大多数事情适合交给模型判断。眼前有真实代码时，它往往比你预先写死的规则更能判断这条规范适不适用。确定配置留给那些你不想交给模型临场决定的规则，例如：

- 永远不要改 `src/gen/` 里生成的客户端
- 每新建一个文件后必须跑许可证头脚本

这两句都可以写进 `CLAUDE.md`，多数时候也会被遵守。只要你需要的是“每次都发生”，就改放到 hook 或 deny。

判断口诀：

- 同一条 `CLAUDE.md` 你加了很多强调，它仍反复漏掉：这条该改成 hook。
- 你为纯粹的偏好写了一堆 hook：删掉，让模型自己判断。

## 9.2 Hooks 是什么

**Hook 是在 Claude Code 生命周期固定点上自动运行的处理程序。** 它可以是：

- 一条 shell 命令（最常见）
- 一次 HTTP POST
- 一次 MCP 工具调用
- 一段 prompt，或一个子智能体（由模型做判断）

要强制规则，用 command、http 或 mcp_tool。prompt hook 和 agent hook 仍然是模型在判断，不属于严格的确定执行。对 `PreToolUse` 这类事件，还可以设置失败时阻断，避免扫描器宕机时命令照样放行。

Hooks 写在 settings 的 `hooks` 字段里，用户、项目、本地、托管各层都可以配。插件也可以注册 hooks。配置后用 `/hooks` 查看。

## 9.3 生命周期

事件按节奏分成三类：

- 每个会话：`SessionStart`、`SessionEnd`
- 每一轮：`UserPromptSubmit`、`Stop`、`Interrupt`
- 循环里每一次工具调用：`PreToolUse`、`PostToolUse`

学习阶段先记住这些：

| 事件 | 何时触发 | 常见用途 |
| --- | --- | --- |
| `SessionStart` | 会话开始或恢复 | 注入环境信息 |
| `UserPromptSubmit` | 你提交提示之后、模型处理之前 | 补充上下文、拦截不当输入 |
| `PreToolUse` | 工具执行前 | 拦截危险命令、禁止改某路径 |
| `PermissionRequest` | 需要权限决定时 | 自动批准或拒绝 |
| `PostToolUse` | 工具成功之后 | 格式化刚改过的文件 |
| `PostToolUseFailure` | 工具失败之后 | 记录失败、补充说明 |
| `SubagentStart` / `SubagentStop` | 子智能体开始 / 结束 | 审计委派 |
| `Stop` | 模型准备结束这一轮时 | 检查未通过就把它送回去继续改 |
| `PreCompact` / `PostCompact` | 压缩前后 | 保住或补回关键信息 |
| `SessionEnd` | 会话结束 | 清理、通知 |

完整事件表和输入输出格式见 [Hooks reference](https://docs.anthropic.com/en/docs/claude-code/hooks)。

一条 hook 由三部分组成：事件、matcher、处理程序。matcher 用来缩小范围，例如只匹配 `Bash`，或只匹配 `Edit|Write`。还可以再用 `if` 条件匹配具体命令，例如 `Bash(rm *)`。

## 9.4 三条典型配置

**编辑后格式化。** 模型不必记得“改完要跑 formatter”，因为跑 formatter 的是外壳：

```json
{
  "hooks": {
    "PostToolUse": [
      {
        "matcher": "Edit|Write",
        "hooks": [
          {
            "type": "command",
            "command": "echo formatted"
          }
        ]
      }
    ]
  }
}
```

真实项目里把 `command` 换成你们的 formatter。Windows 上注意 shell 和路径引号，优先把脚本放到 `.claude/hooks/` 再调用。

**结束前强制检查。** `Stop` hook 在模型想结束这一轮时运行你的脚本。退出码 `2` 表示还不能停，脚本打到 stderr 的内容会作为原因交回给模型：

```json
{
  "hooks": {
    "Stop": [
      {
        "hooks": [
          {
            "type": "command",
            "command": "python -m pytest -q 1>&2 || exit 2"
          }
        ]
      }
    ]
  }
}
```

若连续多次被拦住、中间又没有新的工具调用，外壳会停止继续拦截并结束这一轮，避免死循环。上限可用环境变量调整。

**拦截危险命令。** `PreToolUse` 可以在命令执行前直接阻断。具体 JSON 输入、退出码和返回决策的字段，以官方 hooks 文档为准。先在练习目录验证，再放到共享的 `.claude/settings.json`。

本教程示例 settings 见 [examples/.claude/settings.json](examples/.claude/settings.json)。其中的 hook 命令是占位示例，复制到真实项目后要改成你机器上能跑的命令。

## 9.5 和权限、记忆怎么配合

把第 5、8、9 课放在一起记：

| 你想要的效果 | 放哪里 |
| --- | --- |
| 每次都该知道的事实 | `CLAUDE.md` |
| 某类任务的步骤 | Skill |
| 直接禁止某工具或某路径 | deny 规则 |
| 在固定时机自动做一件事 | Hook |
| 组织必须遵守的底线 | 托管设置 |

`PreToolUse` hook 和 deny 都能拦住动作。deny 适合“这个工具 / 这条路径就是不能碰”。hook 适合“先跑你的检查逻辑，再决定放行还是阻断”，以及“做完之后必须再执行某步”。

## 9.6 和本仓库的对照

- `langchain_project/03_capabilities/05_middleware.py`：在模型调用前后插入逻辑。Hooks 是 Claude Code 在会话、回合、工具三个节奏上的同类机制。
- Deep Agents 第 10 课的重试、调用上限：也是外壳侧的确定行为。
- 第 3 课的“给它一个检查”：提示里的检查靠模型自觉；`Stop` hook 把检查变成外壳强制。

## 小结

- 提示词和记忆靠模型遵守；hooks 和 deny 由外壳执行。
- Hooks 挂在会话、回合、工具调用等固定点上。
- 反复漏掉的硬性步骤改成 hook；纯粹偏好不要写成 hook。

## 小练习

1. 把下面各条分到非确定或确定：提示里写“改完跑测试”；`CLAUDE.md` 写测试命令；`Stop` hook 在测试失败时阻止结束；deny 禁止读取 `.env`。
2. 读 [examples/.claude/settings.json](examples/.claude/settings.json)，指出哪一段是权限，哪一段是 hook。
3. 设计一个 `PostToolUse` hook 的用途，说明 matcher 应匹配哪些工具。
4. 如果已经安装 Claude Code：在练习目录配置一条无害的 `Notification` 或 `PostToolUse` hook，用 `/hooks` 确认它已被加载。

下一课：[10_MCP插件与扩展.md](10_MCP插件与扩展.md)
