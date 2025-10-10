import faiss
import numpy as np
import streamlit as st
from sentence_transformers import SentenceTransformer


# -------------------------
# 1. Load model
# -------------------------
@st.cache_resource
def load_model():
    return SentenceTransformer("all-MiniLM-L6-v2")


model = load_model()

# -------------------------
# 2. Example dataset (replace with Jira export later)
# -------------------------
tickets = [
    {"id": 1, "text": "Login page not loading after update"},
    {"id": 2, "text": "Database connection timeout error"},
    {"id": 3, "text": "UI button misaligned on dashboard"},
    {"id": 4, "text": "Email notifications not being sent"},
    {"id": 5, "text": "Performance issue on large reports"},
]

# -------------------------
# 3. Build FAISS index
# -------------------------
texts = [t["text"] for t in tickets]
embeddings = model.encode(texts, convert_to_numpy=True).astype("float32")

d = embeddings.shape[1]
index = faiss.IndexFlatL2(d)
index.add(embeddings)

id_map = {i: tickets[i]["id"] for i in range(len(tickets))}

# -------------------------
# 4. Streamlit UI
# -------------------------
st.title("🔎 Jira Ticket Similarity Search (FAISS + Local Embeddings)")

query = st.text_input("Enter a new ticket description:")

if query:
    query_vec = model.encode([query], convert_to_numpy=True).astype("float32")
    k = 3
    distances, indices = index.search(query_vec, k)

    st.subheader("Top related tickets:")
    for idx, dist in zip(indices[0], distances[0]):
        st.write(
            f"**Ticket {id_map[idx]}**: {tickets[idx]['text']}  (distance={dist:.4f})"
        )
