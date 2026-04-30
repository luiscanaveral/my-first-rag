# evaluate.py
import json
import pickle

import faiss
from sentence_transformers import SentenceTransformer

from common._konstants import *


def load_index():
    index = faiss.read_index(INDEX_PATH)
    with open(META_PATH, "rb") as f:
        meta = pickle.load(f)
    model = SentenceTransformer(MODEL_NAME)
    return index, meta, model


def evaluate(qa_pairs, k=5):
    index, meta, model = load_index()
    total = len(qa_pairs)
    hits = 0
    rr_sum = 0.0

    for q in qa_pairs:
        query = q["question"]
        gold_source = q["expected_source"]

        qv = model.encode([query], convert_to_numpy=True)
        D, I = index.search(qv, k)

        found = False
        print(f"\n🔎 Q: {query}")
        print(f"Expected source: {gold_source}")

        # Show retrieved results
        for rank, idx in enumerate(I[0], start=1):
            src = meta["metas"][idx]["source"]
            chunk = meta["chunks"][idx][:120].replace("\n", " ") + "..."
            marker = "✅" if src == gold_source else " "
            print(f" {marker} Rank {rank}: {src} | {chunk}")

            if not found and src == gold_source:
                hits += 1
                rr_sum += 1.0 / rank
                found = True

        if not found:
            print(" ❌ Correct source NOT found in top-k")

    recall = hits / total
    mrr = rr_sum / total
    return {"recall@k": recall, "mrr": mrr}


if __name__ == "__main__":
    with open(QA_FILE, "r", encoding="utf-8") as f:
        qa_pairs = json.load(f)

    metrics = evaluate(qa_pairs, k=5)
    print("\n=== Evaluation Results ===")
    print(f"Recall@5: {metrics['recall@k']:.2f}")
    print(f"MRR: {metrics['mrr']:.2f}")
