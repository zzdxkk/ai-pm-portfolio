# -*- coding: utf-8 -*-
"""GEO 效能评估原型：统计品牌在模拟 AI 引擎答案中的提及、位置、覆盖与正向表现。

样例数据在 app/data/mentions.csv；指标口径见 docs/03-GEO效能评估体系.md。
"""
import csv
import os
from collections import defaultdict

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(BASE, "app", "data", "mentions.csv")
OUT = os.path.join(BASE, "out")

WEIGHTS = {"mention": 0.35, "first": 0.25, "coverage": 0.20, "positive": 0.20}


def load_rows():
    with open(DATA, encoding="utf-8") as f:
        return list(csv.DictReader(f))


def evaluate(rows):
    by_brand = defaultdict(list)
    for r in rows:
        by_brand[r["brand"]].append(r)

    result = {}
    for brand, items in by_brand.items():
        total = len(items)
        mentioned = [r for r in items if r["mentioned"] == "1"]
        m = len(mentioned)
        mention_rate = m / total if total else 0.0
        first_rate = sum(1 for r in mentioned if r["position"] == "1") / m if m else 0.0
        avg_pos = sum(int(r["position"]) for r in mentioned) / m if m else 0.0
        coverage = sum(1 for r in mentioned if r["product_covered"] == "1") / m if m else 0.0
        positive = sum(1 for r in mentioned if int(r["sentiment"]) > 0) / m if m else 0.0
        score = 100 * (WEIGHTS["mention"] * mention_rate
                       + WEIGHTS["first"] * first_rate
                       + WEIGHTS["coverage"] * coverage
                       + WEIGHTS["positive"] * positive)
        result[brand] = {
            "total": total, "mentioned": m,
            "mention_rate": mention_rate, "first_rate": first_rate,
            "avg_pos": avg_pos, "coverage": coverage, "positive": positive,
            "score": round(score, 1),
        }
    return result


def main():
    rows = load_rows()
    result = evaluate(rows)
    ranked = sorted(result.items(), key=lambda kv: kv[1]["score"], reverse=True)

    os.makedirs(OUT, exist_ok=True)
    lines = ["# GEO 效能评估原型 · 运行报告", "",
             "| 品牌 | 采样数 | 提及数 | 提及率 | 首段提及率 | 平均位置 | 产品覆盖度 | 正向率 | GEO 综合分 |",
             "|---|---|---|---|---|---|---|---|---|"]
    for brand, m in ranked:
        lines.append(
            f"| {brand} | {m['total']} | {m['mentioned']} | {m['mention_rate']:.0%} | "
            f"{m['first_rate']:.0%} | {m['avg_pos']:.1f} | {m['coverage']:.0%} | "
            f"{m['positive']:.0%} | {m['score']} |"
        )

    lines += ["", "## 差距观察（样例）", ""]
    for brand, m in result.items():
        gaps = []
        if m["mention_rate"] < 0.7:
            gaps.append("提及率偏低，需补充可被引用的结构化内容")
        if m["first_rate"] < 0.4:
            gaps.append("首段出现少，内容权威性与相关性待加强")
        if m["coverage"] < 0.6:
            gaps.append("产品信息覆盖不足，需补品类/规格/场景描述")
        lines.append(f"- **{brand}**：" + ("；".join(gaps) if gaps else "各项指标相对均衡，保持监测"))

    lines += ["", "## 口径说明", "",
              "- 位置：1=首段直接推荐，2=次段/对比，3=仅列举，0=未提及；未提及不计入平均位置。",
              "- 综合分 = 100×(0.35×提及率 + 0.25×首段率 + 0.20×覆盖度 + 0.20×正向率)。",
              "- 数据为人工构造的模拟回答片段，样本量有限，只用于演示评估口径；正式评估需扩大采样并人工复核。"]

    with open(os.path.join(OUT, "geo_report.md"), "w", encoding="utf-8") as f:
        f.write("\n".join(lines))

    for brand, m in ranked:
        print(f"{brand}: GEO {m['score']}，提及率 {m['mention_rate']:.0%}，首段率 {m['first_rate']:.0%}")


if __name__ == "__main__":
    main()
