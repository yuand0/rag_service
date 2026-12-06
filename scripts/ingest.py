import hashlib
import os
import shutil
import sys

import chromadb

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, BASE)

from app.services.document_loader import DocumentLoaderService

CHROMA_DIR = os.path.join(BASE, "chroma_db")
DATA_DIR = os.path.join(BASE, "data", "txt")


def main():
    shutil.rmtree(CHROMA_DIR, ignore_errors=True)
    client = chromadb.PersistentClient(path=CHROMA_DIR)
    col = client.get_or_create_collection("knowledge_base")

    chunks = DocumentLoaderService().load_directory(DATA_DIR)
    docs, ids, metas = [], [], []
    seen = set()
    for c in chunks:
        h = hashlib.sha256(c.page_content.encode()).hexdigest()[:16]
        if h in seen:
            continue
        seen.add(h)
        docs.append(c.page_content)
        ids.append(h)
        metas.append(c.metadata or {"source": "unknown"})

    col.add(documents=docs, ids=ids, metadatas=metas)
    print(f"导入 {len(docs)} 个 chunk，集合总数 {col.count()}")


if __name__ == "__main__":
    main()
