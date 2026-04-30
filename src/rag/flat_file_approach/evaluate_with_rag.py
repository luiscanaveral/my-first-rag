# evaluate.py
import csv
import json
import pickle

import faiss
from search_and_rag import answer_rag
from sentence_transformers import SentenceTransformer, util

from common._konstants import *


def load_index():
    index = faiss.read_index(INDEX_PATH)
    with open(META_PATH, "rb") as f:
        meta = pickle.load(f)
    model = SentenceTransformer(MODEL_NAME)
    return index, meta, model


def semantic_score(answer, gold_text, model):
    """Compute cosine similarity between answer and gold source text."""
    emb_answer = model.encode(answer, convert_to_tensor=True)
    emb_gold = model.encode(gold_text, convert_to_tensor=True)
    sim = util.cos_sim(emb_answer, emb_gold).item()
    return sim


def evaluate(qa_pairs, k=5, threshold=0.6, csv_file=CSV_FILE):
    index, meta, model = load_index()
    total = len(qa_pairs)
    hits = 0
    rr_sum = 0.0
    correct_answers = 0
    results = []

    for q in qa_pairs:
        query = q["question"]
        gold_source = q["expected_source"]

        qv = model.encode([query], convert_to_numpy=True)
        D, I = index.search(qv, k)

        found = False
        retrieved_sources = []
        retrieved_snippets = []

        print(f"\n🔎 Q: {query}")
        print(f"Expected source: {gold_source}")

        # Gather retrieved results
        for rank, idx in enumerate(I[0], start=1):
            src = meta["metas"][idx]["source"]
            chunk = meta["chunks"][idx]
            snippet = chunk[:120].replace("\n", " ") + "..."
            marker = "✅" if src == gold_source else " "
            print(f" {marker} Rank {rank}: {src} | {snippet}")

            retrieved_sources.append(src)
            retrieved_snippets.append(snippet)

            if not found and src == gold_source:
                hits += 1
                rr_sum += 1.0 / rank
                found = True

        if not found:
            print(" ❌ Correct source NOT found in top-k")

        # Call RAG pipeline for answer
        sim = None
        answer = ""
        correct = False
        try:
            answer, _ = answer_rag(query, k=k)
            print(f"\n🤖 RAG Answer:\n{answer}")

            # ---- Semantic Scoring ----
            gold_chunks = [
                c
                for src, c in zip(retrieved_sources, retrieved_snippets)
                if src == gold_source
            ]
            if gold_chunks:
                # Use original text from meta, not just snippet
                gold_texts = [
                    meta["chunks"][i]
                    for i, idx in enumerate(I[0])
                    if meta["metas"][idx]["source"] == gold_source
                ]
                if gold_texts:
                    gold_text = " ".join(gold_texts)
                    sim = semantic_score(answer, gold_text, model)
                    print(f" 🔍 Semantic similarity with gold source: {sim:.2f}")
                    if sim >= threshold:
                        correct_answers += 1
                        correct = True
                        print(" ✅ Answer semantically correct")
                    else:
                        print(" ❌ Answer not semantically aligned")
            else:
                print(" ⚠️ Gold source not in retrieved chunks, skipping answer scoring")

        except Exception as e:
            print(f"⚠️ RAG generation failed: {e}")

        # Save result row
        results.append(
            {
                "question": query,
                "expected_source": gold_source,
                "retrieved_sources": "; ".join(retrieved_sources),
                "rag_answer": answer,
                "similarity_score": f"{sim:.2f}" if sim is not None else "N/A",
                "correct": correct,
            }
        )

    # Write results to CSV
    with open(csv_file, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=results[0].keys())
        writer.writeheader()
        writer.writerows(results)

    recall = hits / total
    mrr = rr_sum / total
    acc = correct_answers / total
    return {"recall@k": recall, "mrr": mrr, "qa_accuracy": acc}


if __name__ == "__main__":
    with open(QA_FILE, "r", encoding="utf-8") as f:
        qa_pairs = json.load(f)

    metrics = evaluate(qa_pairs, k=5, threshold=0.6, csv_file=CSV_FILE)
    print("\n=== Evaluation Results ===")
    print(f"Recall@5: {metrics['recall@k']:.2f}")
    print(f"MRR: {metrics['mrr']:.2f}")
    print(f"End-to-End QA Accuracy (semantic): {metrics['qa_accuracy']:.2f}")
    print(f"📊 Detailed results saved in {CSV_FILE}")
