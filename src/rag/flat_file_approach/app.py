import streamlit as st
from search_and_rag import answer_rag

st.title("Semantic Search + RAG PoC")
q = st.text_input("Ask anything about the docs:")
if st.button("Search"):
    with st.spinner("Searching..."):
        answer, results = answer_rag(q, k=6)
        st.subheader("Answer")
        st.write(answer)
        st.markdown("---")
        st.subheader("Retrieved chunks")
        for r in results:
            st.markdown(f"**{r['meta']['source']}** (chunk {r['meta']['chunk_id']})")
            chunk = r["chunk"][:400] + ("..." if len(r["chunk"]) > 400 else "")
            st.markdown(
                f"<div style='margin-left:70px;font-size:10px;'>{chunk}</div>",
                unsafe_allow_html=True,
            )
            # st.write(r['chunk'][:400] + ("..." if len(r['chunk'])>400 else ""))
