from common._konstants import *

from .ingest import *


def ingest_pipeline(file_folder: str, table_names: list[str], faiss_path: str):
    # Load from files
    file_docs = load_files(file_folder)

    # Load from tables
    sql_docs = []
    for table in table_names:
        sql_docs.extend(load_table(table, 1000))

    # Merge
    all_docs = file_docs + sql_docs

    # Chunk
    chunks = chunk_documents(all_docs)

    # Embed + save
    build_faiss_index(chunks, faiss_path)
    print(f"Ingested {len(chunks)} chunks into FAISS at {faiss_path}")


if __name__ == "__main__":
    tables = ["vector_poc.documents", "vector_poc.order_documents"]
    ingest_pipeline(DATA_DIR, tables, f"{OUTPUT_DIR}/sql_index/")
