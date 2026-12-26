# 反面示例：差的工具定义

下面这些写法是故意写坏的，用来对照第 3 课和第 8 课。不要把它们接到真实 Host 上。

## 1. description 太空

```json
{
  "name": "do_stuff",
  "description": "处理数据",
  "inputSchema": {
    "type": "object",
    "properties": {
      "x": { "type": "string" }
    }
  }
}
```

问题：模型不知道它查的是资料、工单还是数据库，也不知道什么时候该用。

## 2. 一个工具包办所有事

```json
{
  "name": "xinghe",
  "description": "处理星河科技的所有内部事务",
  "inputSchema": {
    "type": "object",
    "properties": {
      "action": { "type": "string" },
      "payload": { "type": "string" }
    }
  }
}
```

问题：参数含义不稳定，模型很难一次传对。应拆成 `search_notes`、`get_incident`、`who_approves`。

## 3. 业务失败却抛协议错误

用户查一个不存在的故障编号时，如果服务器返回 JSON-RPC `error`，很多 Host 只会把它当成调用失败。更好的做法是返回：

```json
{
  "content": [
    {
      "type": "text",
      "text": "未找到故障 INC-0000。当前样例编号是 INC-2026-1220。"
    }
  ],
  "isError": true
}
```

这样模型能读到原因，并改参数重试。
