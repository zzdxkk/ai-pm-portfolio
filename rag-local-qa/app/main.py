# -*- coding: utf-8 -*-
"""本地离线 RAG 问答原型：语料切片 + BM25 召回 + 阈值/重合度闸门 + 引用溯源。

样例数据在 app/data/，所有指标在自建样例上算出。断网可跑。
"""
import csv
import math
import os
import re
from collections import Counter

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(BASE, "app", "data")
OUT = os.path.join(BASE, "out")

SCORE_THRESHOLD = 1.2      # BM25 分数闸门
OVERLAP_MIN = 0.12         # 实词重合度闸门
K1, B = 1.5, 0.75


def tokenize(text: str):
    """英文/数字按词切，中文按字 bigram 切；统一小写。"""
    text = text.lower()
    tokens = re.findall(r"[a-z0-9]+", text)
    chinese = re.findall(r"[\u4e00-\u9fff]+", text)
    for seg in chinese:
        if len(seg) == 1:
            tokens.append(seg)
        else:
            tokens.extend(seg[i:i + 2] for i in range(len(seg) - 1))
    return tokens


def load_kb():
    kb = []
    with open(os.path.join(DATA, "kb.csv"), encoding="utf-8") as f:
        for row in csv.DictReader(f):
            toks = tokenize(row["topic"] + " " + row["answer"])
            kb.append({**row, "tokens": toks, "tf": Counter(toks)})
    return kb


def idf_map(kb):
    n = len(kb)
    df = Counter()
    for item in kb:
        for t in set(item["tokens"]):
            df[t] += 1
    return {t: math.log(1 + (n - c + 0.5) / (c + 0.5)) for t, c in df.items()}


def bm25_score(q_tokens, entry, idf, avg_len):
    if not q_tokens:
        return 0.0
    score = 0.0
    for t in q_tokens:
        if t not in entry["tf"]:
            continue
        tf = entry["tf"][t]
        norm = 1 - B + B * len(entry["tokens"]) / avg_len
        score += idf.get(t, 0.0) * (tf * (K1 + 1)) / (tf + K1 * norm)
    return score


def overlap(q_tokens, entry):
    if not q_tokens:
        return 0.0
    hit = sum(1 for t in q_tokens if t in set(entry["tokens"]))
    return hit / len(q_tokens)


def answer(question, kb, idf):
    q_tokens = tokenize(question)
    avg_len = sum(len(e["tokens"]) for e in kb) / len(kb)
    ranked = sorted(
        ((bm25_score(q_tokens, e, idf, avg_len), overlap(q_tokens, e), e) for e in kb),
        key=lambda x: (x[0], x[1]),
        reverse=True,
    )
    score, ov, best = ranked[0]
    if score >= SCORE_THRESHOLD and ov >= OVERLAP_MIN:
        return {
            "hit": True,
            "answer": best["answer"],
            "source": best["source"],
            "topic": best["topic"],
            "score": round(score, 2),
            "overlap": round(ov, 2),
        }
    return {"hit": False, "answer": "知识库未覆盖该问题，建议转人工核实。", "source": "", "topic": "",
            "score": round(score, 2), "overlap": round(ov, 2)}


def main():
    global kb
    kb = load_kb()
    idf = idf_map(kb)

    rows = []
    with open(os.path.join(DATA, "questions.csv"), encoding="utf-8") as f:
        rows = list(csv.DictReader(f))

    results = []
    for r in rows:
        res = answer(r["question"], kb, idf)
        results.append({**r, **res})

    should_answer = [x for x in results if x["expect"] == "answer"]
    should_abstain = [x for x in results if x["expect"] == "abstain"]
    hit_ok = sum(1 for x in should_answer if x["hit"])
    abstain_ok = sum(1 for x in should_abstain if not x["hit"])
    false_answer = sum(1 for x in should_abstain if x["hit"])
    false_abstain = sum(1 for x in should_answer if not x["hit"])

    os.makedirs(OUT, exist_ok=True)
    lines = ["# 本地 RAG 问答原型 · 运行报告", ""]
    lines += [f"- 应答问题：{len(should_answer)}，正确命中：{hit_ok}",
              f"- 应拒答问题：{len(should_abstain)}，正确拒答：{abstain_ok}",
              f"- 误答（域外问题被当成有依据）：{false_answer}",
              f"- 误拒（有依据问题被拒掉）：{false_abstain}", ""]
    lines += ["## 逐条样例", ""]
    for x in results:
        verdict = "命中" if x["hit"] else "拒答"
        lines.append(f"**Q：{x['question']}**（预期：{x['expect']}，判定：{verdict}）")
        lines.append(f"- 分数 {x['score']}，重合度 {x['overlap']}")
        if x["hit"]:
            lines.append(f"- 答案：{x['answer']}")
            lines.append(f"- 出处：{x['source']}")
        else:
            lines.append(f"- 应答：{x['answer']}")
        lines.append("")
    lines += ["## 口径说明", "",
              "- 召回采用简化 BM25；闸门为分数阈值与实词重合度双条件。",
              "- 所有问答与语料为自建样例，样本量小；接入真实语料与向量检索后阈值需重测。",
              "- 答案必须带出处；无依据即拒答，不做猜测性补充。"]

    with open(os.path.join(OUT, "report.md"), "w", encoding="utf-8") as f:
        f.write("\n".join(lines))

    print(f"命中 {hit_ok}/{len(should_answer)}，拒答 {abstain_ok}/{len(should_abstain)}，"
          f"误答 {false_answer}，误拒 {false_abstain}")


if __name__ == "__main__":
    main()
