import os

from ._common import Document


def load_files(folder: str, extensions: list[str] = [".txt", ".md"]) -> list[Document]:
    docs = []
    for root, _, files in os.walk(folder):
        for file in files:
            if any(file.endswith(ext) for ext in extensions):
                path = os.path.join(root, file)
                with open(path, "r", encoding="utf-8") as f:
                    text = f.read()
                docs.append(Document(source=f"file:{file}", content=text))
    return docs
