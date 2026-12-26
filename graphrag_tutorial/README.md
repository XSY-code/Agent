# GraphRAG 最小实验

本目录用一套可离线运行的小实验，把 GraphRAG 的关键步骤跑通：先看索引产物，再对比向量检索和 Local / Global Search。

它和 Microsoft 官方 `graphrag` 库的关系是：

- **对齐的是方法**：TextUnit、实体、关系、社区、社区报告、Local Search、Global Search。
- **简化的是工程**：索引用人工对齐的种子图，不调用官方完整流水线，也不做 Leiden 大规模聚类。这样你可以先看懂检索为什么有效，再去跑官方库。

学之前建议先完成 `langchain_project/04_rag/`。

## 样例在讲什么

语料是虚构公司「星河科技」的 5 篇内部资料，信息分散在不同文档里：

| 文档 | 主要内容 |
| --- | --- |
| `01_组织架构.txt` | 部门与人员，赵敏是采购部经理 |
| `02_系统与供应商.txt` | 星河差旅系统、云栈科技、途安信息 |
| `03_故障记录.txt` | 酒店查询失败，临时切换到途安信息，属于紧急采购 |
| `04_采购政策.txt` | 紧急采购由赵敏批准 |
| `05_差旅报销.txt` | 一线城市住宿上限 600 元 |

多跳问题「酒店查询失败后切换备用供应商该由谁批准」需要把故障、供应商、紧急采购、赵敏连起来。单靠原文 top-k，很容易只拿到故障经过。

## 怎么运行

在 `graphrag_tutorial/` 目录下：

```text
python scripts/01_build_index.py
python scripts/02_inspect_index.py
python scripts/03_local_search.py
python scripts/04_compare_retrieve.py
```

一次跑完：

```text
python scripts/run_all.py
```

以上脚本默认离线。`04_compare_retrieve.py` 若检测到父目录 `.env` 里的 `LLM_MODEL` / `LLM_API_KEY` / `LLM_API_BASE`，会额外让模型根据两种上下文作答。

## 建议顺序

| 顺序 | 文件 | 做什么 |
| --- | --- | --- |
| 1 | [01_什么是graphrag.md](01_什么是graphrag.md) | 对照经典 RAG，理解 GraphRAG 补的是哪类问题 |
| 2 | [02_建图与索引产物.md](02_建图与索引产物.md) | 跑实验 1、2，认识索引里的表 |
| 3 | [03_检索模式与对比.md](03_检索模式与对比.md) | 跑实验 3、4，看多跳和全局题的差别 |
| 4 | [04_练习与检查清单.md](04_练习与检查清单.md) | 改图、改问题，确认自己真的掌握 |

## 目录

- `data/docs/` 样例原文
- `common/` 种子图、索引、检索
- `scripts/` 四个实验
- `index/graph_index.json` 运行实验 1 后生成
