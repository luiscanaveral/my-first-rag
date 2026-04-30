# search_and_rag.py
import os
import pickle

import faiss
from openai import OpenAI
from sentence_transformers import SentenceTransformer

from common._konstants import *

client = OpenAI(api_key=OPENAI_API_KEY)


# replace as desired
# os.getenv("OPENAI_API_KEY")


def load_index():
    index = faiss.read_index(INDEX_PATH)
    with open(META_PATH, "rb") as f:
        meta = pickle.load(f)
    model = SentenceTransformer(MODEL_NAME)
    return index, meta, model


def search(query, k=5):
    index, meta, model = load_index()
    qv = model.encode([query], convert_to_numpy=True)
    D, I = index.search(qv, k)
    results = []
    for idx in I[0]:
        results.append({"chunk": meta["chunks"][idx], "meta": meta["metas"][idx]})
    return results


def answer_rag(query, k=4, max_context_chars=1500):
    results = search(query, k)
    context = ""
    for r in results:
        if len(context) + len(r["chunk"]) > max_context_chars:
            break
        context += r["chunk"] + "\n---\n"
    prompt = f"Use the context to answer the question. Be concise and cite sources.\n\nContext:\n{context}\nQuestion: {query}"
    resp = client.chat.completions.create(
        model=OPENAI_MODEL,
        messages=[
            {"role": "system", "content": "You are a helpful assistant."},
            {"role": "user", "content": prompt},
        ],
        max_tokens=400,
        temperature=0,
    )
    return resp.choices[0].message.content, results
