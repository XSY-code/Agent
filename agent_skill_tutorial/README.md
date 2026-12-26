# 学习 Agent Skill 教程

本教程带你从零学会**编写 agent skill**：先理解 skill 是什么，再掌握 `SKILL.md` 的格式、description 的写法、渐进式加载、正文步骤、通用性，最后学会测试和迭代。

教程以公开的 [Agent Skills 规范](https://agentskills.io/specification) 为准，示例全部用中文讲解，脚本只用 Python 标准库，离线即可运行。

## 学习目标

学完后你应该能够：

1. 说清楚 skill 是什么、解决什么问题，以及它和系统提示词、工具的区别。
2. 按规范写出合法的 `SKILL.md`（frontmatter + Markdown 正文），并知道哪些字段是规范字段、哪些是产品特有字段。
3. 写出能让 agent 在正确时机触发的 description，并能指出差的 description 差在哪里。
4. 用渐进式加载组织 skill：目录只放 name + description，正文按需加载，细节放进 `references/`、`scripts/`、`assets/`。
5. 把正文写成可执行的步骤：输入、顺序、分支、完成标准、出错处理、具体示例。
6. 写出通用、可复用的 skill，把具体实例信息留给调用时提供。
7. 用“应该触发 / 不应该触发”的用例测试触发，实际运行后迭代改进，并用检查清单审查 skill。

## 建议学习顺序

| 顺序 | 文件 | 内容 | 配套动手 |
| --- | --- | --- | --- |
| 0 | [README.md](README.md) | 教程索引（本文件） | 运行一次演示脚本，先看效果 |
| 1 | [01_什么是agent_skill.md](01_什么是agent_skill.md) | skill 是什么、目录结构、和提示词/工具的关系 | 浏览 `examples/skills/` |
| 2 | [02_SKILL文件格式.md](02_SKILL文件格式.md) | frontmatter 字段、name 规则、规范与产品差异 | `python scripts/check_skills.py` |
| 3 | [03_写好description.md](03_写好description.md) | description 决定触发，好坏对比 | 改写练习 |
| 4 | [04_渐进式加载.md](04_渐进式加载.md) | 三层加载、如何拆分文件 | `python scripts/progressive_disclosure_demo.py` |
| 5 | [05_正文写成可执行步骤.md](05_正文写成可执行步骤.md) | 步骤、分支、完成标准、错误处理，好坏对比 | 阅读示例 skill 正文 |
| 6 | [06_保持skill通用.md](06_保持skill通用.md) | 通用模板与实例信息分离 | 改写练习 |
| 7 | [07_测试与迭代.md](07_测试与迭代.md) | 触发测试、运行测试、迭代流程 | `python scripts/progressive_disclosure_demo.py --test` |
| 8 | [08_练习与检查清单.md](08_练习与检查清单.md) | 综合练习、参考答案、审查清单 | 从零写一个自己的 skill |

每一课的结构相同：本课目标 → 讲解 → 好坏示例 → 动手 → 小结 → 小练习。

## 知识点与文件对照表

| 知识点 | 讲解文件 | 示例 / 脚本 |
| --- | --- | --- |
| skill 的定义与目录结构 | 01 | `examples/skills/` |
| `SKILL.md` = YAML frontmatter + Markdown 正文 | 02 | `examples/skills/*/SKILL.md` |
| 必填字段 name、description 及 name 命名规则 | 02 | `scripts/check_skills.py` |
| 可选字段 license、compatibility、metadata、allowed-tools | 02 | `examples/skills/csv-summary/SKILL.md` |
| 通用规范与产品特有写法的区别（含 Grok Bot） | 02 | — |
| description 写“做什么 + 什么时候用” | 03 | `examples/bad/vague-description/` |
| 渐进式加载：目录 → 正文 → 辅助文件 | 04 | `scripts/progressive_disclosure_demo.py` |
| `scripts/`、`references/`、`assets/` 的用途与相对路径引用 | 04 | `examples/skills/weekly-report/`、`examples/skills/csv-summary/` |
| 正文写成可执行步骤 | 05 | `examples/bad/vague-steps/` 与 `examples/skills/weekly-report/` |
| 保持通用，实例信息在调用时给出 | 06 | `examples/bad/hardcoded-details/` |
| 触发测试与迭代 | 07 | `examples/trigger_tests.json`、`--test` |
| 审查清单 | 08 | — |

## 目录结构

```
agent_skill_tutorial/
├── README.md                          教程索引
├── 01_什么是agent_skill.md
├── 02_SKILL文件格式.md
├── 03_写好description.md
├── 04_渐进式加载.md
├── 05_正文写成可执行步骤.md
├── 06_保持skill通用.md
├── 07_测试与迭代.md
├── 08_练习与检查清单.md
├── examples/
│   ├── skills/                        三个完整的示例 skill
│   │   ├── weekly-report/             带 references/ 和 assets/
│   │   │   ├── SKILL.md
│   │   │   ├── references/weekly-report-rules.md
│   │   │   └── assets/weekly-report-template.md
│   │   ├── csv-summary/               带 scripts/
│   │   │   ├── SKILL.md
│   │   │   └── scripts/summarize_csv.py
│   │   └── meeting-notes/
│   │       └── SKILL.md
│   ├── bad/                           反面示例（故意写得不好，仅供对比）
│   │   ├── vague-description/SKILL.md
│   │   ├── vague-steps/SKILL.md
│   │   └── hardcoded-details/SKILL.md
│   ├── data/sales.csv                 csv-summary 脚本的示例数据
│   └── trigger_tests.json             触发测试用例
└── scripts/
    ├── skill_utils.py                 公共函数：解析 frontmatter、扫描 skill
    ├── progressive_disclosure_demo.py 演示渐进式加载与触发匹配
    └── check_skills.py                按规范检查 skill 格式
```

## 如何运行脚本

需要 Python 3.9 或更高版本，不需要安装任何第三方库。先进入本教程目录：

```powershell
cd D:\code\Agent\agent_skill_tutorial
```

如果 `python` 命令不可用，把下面命令里的 `python` 换成 `py`。

1. 演示渐进式加载（默认请求：“帮我写一份本周周报”）：

   ```powershell
   python scripts/progressive_disclosure_demo.py
   ```

2. 换一个请求来匹配：

   ```powershell
   python scripts/progressive_disclosure_demo.py "统计一下 sales.csv 每个地区的销售额"
   ```

3. 运行全部触发测试用例：

   ```powershell
   python scripts/progressive_disclosure_demo.py --test
   ```

4. 按 Agent Skills 规范检查示例 skill 的格式：

   ```powershell
   python scripts/check_skills.py
   ```

   也可以检查你自己写的 skill 目录：

   ```powershell
   python scripts/check_skills.py 路径\到\你的skill目录
   ```

5. 单独运行示例 skill 里的脚本：

   ```powershell
   python examples/skills/csv-summary/scripts/summarize_csv.py examples/data/sales.csv
   ```

如果在 PowerShell 里中文输出显示成乱码，先执行 `[Console]::OutputEncoding = [System.Text.Encoding]::UTF8` 再运行。脚本本身也会尝试把输出切换为 UTF-8。

## 说明

- `examples/bad/` 里的文件是**故意写坏的反面示例**，不要照着它们写。
- 演示脚本里的匹配算法只是一个便于理解的简化模拟（按关键词重合度打分），真实的 agent 由模型根据语义判断是否使用某个 skill，效果会比这个模拟好得多。
