import os
import pickle

import faiss
from sentence_transformers import SentenceTransformer

from common._konstants import *


def chunk_text(text, chunk_size=500, overlap=50):
    chunks = []
    start = 0
    while start < len(text):
        end = min(start + chunk_size, len(text))
        chunks.append(text[start:end])
        start += chunk_size - overlap
    return chunks


def load_text_files(folder=DATA_DIR):
    docs = []
    for fname in os.listdir(folder):
        if fname.lower().endswith((".txt", ".md")):
            with open(os.path.join(folder, fname), "r", encoding="utf-8") as f:
                docs.append({"id": fname, "text": f.read()})
    return docs


def build_index(docs):
    model = SentenceTransformer(MODEL_NAME)
    chunks, metas = [], []
    for doc in docs:
        for i, ch in enumerate(chunk_text(doc["text"])):
            chunks.append(ch)
            metas.append({"source": doc["id"], "chunk_id": i})
    embeddings = model.encode(
        chunks, convert_to_numpy=True, show_progress_bar=True, batch_size=64
    )
    dim = embeddings.shape[1]
    index = faiss.IndexFlatL2(dim)
    index.add(embeddings)
    faiss.write_index(index, INDEX_PATH)
    with open(META_PATH, "wb") as f:
        pickle.dump({"chunks": chunks, "metas": metas}, f)
    print(f"Saved index ({embeddings.shape[0]} vectors).")


if __name__ == "__main__":
    docs = load_text_files()
    build_index(docs)
