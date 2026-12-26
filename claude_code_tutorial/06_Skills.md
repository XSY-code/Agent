# 第 6 课：Skills

## 本课目标

- 说清楚 skill 在 Claude Code 里何时加载、如何触发。
- 分清 skill、`CLAUDE.md`、工具三者的分工。
- 能写一个最小的项目 skill，并知道何时禁止模型自行调用。

## 6.1 Skill 解决什么问题

**Skill 是一份按需加载的操作说明。** 你把某类任务的步骤、清单、团队流程写成 `SKILL.md`，Claude 在任务相关时读取它，或由你输入 `/skill-name` 直接调用。

适合写成 skill 的情况：

- 同一段说明你反复往聊天里贴。
- `CLAUDE.md` 里某一节已经长成了操作流程，而不再是一条事实。
- 团队有固定做法，例如审查 PR、写发布说明、按模板整理笔记。

和 `CLAUDE.md` 的差别：

| | `CLAUDE.md` | Skill |
| --- | --- | --- |
| 启动时加载什么 | 全文 | name + description |
| 正文何时进入窗口 | 每个会话 | 被调用或被判定相关时 |
| 适合放 | 每次都要知道的短事实 | 某类任务才需要的步骤和参考资料 |

`CLAUDE.md` 的写作原则对 skill 同样适用：只写它自己不容易稳定知道的内容。更强的模型懂得一般工程方法，但不一定知道你们团队怎么发版、事故手册怎么写。

本仓库的 `agent_skill_tutorial` 已经按 [Agent Skills 规范](https://agentskills.io/specification) 讲过格式、description 和渐进式加载。Claude Code 遵循同一规范，并增加了调用控制、子智能体执行、动态上下文注入等扩展。

## 6.2 最小结构

项目 skill 放在：

```
.claude/skills/<skill-name>/SKILL.md
```

个人 skill 放在 `~/.claude/skills/`，对本机所有项目生效。企业、插件、claude.ai 账号还有其他加载位置，见官方 [skills](https://docs.anthropic.com/en/docs/claude-code/skills)。

`SKILL.md` 仍是 YAML frontmatter 加 Markdown 正文。目录名（或 frontmatter 里的 `name`）会变成命令名。`description` 决定模型会不会在相关任务上自动加载它。description 的写法见 `agent_skill_tutorial/03_写好description.md`：同时写清做什么、什么时候用。

旧的自定义命令目录 `.claude/commands/` 已经并入 skills。原有文件还能用。需要附带脚本时，把命令改成 skill 目录。

本教程示例：[examples/.claude/skills/lesson-notes/SKILL.md](examples/.claude/skills/lesson-notes/SKILL.md)。

## 6.3 渐进式加载

和 Agent Skill 教程一样，分三层：

| 层 | 加载内容 | 时机 |
| --- | --- | --- |
| 1. 元数据 | name 和 description | 会话开始，每个可自动调用的 skill 都会占一点窗口 |
| 2. 正文 | 完整 `SKILL.md` | 任务匹配，或你输入 `/skill-name` |
| 3. 资源 | `scripts/`、`references/`、`assets/` | 正文要求用到时 |

所以可以准备很多 skill，而不把每份正文都塞进每次会话。代价是：每个可自动调用的 skill 的描述仍会常驻。用不到的 skill 应关掉，或设成仅手动调用。

压缩之后，skill 描述会重建；已经调用过的正文会在预算内加回。正文过长会被截断，且保留开头，所以关键步骤写在前面。

## 6.4 手动调用与禁止自动调用

有副作用的流程，例如真正发版、推标签、改生产配置，应加上：

```yaml
disable-model-invocation: true
```

这样模型不能自己启动它，只有你输入 `/release` 才会跑。description 仍可保留，方便你自己识别；若连描述都不想占窗口，用设置里的 `skillOverrides` 关掉自动暴露。

内置命令如 `/help`、`/compact` 执行的是固定逻辑。捆绑 skill 如 `/doctor`、 `/code-review`、`/debug` 则是提示词型：给模型一套详细步骤，再让它用现有工具去完成。`/verify` 会尝试构建并运行应用，用实际运行结果确认改动，而不只看测试是否通过。

## 6.5 动态上下文注入

Claude Code 允许在 skill 里写：

```markdown
!`git diff HEAD`
```

外壳会先执行这条命令，把输出替换进 skill，再交给模型。这样说明是对着**当前工作区**写的，模型不必先猜你改了什么。

注入的命令仍受权限和相关 hook 约束。`PreSkillShellCommand` 可以在这类命令执行前拦截。

## 6.6 和工具、子智能体的关系

- **工具**提供“能做什么”。
- **Skill**提供“这类事应该怎么做”。
- Skill 通过已有的 `Skill` 工具执行，不会因此多出一个新的内置工具名。

Skill 可以限制自己运行时允许的工具，也可以指定在子智能体里执行，让长流程在隔离窗口中跑完。这些是 Claude Code 对开放规范的扩展，跨产品复用 skill 时，先确认对方是否支持这些字段。见 `agent_skill_tutorial/02_SKILL文件格式.md` 里“规范字段与产品特有字段”的区分。

## 6.7 和本仓库的对照

- 先读完 `agent_skill_tutorial` 再写 Claude Code skill，格式要求可以直接复用。
- Deep Agents 第 6 课用 `skills=["./skills/"]` 传入目录。Claude Code 按约定路径自动发现 `.claude/skills/`。
- 第 5 课的记忆每次都在；本课的 skill 用到才展开。

## 小结

- Skill 是按需加载的操作手册，启动时只暴露 name + description。
- 事实放 `CLAUDE.md`，流程放 skill；有副作用的流程禁止模型自行调用。
- Claude Code skill 遵循 Agent Skills 规范，并支持动态注入等扩展。

## 小练习

1. 从 `agent_skill_tutorial/examples/skills/meeting-notes/` 选一个 skill，说明若放到 Claude Code 项目里，应放在哪条路径。
2. 改写 [examples/.claude/skills/lesson-notes/SKILL.md](examples/.claude/skills/lesson-notes/SKILL.md) 的 description，让它同时包含“做什么”和“什么时候用”。
3. 判断：团队发版流程应不应该加 `disable-model-invocation: true`？为什么？
4. 如果已经安装 Claude Code：把示例 skill 复制到一个练习项目的 `.claude/skills/`，分别用自然语言请求和 `/lesson-notes` 调用一次。

下一课：[07_子智能体与并行.md](07_子智能体与并行.md)
