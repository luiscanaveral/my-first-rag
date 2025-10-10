import os

MODEL_NAME = "all-MiniLM-L6-v2"
OPENAI_MODEL = "gpt-3.5-turbo"
DATA_DIR = "data"
OUTPUT_DIR = "tmp"
INDEX_PATH = f"{OUTPUT_DIR}/index.faiss"
META_PATH = f"{OUTPUT_DIR}/meta.pkl"
QA_FILE = f"{DATA_DIR}/qa_pairs.json"
CSV_FILE = f"{OUTPUT_DIR}/results.csv"

OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
PG_CONN_STRING = os.getenv("PG_CONN_STRING")


def get_connection_string() -> str:
    db_username = os.getenv("db_username")
    db_password = os.getenv("db_password")
    db_host = os.getenv("db_host")
    db_port = os.getenv("db_port")
    db_name = os.getenv("db_name")
    return f"postgresql+psycopg2://{db_username}:{db_password}@{db_host}:{db_port}/{db_name}"
