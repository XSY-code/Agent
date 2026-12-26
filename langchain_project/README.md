# LangChain 系统学习项目（Python）

对应对话里整理的七大部分知识点，在本目录按课时脚本动手学。
兼容环境：Python 3.11+（你当前为 3.14.x 亦可），LangChain 1.3.x，模型默认走已有的 DeepSeek 配置。

> 不会覆盖本目录原有的 agent.py、notes.txt。请继续把它们当作你的实验草稿。

---

## 1. 准备环境

### 1.1 依赖

你机器上若已全局安装 langchain / langchain-deepseek / langgraph 等，可直接运行。
否则在项目根执行：

    python -m pip install -r requirements.txt

可选：

    python -m pip install pytest
    python -m pip install tiktoken
    python -m pip install langchain-mcp-adapters

### 1.2 API Key（与现有 agent.py 一致）

在 D:\code\Agent\.env（本项目父目录）配置 LLM_MODEL / LLM_API_KEY / LLM_API_BASE。
所有课时通过 common/model.py 加载，不会打印密钥。
未配置时：需要 LLM 的课时会跳过模型调用；离线课可照常跑。

可选 LangSmith：LANGSMITH_TRACING=true 与 LANGSMITH_API_KEY。

### 1.3 如何运行某一课

在项目根目录：

    python 01_basics/01_env_and_ecosystem.py
    python 04_rag/02_chunking.py

批量跑离线课：

    python scripts/run_offline_lessons.py

测试：

    python -m pytest 07_engineering -q

---

## 2. 目录结构

- common/ 公共：模型、路径、本地 embedding
- data/sample_docs/ RAG / 工具示例文档
- 01_basics/ 入门基础
- 02_core/ 核心组件
- 03_capabilities/ 常用能力
- 04_rag/ 检索与知识库
- 05_advanced/ 进阶控制
- 06_langgraph/ LangGraph
- 07_engineering/ 工程化 + pytest
- scripts/run_offline_lessons.py
- 原有 agent.py / notes.txt 保留不动

---

## 3. 建议学习顺序

1. 01_basics → 02_core
2. 03_capabilities
3. 按目标：知识库深挖 04_rag；复杂流程深挖 06_langgraph
4. 05_advanced
5. 07_engineering

每课顶部的中文 docstring 写明了覆盖知识点。

---

## 4. 知识点 → 文件对照清单

### 一、入门基础

| 知识点 | 文件 |
|---|---|
| 安装/环境、相关包版本 | 01_basics/01_env_and_ecosystem.py |
| API key 放 .env，不进代码 | 01_basics/01_env_and_ecosystem.py + common/model.py |
| 生态分工：LangChain / LangGraph / LangSmith | 01_basics/01_env_and_ecosystem.py |
| 智能体工作方式（工具循环） | 01_basics/01_env_and_ecosystem.py、01_basics/02_first_agent_invoke.py |
| invoke 的 messages 结构与取最终回复 | 01_basics/02_first_agent_invoke.py |

小练习：给 02_first_agent_invoke.py 再加一个「当前时间」工具并成功调用。

### 二、核心组件

| 知识点 | 文件 |
|---|---|
| 模型初始化（DeepSeek；与 init_chat_model 对照说明） | 02_core/01_models.py、common/model.py |
| invoke / stream / batch；temperature；usage | 02_core/01_models.py |
| System/Human/AI/Tool 消息；dict 写法；content_blocks；多模态结构 | 02_core/02_messages.py |
| @tool、docstring/参数 schema、错误返回、读文件工具 | 02_core/03_tools.py |
| create_agent 参数与 messages 状态 | 02_core/04_create_agent.py |
| 系统提示词：角色/边界/依据工具 | 02_core/05_system_prompt.py |

小练习：改写严格提示词，让模型拒绝回答诗歌请求。

### 三、常用能力

| 知识点 | 文件 |
|---|---|
| 短期记忆 checkpointer + thread_id；换 thread 对比 | 03_capabilities/01_short_term_memory.py |
| 生产可换 Sqlite 等 | 同上 + 06_langgraph/05_persistence.py |
| 长对话：裁剪/删除/摘要思路 | 03_capabilities/01_short_term_memory.py、03_capabilities/05_middleware.py |
| 长期记忆 store；工具读写；与短期区别 | 03_capabilities/02_long_term_memory.py |
| Pydantic 结构化输出；ToolStrategy；解析结果 | 03_capabilities/03_structured_output.py |
| stream：updates / messages / 组合 | 03_capabilities/04_streaming.py |
| 中间件：重试、错误处理、调用上限等 | 03_capabilities/05_middleware.py |

小练习：用两个 thread_id 验证短期记忆隔离；用同一 user_id 验证长期偏好跨 thread。

### 四、检索与知识库（RAG）

| 知识点 | 文件 |
|---|---|
| Document / embedding / 向量库 / 检索器概念 | 04_rag/01_concepts_and_load.py |
| 加载文本并写 metadata | 04_rag/01_concepts_and_load.py |
| RecursiveCharacterTextSplitter；chunk_size/overlap；token 可选 | 04_rag/02_chunking.py |
| 向量化入库；本地 embedding 权衡 | 04_rag/03_embeddings_and_store.py、common/local_embeddings.py |
| similarity_search / 分数 / retriever | 04_rag/04_query_and_retrieve.py |
| 元数据过滤、查询改写、MMR/混合/重排思路 | 04_rag/05_retrieval_quality.py |
| 检索作工具 vs 固定先检索再生成 | 04_rag/06_rag_agent.py |

说明：默认 LocalHashEmbeddings 完全离线，便于学流程；语义弱。生产请换真实 embedding 模型。

小练习：改 company_policy.txt 几条规则，看检索是否跟上。

### 五、进阶控制

| 知识点 | 文件 |
|---|---|
| 上下文工程清单 | 05_advanced/01_context_engineering.py |
| HITL：approve/edit/reject/respond；interrupt_on；checkpointer | 05_advanced/02_human_in_the_loop.py |
| 输入/输出护栏 | 05_advanced/03_guardrails.py |
| MCP 接入（可选，缺包不崩） | 05_advanced/04_mcp_optional.py |

协议本身和离线实验见仓库里的 `mcp_tutorial/`。
| 多智能体：路由/交接/子智能体/技能 | 05_advanced/05_multi_agent.py |

小练习：在 HITL 课把 approve 改成 reject，观察后续回复。

### 六、LangGraph

| 知识点 | 文件 |
|---|---|
| StateGraph、compile、START/END | 06_langgraph/01_graph_basics.py |
| 状态 schema；reducer；add_messages | 06_langgraph/02_state_and_reducers.py |
| 节点；普通边/条件边 | 06_langgraph/03_nodes_and_edges.py |
| Send 并行；Command 更新+跳转 | 06_langgraph/04_send_and_command.py |
| checkpointer / Sqlite / store | 06_langgraph/05_persistence.py |
| interrupt 恢复；state history；重试/递归上限概念 | 06_langgraph/06_interrupt_and_retry.py |

小练习：给条件边再加一个「负数」分支。

### 七、工程化

| 知识点 | 文件 |
|---|---|
| LangSmith tracing（无密钥跳过） | 07_engineering/01_observability.py |
| 单元测试 vs 集成测试 | 07_engineering/02_unit_and_integration.py、test_*.py |
| 评估用例 | 07_engineering/03_evaluation.py |
| Studio/部署概念 | 见下方说明 |

部署 / Studio（了解即可）：把智能体做成服务、用 LangSmith Studio 可视化调试，属于上线阶段；本仓库以本地可运行课为主。

小练习：给 test_rag_store.py 再加一个「酒店 600」断言。

---

## 5. 哪些课需要 LLM？

需要 LLM：01_basics/02；02_core/01,04,05；03_capabilities 全套演示；04_rag/06 生成段；05_advanced/01,02；07_engineering/01 可选上链。

离线可完整跑：01_basics/01；02_core/02,03；04_rag/01-05；05_advanced/03-05；06_langgraph 全部；07_engineering/02-03 + pytest。

---

## 6. 与现有文件的关系

- agent.py、notes.txt：不修改、不覆盖。
- 工具课示例笔记使用 data/sample_notes_for_tools.txt，避免和 notes.txt 撞名。
- 模型加载逻辑对齐现有 DeepSeek + 父目录 .env。

祝学习顺利。
