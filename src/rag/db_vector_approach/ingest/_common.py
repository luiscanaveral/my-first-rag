import os
from dataclasses import dataclass
from typing import List

from langchain.text_splitter import RecursiveCharacterTextSplitter
from langchain_community.vectorstores import FAISS
from langchain_openai import OpenAIEmbeddings


@dataclass
class Document:
    source: str  # e.g. "file:readme.md" or "table:services"
    content: str  # text chunk


splitter = RecursiveCharacterTextSplitter(chunk_size=500, chunk_overlap=50)
embeddings = OpenAIEmbeddings()


def chunk_documents(docs: List[Document]) -> List[Document]:
    chunks = []
    for doc in docs:
        for chunk in splitter.split_text(doc.content):
            chunks.append(Document(source=doc.source, content=chunk))
    return chunks


def build_faiss_index(docs: List[Document], faiss_path: str):
    texts = [d.content for d in docs]
    metadatas = [{"source": d.source} for d in docs]

    vectorstore = FAISS.from_texts(texts, embeddings, metadatas=metadatas)
    vectorstore.save_local(faiss_path)
    return vectorstore
