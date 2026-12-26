# 第 6 课：Skills 与 Memory

## 本课目标

- 分清 Skills 和 Memory 的加载时机、用途和更新方式。
- 会把 skill 目录和 `AGENTS.md` 接到 `create_deep_agent`。
- 理解智能体级记忆和用户级记忆的差别。

## 6.1 两种“给智能体看的说明”

Deep Agents 用文件给智能体补充知识，但加载策略不同：

| | Skills | Memory |
| --- | --- | --- |
| 典型文件 | 每个技能目录里的 `SKILL.md` | `AGENTS.md` |
| 参数 | `skills=["./skills/"]` | `memory=["./AGENTS.md"]` |
| 启动时加载什么 | 每个 skill 的 `name` + `description` | 记忆文件全文 |
| 何时读正文 | 任务匹配该 skill 时 | 每次运行都进入上下文 |
| 适合放什么 | 某类任务的做法、脚本、模板 | 长期有效的偏好、约定、项目规则 |
| 更新 | 通常由开发者维护；也可按权限允许智能体改 | 智能体可用 `edit_file` 更新可写记忆 |

一句话：Memory 是每次都要遵守的长期说明；Skills 是用到才展开的操作手册。

系统提示词仍然由你在 `system_prompt=` 里提供，适合写当前智能体的角色和边界。三层不要互相替代：

- 系统提示词：这个智能体是谁、这次要遵守什么。
- Memory：跨会话仍成立的偏好和项目约定。
- Skills：某类任务的详细步骤。

## 6.2 Skills：渐进式加载

Deep Agents 的 skill 遵循 [Agent Skills 规范](https://agentskills.io/specification)，和 `agent_skill_tutorial` 是同一套格式。最小结构：

```
skills/
└── weekly-report/
    └── SKILL.md
```

`SKILL.md` 以 YAML frontmatter 开头，至少包含 `name` 和 `description`，后面是 Markdown 步骤。还可以带 `scripts/`、`references/`、`assets/`。

加载分三层：

| 层 | 加载内容 | 时机 |
| --- | --- | --- |
| 1. 元数据 | `name` 和 `description` | 启动时，每个已配置 skill 都会加载 |
| 2. 正文 | 完整 `SKILL.md` | 该 skill 被判定与任务相关时 |
| 3. 资源 | 脚本、参考文档、模板 | 正文要求用到时 |

把路径传给 `create_deep_agent`：

```python
from deepagents import create_deep_agent
from deepagents.backends.filesystem import FilesystemBackend

backend = FilesystemBackend(root_dir=r"D:\code\Agent\my-project")

agent = create_deep_agent(
    model=model,
    backend=backend,
    skills=["./skills/"],
)
```

`skills` 里的每一项可以是：

- 装着多个 skill 子目录的父目录，例如 `/skills/`。
- 单个 skill 目录，例如 `/skills/weekly-report/`（需要较新的 `deepagents`，文档写明 `>=0.7.45`）。

description 仍然决定会不会被触发。写法要求见 `agent_skill_tutorial/03_写好description.md`：同时写清做什么、什么时候用。

## 6.3 子智能体的 Skills

- 默认的 `general-purpose` 子智能体会继承主智能体的 `skills`。
- 你自定义的子智能体**不会**自动继承。需要在该子智能体的 spec 里单独写 `skills`。
- 主智能体和子智能体的 skill 状态互相隔离：一边加载过的 skill，另一边不会自动看到。

```python
researcher = {
    "name": "researcher",
    "description": "负责检索资料并给出摘要",
    "system_prompt": "你是研究员。只返回要点摘要。",
    "skills": ["/skills/researcher/"],
}

agent = create_deep_agent(
    model=model,
    skills=["/skills/main/"],
    subagents=[researcher],
)
```

## 6.4 Memory：AGENTS.md

通过 `memory=` 传入的文件会在启动时进入系统提示词。常见内容：

- 回复风格、语言、长度。
- 项目约定、目录说明、禁止事项。
- 用户长期偏好。

智能体如果有写权限，可以在对话中用 `edit_file` 更新这些文件，让下次会话继续生效。组织政策、只读规范应配合第 5 课的权限，禁止写入。

短期记忆（当前 thread 的消息历史和草稿文件）由状态和 checkpointer 自动管理，不属于本课的 `memory=`。

## 6.5 记忆作用域

生产里最常见两种范围：

- **智能体级**：所有用户共享同一份记忆。适合智能体自己的角色、公共规范。namespace 常用 `(assistant_id,)`。
- **用户级**：每个用户一份记忆。适合个人偏好。namespace 常用用户身份，例如 `(user_id,)`。

实现上通常是：`CompositeBackend` 把 `/memories/` 指到 `StoreBackend`，再用 namespace 函数决定这份文件属于谁。

```python
from deepagents.backends import CompositeBackend, StateBackend, StoreBackend

backend = CompositeBackend(
    default=StateBackend(),
    routes={
        "/memories/": StoreBackend(
            namespace=lambda rt: (rt.server_info.user.identity,),
        ),
    },
)

agent = create_deep_agent(
    model=model,
    memory=["/memories/AGENTS.md"],
    backend=backend,
    store=store,
)
```

往 store 里预置文件时，key 要用 backend 内部路径。`CompositeBackend` 会先去掉路由前缀，所以应写入 `/AGENTS.md`，不要写成智能体看到的 `/memories/AGENTS.md`。

本地学习可以用 `InMemoryStore`；进程结束后内容会消失。要跨进程保存，换成持久化 store。

## 6.6 和本仓库的对照

- Skill 格式、description、渐进式加载：完整教程在 `agent_skill_tutorial/`。
- 示例 skill 可直接参考 `agent_skill_tutorial/examples/skills/`。
- LangChain 课里的长期记忆 store：`langchain_project/03_capabilities/02_long_term_memory.py`。Deep Agents 把长期记忆更多地做成“可读写的文件”。

## 小结

- Skills 启动时只加载简介，正文按需读取；Memory 启动时加载全文。
- `skills=` 和 `memory=` 分别接入这两类文件。
- 自定义子智能体要单独配置 skills。
- 跨会话记忆靠 Store backend 和 namespace 区分智能体级、用户级。

## 小练习

1. 判断下面内容该放进系统提示词、Memory 还是 Skills：  
   a. “你是公司报销助手，只根据制度回答。”  
   b. “用户希望回答尽量短。”  
   c. “写周报时先读模板，再按条目填写。”
2. 从 `agent_skill_tutorial/examples/skills/weekly-report/` 复制一个 skill，写出把它接到 `create_deep_agent` 所需的 `skills=` 和 backend 配置。
3. 说明：为什么用户偏好不该写进所有人共享的智能体级 `AGENTS.md`。
