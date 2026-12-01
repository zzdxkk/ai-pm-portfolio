# -*- coding: utf-8 -*-
"""多 Agent 任务编排原型：按类型路由到检索/审核/跟进 Agent，记录交接链与 SLA。

样例数据在 app/data/tasks.csv；架构说明见 docs/02-智能体协同架构.md。
"""
import csv
import os
from collections import Counter, defaultdict

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(BASE, "app", "data", "tasks.csv")
OUT = os.path.join(BASE, "out")

ROUTING = {
    "audit": ["审核Agent"],
    "inquiry": ["检索Agent", "跟进Agent"],
    "content": ["检索Agent", "审核Agent"],
    "data": ["跟进Agent"],
}


def load_tasks():
    with open(DATA, encoding="utf-8") as f:
        return list(csv.DictReader(f))


def route(task):
    return ROUTING.get(task["type"], ["跟进Agent"])


def process(tasks):
    processed = []
    for t in tasks:
        chain = route(t)
        elapsed = float(t["elapsed_hours"])
        sla = float(t["sla_hours"])
        overdue = elapsed > sla
        processed.append({**t, "chain": chain, "overdue": overdue,
                          "elapsed": elapsed, "sla": sla})
    return processed


def main():
    tasks = load_tasks()
    processed = process(tasks)

    agent_load = Counter()
    for p in processed:
        for a in p["chain"]:
            agent_load[a] += 1

    overdue = [p for p in processed if p["overdue"]]
    routed = sum(1 for p in processed if p["chain"])

    os.makedirs(OUT, exist_ok=True)
    lines = ["# 多 Agent 任务编排原型 · 运行报告", "",
             f"- 任务总数：{len(processed)}，成功分派：{routed}",
             f"- SLA 超时任务：{len(overdue)}", ""]
    lines += ["## 各 Agent 处理量", "", "| Agent | 参与任务数 |", "|---|---|"]
    for agent, n in agent_load.most_common():
        lines.append(f"| {agent} | {n} |")

    lines += ["", "## 任务交接链与 SLA", "",
              "| 任务 | 类型 | 优先级 | 交接链 | 已耗时/h | SLA/h | 状态 |",
              "|---|---|---|---|---|---|---|"]
    for p in processed:
        status = "超时" if p["overdue"] else "按时"
        lines.append(f"| {p['id']} | {p['type']} | {p['priority']} | "
                     f"{' → '.join(p['chain'])} | {p['elapsed']:g} | {p['sla']:g} | {status} |")

    lines += ["", "## 超时清单", ""]
    if overdue:
        for p in overdue:
            lines.append(f"- {p['id']}（{p['type']}/{p['priority']}）：已耗时 {p['elapsed']:g}h，"
                         f"SLA {p['sla']:g}h，需人工介入跟进。")
    else:
        lines.append("- 无超时任务。")

    lines += ["", "## 口径说明", "",
              "- 路由为确定性规则；真实环境中模型置信度不足或两次退回的任务转人工。",
              "- 已耗时与 SLA 为样例数据，用于演示 SLA 监控口径；上线后需用真实工单校准时限。",
              "- 每个环节的处理结论与时间均留痕，交接链可追溯。"]

    with open(os.path.join(OUT, "orchestration_report.md"), "w", encoding="utf-8") as f:
        f.write("\n".join(lines))

    print(f"分派 {routed}/{len(processed)}，超时 {len(overdue)}，Agent 负载 {dict(agent_load)}")


if __name__ == "__main__":
    main()
