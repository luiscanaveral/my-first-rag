import streamlit as st
from langchain_community.vectorstores import FAISS
from langchain_openai import ChatOpenAI, OpenAIEmbeddings

from common._konstants import *

# --- Load FAISS index ---
FAISS_PATH = f"{OUTPUT_DIR}/sql_index/"
embeddings = OpenAIEmbeddings()
vectorstore = FAISS.load_local(
    FAISS_PATH, embeddings, allow_dangerous_deserialization=True
)

# --- LLM for answer synthesis ---
llm = ChatOpenAI(model="gpt-4o-mini", temperature=0)

# --- Streamlit UI ---
st.set_page_config(page_title="RAG Marketplace QA", layout="wide")

st.title("🔎 Marketplace Knowledge RAG")
st.markdown("Ask questions across your **files + database** knowledge base.")

# Query box
query = st.text_input("💬 Ask a question:")

if query:
    # Retrieve relevant chunks
    results = vectorstore.similarity_search(query, k=5)

    # Show retrieved chunks
    with st.expander("📂 Retrieved Chunks"):
        for r in results:
            st.write(f"**Source:** {r.metadata.get('source')}")
            st.write(r.page_content)
            st.markdown("---")

    # Build context for LLM
    context = "\n\n".join([r.page_content for r in results])
    prompt = f"""Answer the question based on the context below.

    Context:
    {context}

    Question: {query}
    """

    # Get answer
    with st.spinner("Thinking..."):
        answer = llm.invoke(prompt)

    st.subheader("🤖 Answer")
    st.write(answer.content)
