import json
import os

import chromadb

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CHROMA_DIR = os.path.join(BASE, "chroma_db")
QUESTIONS = os.path.join(BASE, "data", "eval_questions.json")


def first_hit_rank(docs, keywords):
    """返回第一个命中关键词的文档名次（1-based），没命中返回 None"""
    for i, d in enumerate(docs, 1):
        if any(kw in d for kw in keywords):
            return i
    return None


def main():
    client = chromadb.PersistentClient(path=CHROMA_DIR)
    col = client.get_collection("knowledge_base")
    cases = json.load(open(QUESTIONS, encoding="utf-8"))

    ranks = []
    for c in cases:
        res = col.query(query_texts=[c["query"]], n_results=5)
        docs = res["documents"][0] if res["documents"] else []
        ranks.append(first_hit_rank(docs, c["expected_keywords"]))

    n = len(cases)
    top1 = sum(1 for r in ranks if r == 1) / n
    top3 = sum(1 for r in ranks if r and r <= 3) / n
    mrr = sum((1 / r) for r in ranks if r) / n
    print(f"Top-1: {top1:.0%}   Top-3: {top3:.0%}   MRR: {mrr:.3f}")
    for c, r in zip(cases, ranks):
        print(("✅" if r and r <= 3 else "❌"), f"rank={r}", c["query"])

    out = os.path.join(BASE, "docs", "eval_baseline.json")
    json.dump({"top1": top1, "top3": top3, "mrr": mrr,
               "details": [{"query": c["query"], "rank": r} for c, r in zip(cases, ranks)]},
              open(out, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
    print(f"已写入 {out}")


if __name__ == "__main__":
    main()
