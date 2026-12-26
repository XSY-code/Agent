# 第 2 课：SKILL.md 的文件格式

## 本课目标

- 掌握 `SKILL.md` 的基本结构：YAML frontmatter + Markdown 正文。
- 记住必填字段和 name 的命名规则。
- 了解可选字段，以及通用规范和具体产品之间的差异。

## 2.1 基本结构

`SKILL.md` 由两部分组成：

1. **YAML frontmatter**：文件开头，用两行 `---` 包起来，写元数据。
2. **Markdown 正文**：第二个 `---` 之后的内容，写具体的操作说明。

最小示例：

```markdown
---
name: skill-name
description: 说明这个 skill 做什么，以及什么时候使用它。
---

# 步骤

1. ...
2. ...
```

本教程示例 `examples/skills/meeting-notes/SKILL.md` 就是一个完整的最小 skill，可以对照着看。

## 2.2 frontmatter 字段（Agent Skills 规范）

以下内容依据公开的 [Agent Skills 规范](https://agentskills.io/specification)。

| 字段 | 是否必填 | 规范要求 |
| --- | --- | --- |
| `name` | 必填 | 1–64 个字符；只能使用小写字母、数字和连字符 `-`；不能以连字符开头或结尾；不能有连续的连字符 `--`；必须与所在文件夹的名字一致 |
| `description` | 必填 | 1–1024 个字符，不能为空；应同时说明 skill 做什么、什么时候使用 |
| `license` | 可选 | 许可证名称，或指向随附许可证文件的说明 |
| `compatibility` | 可选 | 如提供，1–500 个字符；说明环境要求，例如适用的产品、需要的系统软件、是否需要联网。大多数 skill 不需要 |
| `metadata` | 可选 | 任意的键值映射，键和值都是字符串，可用来存放规范之外的附加信息 |
| `allowed-tools` | 可选 | 以空格分隔的、预先批准该 skill 使用的工具列表。规范标注为**实验性**，不同产品的支持情况可能不同 |

带可选字段的例子（来自规范）：

```markdown
---
name: pdf-processing
description: Extract PDF text, fill forms, merge files. Use when handling PDFs.
license: Apache-2.0
metadata:
  author: example-org
  version: "1.0"
---
```

## 2.3 name 的命名规则

| 写法 | 是否合法 | 原因 |
| --- | --- | --- |
| `pdf-processing` | 合法 | 小写字母 + 连字符 |
| `data-analysis` | 合法 | 同上 |
| `csv-summary` | 合法 | 同上 |
| `PDF-Processing` | 不合法 | 不能有大写字母 |
| `-pdf` | 不合法 | 不能以连字符开头 |
| `pdf--processing` | 不合法 | 不能有连续连字符 |
| `weekly report` | 不合法 | 不能有空格 |
| `周报` | 不合法 | 规范要求使用小写字母、数字和连字符 |

另外，`name` 必须和文件夹名一致。例如 `name: weekly-report` 的 skill 必须放在名为 `weekly-report` 的文件夹里。

> 建议：name 用简短、能看出用途的英文短语，正文和 description 可以用中文。

## 2.4 正文

规范对正文**没有格式限制**，写任何有助于 agent 完成任务的内容都可以。规范推荐包含：

- 分步骤的操作说明
- 输入和输出的示例
- 常见的边界情况

agent 一旦决定启用某个 skill，就会加载整个 `SKILL.md`，所以规范建议把较长的内容拆到单独的文件里，并建议 `SKILL.md` 少于 500 行、正文少于 5000 token。正文怎么写，第 5 课详细讲。

## 2.5 通用规范与具体产品的差异

Agent Skills 是一个开放格式，不同产品在它的基础上可能有自己的做法：

- **通用规范（agentskills.io）**：规定了上面的字段和 name 规则。按规范写的 skill 更容易在不同产品之间通用。
- **具体产品**：可能支持额外的 frontmatter 字段，也可能对 name 的写法更宽松。例如某些产品的 skill 里会出现 `globs`、`alwaysApply` 这类字段，它们不属于上面列出的通用规范字段。
- **本教程作者使用的 Grok Bot**：它的 skill 同样使用 `SKILL.md`，包含 `name` 和 `description`，其中 **description 用来说明什么时候该使用这个 skill**。Grok Bot 的示例中 name 可以写成便于阅读的形式（例如 “Daily standup”）。如果你的 skill 需要在多个产品之间通用，按通用规范的命名规则写最稳妥。

原则：**不确定某个字段是否被支持时，只写 `name` 和 `description` 两个必填字段**，并查阅你所用产品的文档。

## 动手：用脚本检查格式

在教程目录下运行：

```powershell
python scripts/check_skills.py
```

脚本会检查 `examples/skills/` 和 `examples/bad/` 下每个 skill 的 frontmatter：是否有 `name` 和 `description`、name 是否符合命名规则、是否与文件夹名一致、长度是否超限。

预期结果：`examples/skills/` 下的三个示例全部通过；`examples/bad/` 下的示例在格式上也可能是合法的——它们的问题出在**内容写法**上，格式检查发现不了，这正是后面几课要讲的。

## 小结

- `SKILL.md` = YAML frontmatter + Markdown 正文。
- 必填字段只有 `name` 和 `description`。
- name 用小写字母、数字、连字符，且与文件夹名一致。
- 通用规范和具体产品可能有差异，拿不准时只写两个必填字段。

## 小练习

下面几个 frontmatter 哪些不符合 Agent Skills 规范？指出问题。

```markdown
A.
---
name: Meeting-Notes
description: 整理会议纪要。
---
```

```markdown
B.
---
name: csv-summary
---
```

```markdown
C.
---
name: weekly-report
description: 根据本周工作记录生成周报。当用户要求写周报、汇总本周工作时使用。
---
```

参考答案见 [08_练习与检查清单.md](08_练习与检查清单.md)。

下一课：[03_写好description.md](03_写好description.md)
