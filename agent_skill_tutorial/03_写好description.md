# 第 3 课：写好 description

## 本课目标

- 理解为什么 description 是 skill 里最关键的一处。
- 学会写“做什么 + 什么时候用”的 description。
- 能分辨好的和差的 description。

## 3.1 为什么 description 最关键

agent 平时**只看得到每个 skill 的 name 和 description**，它靠这两个字段判断当前任务要不要加载这个 skill 的正文。

所以 description 写得不好，会出现两种问题：

- **写得太宽**：不相关的任务也触发它，浪费上下文，还可能干扰 agent。
- **写得太窄或太模糊**：该用的时候没有触发，skill 等于白写。

description 的读者首先是 agent，其次才是人。写的时候要站在“agent 看到用户的一句话，能不能判断出该用它”的角度。

## 3.2 好 description 的要素

Agent Skills 规范对 description 的要求是：**同时说明这个 skill 做什么、什么时候使用它，并包含能帮助 agent 识别相关任务的具体关键词。**

可以按这个公式来写：

> **做什么**（具体的动作和产出） + **什么时候用**（用户会提出的请求、会出现的关键词、文件类型或场景）

规范给出的好例子：

```yaml
description: Extracts text and tables from PDF files, fills PDF forms, and merges multiple PDFs. Use when working with PDF documents or when the user mentions PDFs, forms, or document extraction.
```

规范给出的差例子：

```yaml
description: Helps with PDFs.
```

## 3.3 好坏对比

### 对比 1：周报

**差：**

```yaml
description: 周报工具。
```

问题：只说了主题，没说做什么，也没说什么时候用。用户说“总结一下我这周干了啥”时，agent 很难联想到它。

**好：**

```yaml
description: 根据用户提供的本周工作记录，整理成包含“本周完成、进行中、下周计划、风险与需要的支持”的周报。当用户要求写周报、汇总本周工作、生成 weekly report 或整理一周工作总结时使用。
```

优点：说清楚了输入（本周工作记录）、产出（四部分的周报），并列出了用户可能的说法。

### 对比 2：CSV 统计

**差：**

```yaml
description: 处理数据。
```

问题：太宽。“处理数据”几乎可以套在任何数据任务上，容易误触发；同时也没提到 CSV 这个关键词。

**好：**

```yaml
description: 读取 CSV 文件，统计行数、列名、缺失值，并对数值列计算合计、平均值、最小值和最大值，可按某一列分组汇总。当用户要求分析 CSV、统计表格数据、查看 csv 文件概况或按类别汇总数据时使用。
```

### 对比 3：会议纪要

**差：**

```yaml
description: 当用户需要帮助时使用。
```

问题：没有任何具体信息，几乎所有请求都“需要帮助”，会导致到处误触发。

**也好不到哪去：**

```yaml
description: 仅当用户输入的原文完全等于“请整理会议纪要”时使用。
```

问题：太窄。用户说“把今天开会的内容理一下”就不会触发。

**好：**

```yaml
description: 把会议记录、会议录音转写或零散的讨论笔记整理成“议题、讨论要点、结论、待办事项（负责人、截止日期）”结构的会议纪要。当用户要求整理会议纪要、总结会议内容、提取会议待办或处理 meeting notes 时使用。
```

### 对比 4：只写“做什么”，不写“什么时候用”

**不够好：**

```yaml
description: 生成格式规范的周报。
```

**改进：**

```yaml
description: 生成格式规范的周报。当用户要求写周报、汇总本周工作或整理一周工作总结时使用。
```

## 3.4 写 description 的步骤

1. 用一句话写出这个 skill **做什么**，包括输入和产出。
2. 列出 **3–6 种用户可能的说法**，包括口语说法、同义词、英文关键词、相关文件扩展名。
3. 用“当用户……时使用”把这些说法写进去。
4. 检查范围：想一个相近但不该触发的任务，看 description 会不会把它也包进去；再想一个该触发但说法不同的请求，看能不能覆盖到。
5. 控制长度：规范上限是 1024 个字符，通常一两句话就够，不必堆砌。

## 3.5 常见错误

| 错误 | 例子 | 改法 |
| --- | --- | --- |
| 只有名词 | “周报工具。” | 补上动作和触发场景 |
| 范围太宽 | “处理各种任务。” | 限定任务类型和关键词 |
| 范围太窄 | “仅当用户说某个固定句子时使用。” | 列出多种常见说法 |
| 写实现细节 | “使用 pandas 读取并用 groupby 聚合。” | 写用户视角的用途，细节放正文 |
| 写给自己看的备注 | “v2 版本，上次改过。” | 这类信息放 `metadata` |

## 动手

运行演示脚本，观察 description 如何影响匹配结果：

```powershell
python scripts/progressive_disclosure_demo.py "帮我整理一下今天的会议纪要"
python scripts/progressive_disclosure_demo.py "今天天气怎么样"
```

第一条应该匹配到 `meeting-notes`，第二条应该没有任何 skill 匹配。脚本会打印每个 skill 的 name 和 description，以及匹配得分。注意：脚本用的是简单的关键词重合度，只是帮助理解；真实 agent 会根据语义判断。

再看看反面示例 `examples/bad/vague-description/SKILL.md`，对照本课的要点找出问题。

## 小结

- description 决定 skill 会不会在正确的时机被使用。
- 写“做什么 + 什么时候用”，并带上用户可能说的关键词。
- 太宽会误触发，太窄会漏触发。

## 小练习

把下面的 description 改写成好的版本：

1. `description: Excel 相关。`
2. `description: 代码审查。`

参考答案见 [08_练习与检查清单.md](08_练习与检查清单.md)。

下一课：[04_渐进式加载.md](04_渐进式加载.md)
