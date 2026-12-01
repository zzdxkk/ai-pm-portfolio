# 多 Agent 任务编排原型 · 运行报告

- 任务总数：10，成功分派：10
- SLA 超时任务：3

## 各 Agent 处理量

| Agent | 参与任务数 |
|---|---|
| 检索Agent | 7 |
| 跟进Agent | 5 |
| 审核Agent | 5 |

## 任务交接链与 SLA

| 任务 | 类型 | 优先级 | 交接链 | 已耗时/h | SLA/h | 状态 |
|---|---|---|---|---|---|---|
| T1 | inquiry | high | 检索Agent → 跟进Agent | 2 | 4 | 按时 |
| T2 | inquiry | high | 检索Agent → 跟进Agent | 6 | 4 | 超时 |
| T3 | content | med | 检索Agent → 审核Agent | 10 | 24 | 按时 |
| T4 | audit | high | 审核Agent | 1 | 4 | 按时 |
| T5 | data | low | 跟进Agent | 80 | 72 | 超时 |
| T6 | content | low | 检索Agent → 审核Agent | 30 | 72 | 按时 |
| T7 | inquiry | med | 检索Agent → 跟进Agent | 20 | 24 | 按时 |
| T8 | audit | med | 审核Agent | 30 | 24 | 超时 |
| T9 | content | high | 检索Agent → 审核Agent | 3 | 4 | 按时 |
| T10 | inquiry | low | 检索Agent → 跟进Agent | 70 | 72 | 按时 |

## 超时清单

- T2（inquiry/high）：已耗时 6h，SLA 4h，需人工介入跟进。
- T5（data/low）：已耗时 80h，SLA 72h，需人工介入跟进。
- T8（audit/med）：已耗时 30h，SLA 24h，需人工介入跟进。

## 口径说明

- 路由为确定性规则；真实环境中模型置信度不足或两次退回的任务转人工。
- 已耗时与 SLA 为样例数据，用于演示 SLA 监控口径；上线后需用真实工单校准时限。
- 每个环节的处理结论与时间均留痕，交接链可追溯。