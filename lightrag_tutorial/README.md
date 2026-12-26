# LightRAG 中文课时

本目录用真实的 LightRAG SDK，把图谱 RAG 从建索引跑到查询、检查和增量更新。语料继续使用虚构公司「星河科技」，方便和 `graphrag_tutorial/` 对照。

学之前建议先完成：

- `langchain_project/04_rag/`：经典 RAG 链路
- `graphrag_tutorial/`：实体、关系、Local / Global 的最小直觉

和 GraphRAG 最小实验的差别：那边用种子图讲方法；这里会真正调用 LLM 抽取实体关系，并使用 LightRAG 自己的存储与查询模式。

## 样例在讲什么

| 文档 | 主要内容 |
| --- | --- |
| `01_组织架构.txt` | 部门与人员，赵敏是采购部经理 |
| `02_系统与供应商.txt` | 星河差旅系统、云栈科技、途安信息 |
| `03_故障记录.txt` | 酒店查询失败，临时切换到途安信息，属于紧急采购 |
| `04_采购政策.txt` | 紧急采购由赵敏批准 |
| `05_差旅报销.txt` | 一线城市住宿上限 600 元 |

多跳问题「酒店查询失败后切换备用供应商该由谁批准」需要把故障、供应商、紧急采购、赵敏连起来。

## 环境

- Python 3.11+
- 父目录 `.env` 中的 `LLM_MODEL` / `LLM_API_KEY` / `LLM_API_BASE`（与现有 DeepSeek 配置相同）
- 本地 Embedding：`BAAI/bge-small-zh-v1.5`（本机 HuggingFace 缓存；也可用 `LIGHTRAG_EMBEDDING_PATH` 指定目录）

安装：

```powershell
python -m pip install -r requirements.txt
```

密钥只放 `.env`，不要写进代码。

## 怎么运行

在 `lightrag_tutorial/` 目录下：

```text
python scripts/01_env_check.py
python scripts/02_build_index.py
python scripts/03_inspect_storage.py
python scripts/04_query_modes.py
python scripts/05_inspect_context.py
python scripts/06_update_and_delete.py
```

一次跑完：

```text
python scripts/run_all.py
```

`01` 和 `03` 不调用 LLM。`02` 会按文本块做实体关系抽取，是整套课时里最耗时、也最耗额度的一步。索引写在 `rag_storage/`，已加入 `.gitignore`。

## 建议顺序

| 顺序 | 文件 | 做什么 |
| --- | --- | --- |
| 1 | [01_什么是lightrag.md](01_什么是lightrag.md) | 对照经典 RAG 和 GraphRAG，理解 LightRAG 补的是哪一层 |
| 2 | [02_安装与第一次问答.md](02_安装与第一次问答.md) | 检查环境，建索引，完成第一次问答 |
| 3 | [03_索引产物.md](03_索引产物.md) | 打开 `rag_storage/`，认识四类存储 |
| 4 | [04_查询模式.md](04_查询模式.md) | 对比 naive / local / global / mix |
| 5 | [05_更新删除与存储.md](05_更新删除与存储.md) | 增量插入、按文档删除、生产存储怎么选 |
| 6 | [06_练习与检查清单.md](06_练习与检查清单.md) | 改语料、改问题，确认自己真的掌握 |

每一课的结构相同：本课目标 → 讲解 → 动手 → 小结 → 小练习。

## 目录

- `data/docs/` 初始样例原文
- `data/extra/` 增量更新用的补充文档
- `common/` 环境、模型、LightRAG 会话
- `scripts/` 六个实验
- `rag_storage/` 运行实验 2 后生成
