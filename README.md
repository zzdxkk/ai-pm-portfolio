# AI 产品经理作品集 · B2B AI 搜索 / 智能体协同 / GEO 评估

面向 B 端 AI 产品经理岗位的一套自证原型：不是线上产品，而是三个能在本机离线跑起来的小工具，加三份产品文档，用来回答一个问题——**AI 产品经理的规划、拆解、评估和落地跟进，具体长什么样。**

全部使用 Python 3.10+ 标准库，不联网、不依赖外部模型权重；样例数据在 `app/data/` 目录，所有准确率/评分都在自建样例上算出，口径写在各报告里。

## 与岗位 JD 的对应

| JD 职责 / 要求 | 对应作品 | 证明的能力 |
|---|---|---|
| 制定 AI 流量增长长期产品路线图，结合趋势与客户需求定义功能优先级 | `docs/01-产品路线图与优先级.md` | 需求拆解、RICE 优先级排序、路线图分阶段、北极星与护栏指标定义 |
| AI 智能体协同生态架构，推动“AI 引擎+智能体协同”底座升级 | `agent-orchestration/` + `docs/02-智能体协同架构.md` | 多角色 Agent 分工、任务路由与交接链、SLA 跟进、交付标准定义 |
| 协同技术团队推动模型开发、数据分析与本地化资源整合 | `rag-local-qa/` | 本地语料切片、召回排序、引用溯源、拒答边界、离线可用 |
| 基于 AI 能力推动语义模型开发与本地化资源整合 | `rag-local-qa/` | 分词、同义词表、阈值与闸门设计、badcase 回流思路 |
| 建立 GEO 效能评估体系，持续监控 GEO 能力构建 | `geo-eval/` + `docs/03-GEO效能评估体系.md` | 指标定义、口径、采样方法、评分归一化、改进动作映射 |
| 熟悉主流 AI 引擎内容抓取与排序逻辑，理解 RAG 机制 | 三个原型 + `docs/02`、`docs/03` | 检索排序原理、引用与位置权重、RAG 链路边界 |

## 目录

```
ai-pm-portfolio/
├── README.md
├── docs/
│   ├── 01-产品路线图与优先级.md
│   ├── 02-智能体协同架构.md
│   └── 03-GEO效能评估体系.md
├── rag-local-qa/            # 本地离线 RAG 问答原型
│   ├── app/main.py
│   ├── app/data/{kb,questions}.csv
│   ├── tests/
│   └── out/report.md
├── geo-eval/                # GEO（生成式引擎优化）效能评估原型
│   ├── app/main.py
│   ├── app/data/mentions.csv
│   ├── tests/
│   └── out/geo_report.md
├── agent-orchestration/     # 多 Agent 任务编排与 SLA 跟进原型
│   ├── app/main.py
│   ├── app/data/tasks.csv
│   ├── tests/
│   └── out/orchestration_report.md
└── tools/smoke.py           # 一键跑三套测试 + 程序 + 关键数字校验
```

## 怎么跑

```bash
# 单个原型
cd rag-local-qa && python3 app/main.py
cd geo-eval && python3 app/main.py
cd agent-orchestration && python3 app/main.py

# 一键自检（测试 + 程序 + 数字核对）
python3 tools/smoke.py

# 测试
python3 -m unittest discover -s rag-local-qa/tests
python3 -m unittest discover -s geo-eval/tests
python3 -m unittest discover -s agent-orchestration/tests
```

## 诚实声明

- 语料、问题、AI 引擎回答片段、任务工单均为自建样例数据，不含任何真实客户信息或线上业务数据。
- 检索与评分为规则/统计实现，用于演示产品逻辑与评估口径；接真实大模型、向量库和线上数据时，阈值与指标必须重测。
- 未包含：真实模型微调、线上 A/B 实验、合规审计结论。这些在真实交付中需另行补全。
