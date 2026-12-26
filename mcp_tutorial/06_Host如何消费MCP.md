# 第 6 课：Host 如何消费 MCP

## 本课目标

- 说清楚 Host 如何把 MCP 工具交给模型。
- 知道 Claude Code、LangChain、Deep Agents 各自从哪里接入。
- 理解工具名常驻、schema 延迟加载对上下文的影响。

## 6.1 Host 在中间做的事

模型自己不会说 MCP。Host 站在模型和服务器中间，通常做这些事：

1. 读取配置，为每个服务器创建一个 Client
2. 完成握手，记下 capabilities
3. `tools/list`，把工具登记进模型可见的工具表
4. 模型发出工具调用后，Host 转成 `tools/call`
5. 把 `content` 写回对话，让模型继续
6. 需要时再读 resource，或让用户选择 prompt

所以你在聊天窗口里看到的“它查了内部资料”，背后是 Host 完成了一次 MCP 调用。本教程前几课的实验脚本，就是一个只会打印结果的迷你 Host。

多个服务器同时在线时，Host 还要处理工具重名。常见做法是给工具名加上服务器前缀。写服务器时，工具名仍然应在本服务器内保持稳定、清楚。

## 6.2 接到 Claude Code

Claude Code 是现成的 MCP Host。项目级配置可以放在 `.mcp.json`。本教程给了一份 stdio 示例：`examples/mcp.json.example`。

```json
{
  "mcpServers": {
    "xinghe-notes": {
      "command": "python",
      "args": ["D:/code/Agent/mcp_tutorial/examples/xinghe_server.py"]
    }
  }
}
```

把路径改成你机器上的绝对路径后，就可以让 Claude Code 拉起这个教学服务器。远程服务器则配置 URL，并优先使用 HTTP。

会话里可以用 `/mcp` 查看已连接的服务器。用不到的服务器应关掉：每个启用的服务器至少会把工具名和说明带进上下文。完整 schema 常常延迟加载，真正用到某个工具时再取。这和 Skill 的渐进式加载是同一思路。

Claude Code 里还有两条实用判断，详见 `claude_code_tutorial/10_MCP插件与扩展.md`：

- 外部系统已有稳定 CLI 时，先用 CLI
- 需要结构化工具、资源或事件推送时，再用 MCP

本地 MCP 服务器跑在普通 Bash 沙箱之外，权限和你本人一样。第 7 课会回到这一点。

## 6.3 接到 LangChain 和 Deep Agents

在自己的 Python Agent 里，MCP 工具通常先被取出来，再放进现有的 `tools=` 入口。

LangChain 一侧可参考 `langchain_project/05_advanced/04_mcp_optional.py`：

1. 安装适配包，例如 `langchain-mcp-adapters`
2. 连接一个或多个 MCP 服务器
3. 把远端 tools 转成 LangChain tools
4. 交给 `create_agent`

Deep Agents 一侧记住一件事即可：**MCP 工具和自定义工具走同一个 `tools=`。** 见 `deepagents_tutorial/04_工具与执行环境.md`。MCP 客户端常常是异步的，所以示例里多用 `ainvoke`。

这两条路径都假设你已经有一个能工作的 MCP 服务器。本教程第 5 课的服务器就可以作为本地 stdio 目标；只是教学客户端目前没有直接接到 LangChain。先确认 `python scripts/02_list_and_call_tools.py` 能跑通，再接到 Agent，排查会简单很多。

## 6.4 配置时要写清什么

stdio 服务器至少要告诉 Host：

- `command`：启动命令，例如 `python` 或 `uv`
- `args`：脚本路径和参数
- 可选 `env`：服务器需要的环境变量

HTTP 服务器至少要告诉 Host：

- `url`：MCP 端点
- 可选请求头或 OAuth 配置

不要把密钥写进可提交的仓库文件。本地 stdio 服务器需要的 token，放进环境变量或本机私密配置。

路径尽量写绝对路径。Host 拉起 stdio 服务器时，工作目录不一定是你以为的那个目录。本教程服务器自己用文件位置去找 `data/docs/`，就是为了避免这个问题。

## 6.5 上下文里会留下什么

接上 MCP 之后，窗口里常见这些内容：

- 服务器名、工具名、工具 description
- 真正调用后才出现的完整 schema
- 每次 `tools/call` 的返回文本
- 你主动引进的 resource 正文

因此：

- 工具 description 要短而可判断，不要写成一篇说明书
- 一次返回不要塞进整库数据；先给摘录，需要时再读 resource
- 不用的服务器及时断开

这和 `claude_code_tutorial/04_上下文窗口.md` 讲的按需加载是同一件事。

## 6.6 动手：读配置，不急着安装

1. 打开 `examples/mcp.json.example`，指出 Host 将执行的完整命令。
2. 打开 `langchain_project/05_advanced/04_mcp_optional.py`，看它在缺少适配包时如何安全跳过。
3. 若本机已经安装 Claude Code，把示例配置改成你的路径，用 `/mcp` 确认 `xinghe-notes` 已连接，再问一句“紧急采购由谁批准”。
4. 若还没安装 Claude Code，就用实验 2 的输出，模拟 Host 把工具结果交回模型之后，模型已经知道哪些事实。

## 小结

- Host 负责连接 MCP，并把工具调用翻译给模型。
- Claude Code 用 `.mcp.json` 或 `claude mcp add` 接入；会话里用 `/mcp` 查看。
- LangChain 和 Deep Agents 把 MCP 工具收进已有的 `tools=`。
- 工具名和说明会占用上下文，返回正文更要克制。

## 小练习

1. 模型说出 `search_notes` 之后，到屏幕上出现搜索结果，中间经过 Host 的哪几步？
2. 为什么 `.mcp.json` 里的服务器脚本路径建议写成绝对路径？
3. 为什么接很多 MCP 服务器时，Host 常常先只加载工具名和说明？
4. 同一个 `who_approves` 工具，接到 Claude Code 和接到 Deep Agents 时，对模型来说有什么相同点？

下一课：[07_安全与鉴权.md](07_安全与鉴权.md)
