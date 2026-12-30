# Agent 学习仓库

本仓库按主题整理 Agent 相关知识，每个目录是一套独立课时。下面按模块给出内容摘要，方便先判断「这一块讲什么、该什么时候读」。

模型密钥统一放在仓库根目录 `.env`（`LLM_MODEL` / `LLM_API_KEY` / `LLM_API_BASE`），不要写进代码。各模块的运行方式、依赖和检查清单写在对应目录的 `README.md` 里。

## 模块一览

| 目录 | 这一块在学什么 | 形式 |
| --- | --- | --- |
| [`ml_principles/`](ml_principles/README.md) | 经典机器学习：算法直觉、数学推导、从头实现、评估与泛化 | 中文知识点讲解 + NumPy 脚本 |
| [`dl_principles/`](dl_principles/README.md) | 深度学习：反向传播、优化器、CNN、RNN / LSTM、注意力、VAE 与 GAN | 中文知识点讲解 + NumPy 脚本 |
| [`rl_principles/`](rl_principles/README.md) | 强化学习：MDP、动态规划、TD、DQN、策略梯度、PPO、连续控制与 RLHF | 中文知识点讲解 + NumPy 脚本 |
| [`llm_principles/`](llm_principles/README.md) | LLM 底层原理：数学底座、Tokenizer、Transformer、预训练、对齐、推理与边界 | 中文知识点讲解 |
| [`langchain_project/`](langchain_project/README.md) | LangChain / LangGraph 基础：工具循环、记忆、RAG、图编排、工程化 | Python 课时脚本 |
| [`agent_skill_tutorial/`](agent_skill_tutorial/README.md) | 怎么写 Agent Skill：格式、触发、渐进式加载、可执行步骤 | 中文课时 + 离线脚本 |
| [`mcp_tutorial/`](mcp_tutorial/README.md) | MCP 协议：Host / Client / Server、三大原语、传输、安全 | 中文课时 + 标准库实验 |
| [`deepagents_tutorial/`](deepagents_tutorial/README.md) | Deep Agents 长任务外壳：文件系统、上下文、子智能体、审批 | 中文知识点讲解 |
| [`claude_code_tutorial/`](claude_code_tutorial/README.md) | Claude Code 编码外壳的设计思想：循环、记忆、权限、扩展 | 中文知识点讲解 |
| [`graphrag_tutorial/`](graphrag_tutorial/README.md) | GraphRAG 最小实验：建图、Local / Global Search，对照向量检索 | 离线实验 + 讲解 |
| [`lightrag_tutorial/`](lightrag_tutorial/README.md) | 用真实 LightRAG SDK 建索引、查询、检查存储、增量更新 | 中文课时 + SDK 实验 |
| [`面试整理/`](面试整理/README.md) | 高级 AI Agent 架构师面试题：岗位、工程底座、Agent、平台设计 | 问答稿 + 自检清单 |

## 建议阅读顺序

1. **先懂学习机器**：`ml_principles/`（损失、梯度、线性模型、树、集成、聚类、PCA、反向传播）。
2. **再懂深度网络**：`dl_principles/`（反向传播、优化器、CNN、RNN / LSTM、注意力、VAE / GAN）。
3. **再懂序贯决策**：`rl_principles/`（回报、价值、Q-learning、策略梯度、PPO、RLHF）。若当前只关心经典监督学习，也可后补。
4. **再懂大模型**：`llm_principles/`（下一词预测、Transformer、训练、对齐、推理）。若只想先跑通应用，也可后补。
5. **再打应用底**：`langchain_project/`（模型、工具、Agent、RAG、LangGraph）。
6. **再补能力包**：`agent_skill_tutorial/` → `mcp_tutorial/`。
7. **再看外壳**：`deepagents_tutorial/`，对照阅读 `claude_code_tutorial/`。
8. **再看知识检索进阶**：先 `graphrag_tutorial/`，再 `lightrag_tutorial/`。
9. **最后串起来**：`面试整理/`，用前面各模块的实验当口述例子。

---

## 0. 机器学习原理

路径：[`ml_principles/`](ml_principles/README.md)

这一块回答 **经典机器学习算法怎么工作**。每一课都按三层来写：通俗解释它在干什么，数学上为什么成立，以及用 NumPy 怎样从头实现。覆盖线性回归、逻辑回归、正则化、kNN、朴素贝叶斯、决策树、随机森林与提升、SVM、聚类、PCA、EM、多层感知机和 Q-learning。

| 课时 | 讲什么 |
| --- | --- |
| `01_学习地图与前置知识.md` | 机器学习任务定义、训练 / 预测、算法地图。 |
| `02_数学底座.md` | 向量、概率、梯度、梯度下降。 |
| `03_问题框架损失与评估.md` | 损失、指标、过拟合、交叉验证。 |
| `04_线性回归.md` | MSE、正规方程、梯度下降。 |
| `05_逻辑回归与分类.md` | sigmoid、交叉熵、softmax。 |
| `06_正则化与特征.md` | Ridge、Lasso、标准化与编码。 |
| `07_近邻与朴素贝叶斯.md` | kNN、贝叶斯定理、拉普拉斯平滑。 |
| `08_决策树.md` | 熵、基尼、CART、剪枝。 |
| `09_集成学习.md` | 随机森林、AdaBoost、GBDT。 |
| `10_支持向量机.md` | 最大间隔、铰链损失、核技巧。 |
| `11_聚类.md` | K-Means、层次聚类、DBSCAN。 |
| `12_降维与表示.md` | PCA、SVD、t-SNE 直觉。 |
| `13_概率模型与EM.md` | 隐变量、EM、高斯混合。 |
| `14_神经网络与反向传播.md` | MLP、链式法则，接到 LLM 原理。 |
| `15_强化学习入门.md` | MDP、Q-learning、策略梯度直觉。 |
| `16_练习与检查清单.md` | 手推、重写实现、口述验收。 |

学完应能：讲清每个核心算法的假设、损失和训练步骤，手推线性回归与逻辑回归的梯度，并用 NumPy 重写线性回归、K-Means 和 PCA。后面 `dl_principles/` 把同一套「损失 + 梯度 + 参数」推进到多层网络、CNN、RNN 和注意力。第 15 课只做强化学习入门，完整算法链在 `rl_principles/`。

---

## 1. 深度学习原理

路径：[`dl_principles/`](dl_principles/README.md)

这一块回答 **深度学习算法怎么工作**。每一课都按三层来写：通俗解释它在干什么，数学上为什么成立，以及用 NumPy 怎样从头实现。从感知机、损失和反向传播讲起，经过优化器、正则化与归一化、CNN、RNN / LSTM / GRU、注意力与 Transformer，再讲自编码器、VAE、GAN 和训练排查。

| 课时 | 讲什么 |
| --- | --- |
| `01_学习地图与前置知识.md` | 深度学习任务定义、训练 / 推理、算法地图。 |
| `02_数学底座.md` | 张量形状、矩阵求导、softmax、交叉熵。 |
| `03_感知机多层网络与激活函数.md` | 感知机、MLP、激活函数。 |
| `04_损失函数与前向传播.md` | MSE、交叉熵、计算图、前向。 |
| `05_反向传播与自动微分.md` | 链式法则、两层网络反向、梯度检查。 |
| `06_优化算法.md` | SGD、Momentum、Adam、学习率。 |
| `07_正则化初始化与归一化.md` | L2、Dropout、He 初始化、BN / LN、残差。 |
| `08_卷积神经网络.md` | 卷积、池化、输出尺寸、im2col。 |
| `09_循环神经网络.md` | 隐藏状态、BPTT、梯度消失 / 爆炸。 |
| `10_LSTM与GRU.md` | 门控、细胞状态、长依赖。 |
| `11_注意力机制与Transformer.md` | 缩放点积注意力、多头、一层 Transformer。 |
| `12_自编码器与变分自编码器.md` | 重建、ELBO、重参数化。 |
| `13_生成对抗网络.md` | 生成器 / 判别器、对抗目标、模式崩溃。 |
| `14_训练工程与评估.md` | 曲线诊断、训练 / 推理模式、调试清单。 |
| `15_练习与检查清单.md` | 手推、重写实现、口述验收。 |

学完应能：手推两层网络反向传播、卷积输出尺寸、LSTM 单步和缩放点积注意力，并用 NumPy 跑通这些最小实现。后面 `llm_principles/` 把注意力和 Transformer 推进到大模型的训练与推理。

---

## 2. 强化学习原理

路径：[`rl_principles/`](rl_principles/README.md)

这一块回答 **强化学习算法怎么工作**。每一课都按三层来写：通俗解释它在干什么，数学上为什么成立，以及用 NumPy 怎样从头实现。从 MDP、回报、贝尔曼方程讲起，经过动态规划、蒙特卡洛、SARSA 与 Q-learning、DQN、REINFORCE、Actor-Critic、PPO、连续控制和离线学习，最后接到 RLHF、DPO 与 GRPO。

| 课时 | 讲什么 |
| --- | --- |
| `01_学习地图与前置知识.md` | 强化学习任务定义、算法地图、前置。 |
| `02_数学底座.md` | 期望、折扣回报、梯度上升。 |
| `03_MDP回报与价值函数.md` | MDP、\(V\)、\(Q\)、贝尔曼方程。 |
| `04_动态规划.md` | 策略评估、策略迭代、价值迭代。 |
| `05_蒙特卡洛方法.md` | 用完整回合回报估计价值。 |
| `06_时序差分SARSA与Qlearning.md` | TD、SARSA、Q-learning、n 步方法。 |
| `07_探索与多臂老虎机.md` | \(\varepsilon\)-greedy、UCB、Thompson 采样。 |
| `08_函数近似与DQN.md` | 价值近似、经验回放、目标网络。 |
| `09_策略梯度与REINFORCE.md` | 策略梯度定理与 REINFORCE。 |
| `10_ActorCritic与优势估计.md` | 演员评论家、优势函数、GAE。 |
| `11_PPO与信任域.md` | 重要性采样比率、TRPO 直觉、PPO 裁剪。 |
| `12_连续控制DDPG_TD3_SAC.md` | 确定性策略、TD3、最大熵 SAC。 |
| `13_基于模型的强化学习.md` | Dyna-Q、规划与 MPC 直觉。 |
| `14_模仿学习与离线强化学习.md` | 行为克隆、分布偏移、离线 Q 的风险。 |
| `15_RLHF_DPO与GRPO.md` | 奖励模型、KL 约束、DPO、GRPO。 |
| `16_练习与检查清单.md` | 手推、重写实现、口述验收。 |

学完应能：讲清每个核心算法的更新目标，手推贝尔曼方程、Q-learning、策略梯度和 PPO 裁剪，并用 NumPy 跑通格子世界、CartPole 和玩具对齐实验。后面 `llm_principles/` 第 7 课的 RLHF / DPO，可以对照本教程第 15 课来读。

---

## 3. LLM 底层原理

路径：[`llm_principles/`](llm_principles/README.md)

这一块回答 **模型内部怎么工作**。从数学底座和神经网络训练讲起，经过 Tokenizer、Attention、Transformer，再讲预训练、后训练、采样、推理服务和能力边界。目标是能把幻觉、上下文窗口、工具调用、温度这些应用层现象还原到机制，而不是只会调 API。

| 课时 | 讲什么 |
| --- | --- |
| `01_学习地图与前置知识.md` | 八层知识地图、训练 / 推理两条路径、必须补齐的数学前置。 |
| `02_神经网络与训练基础.md` | 张量、softmax、交叉熵、反向传播、Adam、残差与归一化。 |
| `03_从语言模型到Attention.md` | n-gram、RNN、seq2seq 瓶颈，以及注意力为什么出现。 |
| `04_Tokenizer与Embedding.md` | BPE、词表、特殊 token、chat template、位置编码。 |
| `05_Transformer架构.md` | 缩放点积注意力、多头、因果掩码、FFN、decoder-only。 |
| `06_预训练与Scaling.md` | 下一词预测、数据质量、缩放定律、并行训练。 |
| `07_后训练与对齐.md` | SFT、RLHF、DPO、安全对齐、工具调用训练、推理模型。 |
| `08_推理生成与采样.md` | 自回归、prefill / decode、KV cache、温度与上下文窗口。 |
| `09_推理加速与服务.md` | FlashAttention、量化、连续批处理、PagedAttention、服务指标。 |
| `10_现代架构变体.md` | GQA、MoE、长上下文、MLA、多模态入口。 |
| `11_能力边界与可解释性.md` | 上下文学习、幻觉、评测、RAG / 工具分别补哪块短板。 |
| `12_练习与检查清单.md` | 手推、读配置、分层判断、口述验收。 |

学完应能：手推注意力，画出一层 Transformer，分清预训练 / SFT / 偏好对齐，并解释 KV cache、采样和幻觉。后面各模块默认把模型当成黑盒；这一块负责打开黑盒。

---

## 4. LangChain / LangGraph 课时

路径：[`langchain_project/`](langchain_project/README.md)

这一块是仓库的底座。用 Python 脚本把 LangChain 1.x 和 LangGraph 的主链路跑通：模型怎么调、工具怎么挂、Agent 怎么循环、知识库怎么检索、复杂流程怎么画成图。默认走根目录 DeepSeek 配置；不少课可以离线跑。

| 部分 | 讲什么 |
| --- | --- |
| `01_basics/` | 环境与生态分工（LangChain / LangGraph / LangSmith），第一次 `create_agent` + `invoke`，观察工具循环。 |
| `02_core/` | 模型调用（invoke / stream / batch）、消息类型、`@tool`、`create_agent` 参数、系统提示词怎么写边界。 |
| `03_capabilities/` | 短期记忆（checkpointer + `thread_id`）、长期记忆 store、结构化输出、流式输出、中间件（重试、错误处理、调用上限）。 |
| `04_rag/` | Document、切块、向量化入库、检索、元数据过滤与查询改写、检索当工具 vs 先检索再生成。默认本地 embedding，便于学流程。 |
| `05_advanced/` | 上下文工程、人工介入（approve / edit / reject）、护栏、可选 MCP 接入、多智能体路由与交接。 |
| `06_langgraph/` | StateGraph、状态与 reducer、节点与条件边、Send / Command、持久化、interrupt 与重试。 |
| `07_engineering/` | LangSmith 追踪、单元测试与集成测试、评估用例，以及 pytest。 |

学完应能：自己组装一个带工具的 Agent，做一套最小 RAG，并用 LangGraph 表达带状态的多步流程。

---

## 5. Agent Skill 教程

路径：[`agent_skill_tutorial/`](agent_skill_tutorial/README.md)

这一块讲 **Skill 是写给 Agent 看的操作手册**：平时只露出名字和简介，遇到相关任务再加载正文。对照公开的 Agent Skills 规范，脚本只用 Python 标准库，离线可跑。

| 课时 | 讲什么 |
| --- | --- |
| `01_什么是agent_skill.md` | Skill 解决什么问题，目录长什么样，和系统提示词、工具怎么分工。 |
| `02_SKILL文件格式.md` | `SKILL.md` = YAML frontmatter + Markdown；`name` / `description` 规则；规范字段和产品特有字段。 |
| `03_写好description.md` | description 决定何时触发；写「做什么 + 什么时候用」；对照故意写坏的反面示例。 |
| `04_渐进式加载.md` | 三层加载：目录 → 正文 → `references/` / `scripts/` / `assets/`。 |
| `05_正文写成可执行步骤.md` | 输入、顺序、分支、完成标准、出错处理、具体示例。 |
| `06_保持skill通用.md` | 模板保持通用，具体实例信息留给调用时提供。 |
| `07_测试与迭代.md` | 「应该触发 / 不应该触发」用例，实际运行后再改。 |
| `08_练习与检查清单.md` | 从零写一个自己的 Skill，并用审查清单过一遍。 |

学完应能：写出合法、能在正确时机触发、步骤可执行的 Skill。后面 Deep Agents 和 Claude Code 都消费同一套 `SKILL.md`。

---

## 6. MCP 协议与动手实验

路径：[`mcp_tutorial/`](mcp_tutorial/README.md)

这一块讲 **MCP（Model Context Protocol）**：把外部数据源和工具用标准协议接到 AI 应用上。Host 管连接和权限，Server 暴露 tools、resources、prompts。实验只用 Python 标准库，不需要先装官方 SDK。语料继续用虚构公司「星河科技」，方便和 GraphRAG / LightRAG 对照。

| 课时 | 讲什么 |
| --- | --- |
| `01_什么是MCP.md` | 协议定位；Host / Client / Server；和本地工具、Skill、CLI 的分工。 |
| `02_架构与生命周期.md` | 两层结构、JSON-RPC、能力协商；握手：`initialize` → `notifications/initialized` → 运行 → 关闭。 |
| `03_三大原语.md` | Tools、Resources、Prompts 分别给谁用，以及 `list` / `call` / `read` / `get`。 |
| `04_传输层.md` | stdio 与 Streamable HTTP；stdio 服务器为什么不能往 stdout 打日志。 |
| `05_最小服务器与客户端.md` | 教学用 stdio 服务器和客户端；协议错误和工具执行错误（`isError`）的差别。 |
| `06_Host如何消费MCP.md` | 接到 Claude Code、LangChain、Deep Agents 时，配置入口和工具如何进入模型。 |
| `07_安全与鉴权.md` | 用户同意、提示注入、本地权限、远程 OAuth。 |
| `08_客户端能力与进阶.md` | Sampling、Roots、Elicitation、通知，以及工具 description 怎么拆。 |
| `09_练习与检查清单.md` | 综合练习：给服务器加一个工具，并按清单审查。 |

学完应能：说清一次 MCP 会话怎么走完，读懂并改一个最小服务器，并知道接到成品 Host 时要注意哪些信任边界。

---

## 7. Deep Agents 知识点

路径：[`deepagents_tutorial/`](deepagents_tutorial/README.md)

这一块讲 **Deep Agents**：面向复杂、多步骤任务的 agent harness。它建立在 LangChain 工具循环和 LangGraph 运行时之上，预先装好虚拟文件系统、上下文压缩、子智能体委派和人工审批。建议先掌握 `langchain_project/` 和 Agent Skill。

| 课时 | 讲什么 |
| --- | --- |
| `01_什么是Deep_Agents.md` | harness 定位；LangChain / LangGraph / Deep Agents 三层分工；执行环境、上下文、委派、控制四层能力。 |
| `02_安装与第一个deep_agent.md` | 安装、模型必须支持 tool calling、`create_deep_agent`、第一次 `invoke`。 |
| `03_模型与核心参数.md` | 模型字符串与模型实例、`create_deep_agent` 主要参数、结构化输出。 |
| `04_工具与执行环境.md` | 自定义工具、MCP、内置文件系统工具（读、写、搜、执行）、流式输出。 |
| `05_后端权限与沙箱.md` | Backend 类型、路径权限（allow / deny / interrupt）、沙箱与解释器。 |
| `06_Skills与Memory.md` | Skills 按需加载；`AGENTS.md` 跨会话记忆；智能体级 vs 用户级记忆。 |
| `07_上下文工程.md` | 输入上下文、运行时 context、大结果卸载、自动摘要、检索接入方式。 |
| `08_子智能体与任务规划.md` | `task` 委派、同步 / 异步子智能体、`write_todos` 任务清单。 |
| `09_人工介入与流式输出.md` | `interrupt_on` 四种决策、子图流式、评分量表迭代。 |
| `10_中间件容错与生产.md` | 默认中间件栈、重试 / 回退 / 限流、上线时的 `thread_id` 与记忆作用域。 |
| `11_练习与检查清单.md` | 综合练习与上线前审查清单。 |

学完应能：判断什么时候用 Deep Agents 而不是手写 LangGraph，并说清长任务里上下文、委派、审批怎么配。

---

## 8. Claude Code 设计思想

路径：[`claude_code_tutorial/`](claude_code_tutorial/README.md)

这一块讲 **Claude Code**：面向软件开发的编码智能体外壳。模型负责推理，工具负责行动，外壳负责给模型工具、管理上下文、执行权限。重点是设计思想，方便和 Deep Agents 对照：一个是成品编码产品，一个是可组装的 Python harness。

| 课时 | 讲什么 |
| --- | --- |
| `01_什么是Claude_Code.md` | harness 定位；模型 / 工具 / 外壳三层；和本仓库其他教程的对应关系。 |
| `02_安装与第一次会话.md` | 安装、登录、第一次提问、常用命令。 |
| `03_核心循环与工具.md` | 收集上下文 → 行动 → 验证；内置工具分类；给它一个可运行的检查。 |
| `04_上下文窗口.md` | 启动加载、按需加载、自动压缩、`/context`。 |
| `05_记忆CLAUDE.md与规则.md` | `CLAUDE.md` 分层、auto memory、`.claude/rules/`。 |
| `06_Skills.md` | 渐进式加载；事实进记忆、流程进 Skills。 |
| `07_子智能体与并行.md` | 内置 / 自定义子智能体、worktree、后台会话。 |
| `08_权限与沙箱.md` | 权限模式、allow / ask / deny、Bash 沙箱、checkpoints。 |
| `09_Hooks与确定性规则.md` | 非确定指令 vs 确定配置；Hooks 生命周期；Stop hook。 |
| `10_MCP插件与扩展.md` | 何时用 CLI、何时用 MCP；Plugin 打包扩展。 |
| `11_会话配置与Agent_SDK.md` | 会话 resume / fork、settings 作用域、`claude -p`、Agent SDK。 |
| `12_练习与检查清单.md` | 综合练习与审查清单。 |

学完应能：把事实写进 `CLAUDE.md`，把流程写进 Skills，把绝不能破的规则写成 hook 或 deny，并说清权限为什么由外壳执行。

---

## 9. GraphRAG 最小实验

路径：[`graphrag_tutorial/`](graphrag_tutorial/README.md)

这一块用可离线的小实验把 GraphRAG 的关键步骤跑通。对齐的是方法（TextUnit、实体、关系、社区、Local / Global Search），简化的是工程：索引用人工对齐的种子图，不跑官方完整流水线。建议先完成 `langchain_project/04_rag/`。

样例是虚构公司「星河科技」的 5 篇内部资料。多跳问题（例如「酒店查询失败后切换备用供应商该由谁批准」）需要把故障、供应商、紧急采购、审批人连起来，单靠原文 top-k 很容易只拿到故障经过。

| 课时 | 讲什么 |
| --- | --- |
| `01_什么是graphrag.md` | 经典 RAG 擅长什么、哪类问题会吃力；GraphRAG 多出来的索引产物。 |
| `02_建图与索引产物.md` | 跑建索引实验，认识索引里的表。 |
| `03_检索模式与对比.md` | Local Search、Global Search，对照向量检索在多跳题和全局题上的差别。 |
| `04_练习与检查清单.md` | 改图、改问题，确认自己真的掌握。 |

学完应能：说清 GraphRAG 补的是哪类问题，并看懂索引产物和两种检索模式各自取什么。

---

## 10. LightRAG 中文课时

路径：[`lightrag_tutorial/`](lightrag_tutorial/README.md)

这一块用 **真实的 LightRAG SDK**，把图谱 RAG 从建索引跑到查询、检查存储和增量更新。语料仍是「星河科技」，方便和 GraphRAG 最小实验对照：那边用种子图讲方法，这里会真正调用 LLM 抽取实体关系。需要根目录 `.env` 和本地 Embedding。

| 课时 | 讲什么 |
| --- | --- |
| `01_什么是lightrag.md` | 经典 RAG、GraphRAG、LightRAG 各自检索什么；LightRAG 的双层结构：知识图谱 + 向量。 |
| `02_安装与第一次问答.md` | 检查环境、建索引、完成第一次问答。建索引会按文本块做实体关系抽取，最耗时。 |
| `03_索引产物.md` | 打开 `rag_storage/`，认识四类存储。 |
| `04_查询模式.md` | 对比 naive / local / global / mix。 |
| `05_更新删除与存储.md` | 增量插入、按文档删除、生产环境存储怎么选。 |
| `06_练习与检查清单.md` | 改语料、改问题，确认自己真的掌握。 |

学完应能：独立跑通 LightRAG 的建库、查询和更新，并说清它和 GraphRAG 实验各自扮演什么角色。

---

## 11. 高级 AI Agent 架构师面试整理

路径：[`面试整理/`](面试整理/README.md)

这一块按岗位 JD 拆成专题问答。每题给出考查点、参考答案、加分点、常见追问。答案按架构师口述来写：先给结论，再补落地细节。前面各模块的实验可以当作「学习项目」例子。

| 专题 | 讲什么 |
| --- | --- |
| `01_岗位解读与开场.md` | 自我介绍、项目深挖、为什么匹配这个岗。 |
| `02_语言与系统设计.md` | Java / Go / Python、系统设计基本功。 |
| `03_分布式与中间件.md` | 微服务、缓存、MQ、数据库、ES、Docker、高可用。 |
| `04_LLM_Prompt_FunctionCalling.md` | LLM 体系、Prompt、Function Calling、评测、模型服务。 |
| `05_RAG与向量检索.md` | RAG、切分、混合检索、重排、GraphRAG、评测。 |
| `06_MCP与工具安全.md` | MCP 协议、工具设计、注入与权限。 |
| `07_Agent框架对比.md` | LangChain、LangGraph、Deep Agents、AgentScope。 |
| `08_Agent内核与多Agent.md` | 推理循环、记忆、工作流、任务调度、多 Agent。 |
| `09_平台工程可观测与安全.md` | 监控追踪、灰度、权限、异常恢复、发布。 |
| `10_系统设计场景题.md` | 现场设计题：Agent 平台、知识库、多 Agent 协作。 |
| `11_模拟面试与自检清单.md` | 一轮完整模拟、答题清单、不会时怎么答。 |

建议按「先能讲清楚 Agent 主线，再补框架 / MCP / RAG，再补工程底座，最后做系统设计」来排。目录里的 `README.md` 写了 5 天复习路径。

---

## 各模块怎么互相衔接

- `ml_principles/` 解释经典算法如何用损失和梯度从数据里学规律；`dl_principles/` 把同一套思想推进到多层网络、CNN、RNN 和注意力；`llm_principles/` 再推进到 Transformer 和大模型训练推理。
- `rl_principles/` 解释没有逐步标签、只有延迟奖励时，策略怎样被改出来；`llm_principles/` 第 7 课的 RLHF / DPO 是这条线在大模型对齐上的用法。
- `llm_principles/` 解释模型如何预测下一个 token；后面所有模块都建立在这个黑盒之上。
- LangChain 的工具循环，是后面 Skill、MCP、Deep Agents、Claude Code 的共同内核。
- Skill 管「这类任务怎么做」；MCP 管「能连到哪个外部系统」。
- Deep Agents 和 Claude Code 都是 harness：前者可在 Python 里组装，后者是成品编码外壳。
- GraphRAG 实验讲检索方法；LightRAG 课时用真实 SDK 把同一套星河科技语料跑起来。
- 面试整理把上面这些收成口述题和系统设计题。

进入某个目录后，先读该目录的 `README.md`，里面有依赖、运行命令和更细的知识点对照表。
