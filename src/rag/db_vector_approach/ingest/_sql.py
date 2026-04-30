import pandas as pd
from sqlalchemy import create_engine, text

from common._konstants import *

from ._common import Document

engine = create_engine(get_connection_string())


def fetch_table_data(table: str, limit: int | None = 1000) -> pd.DataFrame:
    if limit is None:
        query = text(f"SELECT * FROM {table}")
    else:
        query = text(f"SELECT * FROM {table} LIMIT {limit}")

    with engine.connect() as conn:
        df = pd.read_sql(query, conn)
    return df


def df_to_documents(df: pd.DataFrame, table_name: str) -> list[Document]:
    docs = []
    for _, row in df.iterrows():
        row_text = " | ".join(
            f"{col}: {val}" for col, val in row.items() if pd.notna(val)
        )
        docs.append(Document(source=f"table:{table_name}", content=row_text))
    return docs


def load_table(table_name: str, limit: int | None = 1000) -> list[Document]:
    df = fetch_table_data(table_name, limit)
    return df_to_documents(df, table_name)
