# 项目说明

这份文件只放每次会话都该知道、又不容易从代码里稳定读出来的事实。流程放到 `.claude/skills/`，局部规则放到 `.claude/rules/`。

## 命令

- 运行本仓库 Agent Skill 检查：`python agent_skill_tutorial/scripts/check_skills.py`
- 运行渐进式加载演示：`python agent_skill_tutorial/scripts/progressive_disclosure_demo.py`

## 约定

- 教程正文使用简体中文。
- 密钥只放在仓库根目录 `.env`，不要写进示例代码或 Markdown。
- 新增教程时，同步更新根目录 `readme.md` 的目录列表。

## 容易误判的地方

- `langchain_project` 用 DeepSeek；Claude Code 教程的动手部分需要单独安装并登录 Claude Code。
- `agent_skill_tutorial/examples/bad/` 是故意写坏的反面示例，不要当作正确写法。
