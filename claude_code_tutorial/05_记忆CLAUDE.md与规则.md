# 第 5 课：记忆、CLAUDE.md 与规则

## 本课目标

- 分清 `CLAUDE.md` 和 auto memory 分别由谁写、何时加载。
- 知道记忆文件的作用域和加载顺序。
- 会写一份短的项目 `CLAUDE.md`，并把局部规则放到 `.claude/rules/`。

## 5.1 新会话是空的，知识要另存

每个 Claude Code 会话都从**新的上下文窗口**开始，不会自动带上一次的聊天记录。跨会话能留下来的，主要是两套机制：

| | `CLAUDE.md` / `AGENTS.md` | Auto memory |
| --- | --- | --- |
| 谁写 | 你 | Claude |
| 内容 | 你希望它每次都知道的说明和规则 | 它根据你的纠正和偏好记下的笔记 |
| 范围 | 组织、用户或项目 | 按仓库，worktree 之间共享 |
| 何时加载 | 每个会话 | 开启 auto memory 时，加载 `MEMORY.md` 前 200 行或 25KB |
| 适合放 | 编码规范、工作流、项目架构 | 你的偏好、纠正过的习惯、代码里看不出来的项目背景 |

子智能体也可以有自己的 auto memory。细节见官方 [memory](https://docs.anthropic.com/en/docs/claude-code/memory) 和子智能体配置。

这两类文件都是**上下文**，由模型阅读后自行决定是否遵守。要拦住某个动作，用第 8 课的 deny 规则或第 9 课的 `PreToolUse` hook。

## 5.2 CLAUDE.md 放在哪里

从宽到窄依次加载，内容是**拼接**，后面的文件不会覆盖前面的：

| 范围 | 位置 | 用途 |
| --- | --- | --- |
| 组织托管 | Windows：`C:\Program Files\ClaudeCode\CLAUDE.md` | 公司规范、合规要求 |
| 用户 | `~/.claude/CLAUDE.md` | 你在所有项目里的个人偏好 |
| 项目 | `./CLAUDE.md` 或 `./.claude/CLAUDE.md` | 团队共享的项目说明，应提交到 git |
| 本地 | `./CLAUDE.local.md` | 只属于你的本项目偏好，应加入 `.gitignore` |

如果仓库已经有给其他编码智能体用的 `AGENTS.md`，Claude Code 可以读它来代替 `CLAUDE.md`。你后来又加了 `CLAUDE.md` 时，以官方 memory 文档里的加载规则为准；需要两份都生效，可以把 `AGENTS.md` 用 `@AGENTS.md` 引进 `CLAUDE.md`。

启动时会加载**当前目录及其上级目录**里的 `CLAUDE.md`。从高到低拼接，离启动目录越近的越后读。同一层里，`CLAUDE.local.md` 接在 `CLAUDE.md` 后面。

**子目录里的 `CLAUDE.md` 启动时不加载。** 等 Claude 读、写或编辑该子目录中的其他文件时，才加载那一份。大仓库靠这个避免把所有团队的说明一次性塞进窗口。

`CLAUDE.md` 可以用 `@path/to/file` 引入其他文件。引入的文件会一起进入上下文，所以拆文件方便维护，但**不会减少 token**。Windows 路径用正斜杠。

可以用 `/init` 让它根据仓库生成一份起步 `CLAUDE.md`。生成之后，主要工作通常是删行：把代码里已经能看出来的内容拿掉。

## 5.3 什么值得写进去

官方建议：只写它**读代码读不出来**、或者每个会话都要重新挖一遍的东西。

写之前问两句：

1. 它读代码能不能找到？
2. 它实际上会不会去找？

两句都是“会”，就先别写。

适合写进 `CLAUDE.md` 的：

- 安装、测试、typecheck、lint 的准确命令
- 代码会误导人的地方，例如旧模式到处都是、但新代码不能再抄
- 会议里定过、但不在仓库里的决定
- 你已经纠正过两次的事

不适合写进去的：

- 目录结构、测试框架名称这类读仓库就能知道的事实
- 多步骤发布流程：放到 skill
- 只对某一类文件生效的规则：放到带 `paths:` 的 `.claude/rules/`

写法要具体到能检查：

- 写“使用 2 空格缩进”，少写“把代码格式化好”
- 写“提交前运行 `npm test`”，少写“改完要测试”
- 写“API handler 放在 `src/api/handlers/`”，少写“保持文件整齐”

单份文件尽量控制在约 200 行以内。文件越长，每条规则分到的注意力越少。两份说明互相矛盾时，模型可能随便挑一条，所以要定期清理过期内容。会话里可以跑 `/doctor prompt-audit` 帮你找冲突和失效引用。

本教程的示例见 [examples/CLAUDE.md](examples/CLAUDE.md)。

## 5.4 用 `.claude/rules/` 拆规则

项目变大后，可以把说明拆成多个 markdown，放在 `.claude/rules/`：

```
your-project/
├── CLAUDE.md
└── .claude/
    └── rules/
        ├── testing.md
        └── api.md
```

不带 `paths:` 的规则，启动时和 `.claude/CLAUDE.md` 一起加载。带 `paths:` 的规则，只在 Claude 用 `Read` / `Write` / `Edit` 碰到匹配文件时加载：

```markdown
---
paths:
  - "src/api/**/*.ts"
---

- 用 src/api/schemas/ 里的 schema 做校验
- 每个新接口都要更新 openapi.yaml
```

示例见 [examples/.claude/rules/python.md](examples/.claude/rules/python.md)。

路径规则有一个限制：如果它用 `sed -i` 这类 shell 命令改文件，这条路径规则不会因此加载。必须在 shell 改动时也生效的说明，放到启动就会加载的规则或根 `CLAUDE.md`。

某类任务才需要的长流程，继续用 skill，不要塞进 rules。rules 解决的是“在这个目录 / 这类文件里，每次都要知道的短规则”。

## 5.5 和本仓库的对照

- Deep Agents 第 6 课的 `AGENTS.md`：启动时加载的长期记忆。Claude Code 的 `CLAUDE.md` 是同一类东西，并支持 `AGENTS.md`。
- `agent_skill_tutorial`：流程型知识。本课强调流程不要放进每次都加载的记忆。
- 第 4 课：记忆文件会占启动窗口，所以要短。

## 小结

- 新会话不带上次聊天；跨会话靠 `CLAUDE.md` 和 auto memory。
- 记忆按组织、用户、项目、本地分层拼接；子目录记忆按需加载。
- `CLAUDE.md` 只写读代码得不到的短事实；局部规则用 `.claude/rules/`。

## 小练习

1. 判断下面各该放哪里：`CLAUDE.md`、`CLAUDE.local.md`、skill，还是 hook。
   - 本仓库用 `pytest` 跑测试
   - 你个人希望回复用中文
   - 发版的 8 个步骤
   - 绝对不能读取 `.env`
2. 读 [examples/CLAUDE.md](examples/CLAUDE.md)，指出哪几行属于“读代码不容易稳定得到”的信息。
3. 给自己的一个练习目录写一份不超过 20 行的 `CLAUDE.md`。
4. 打开官方 memory 文档，看子目录 `CLAUDE.md` 的加载例子，用自己的话复述“启动时加载”和“碰到才加载”的差别。

下一课：[06_Skills.md](06_Skills.md)
