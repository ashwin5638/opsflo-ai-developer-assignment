from pathlib import Path

import chromadb


def get_vector_store(embedding_function, persist_dir: str = "vector_db"):
    Path(persist_dir).mkdir(parents=True, exist_ok=True)
    client = chromadb.PersistentClient(path=persist_dir)
    embedding_name = embedding_function.name().replace("-", "_")
    collection = client.get_or_create_collection(
        name=f"maintenance_{embedding_name}",
        embedding_function=embedding_function,
        metadata={"hnsw:space": "cosine"},
    )
    return collection


def index_chunks(collection, chunks: list[dict]):
    if collection.count() > 0:
        return

    collection.add(
        ids=[f"chunk-{index}" for index in range(len(chunks))],
        documents=[chunk["text"] for chunk in chunks],
        metadatas=[{"source": chunk["source"]} for chunk in chunks],
    )
