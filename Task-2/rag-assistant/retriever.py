def retrieve_chunks(collection, query: str, k: int = 3) -> list[dict]:
    result = collection.query(
        query_texts=[query],
        n_results=k,
        include=["documents", "metadatas", "distances"],
    )

    retrieved = []
    documents = result["documents"][0]
    metadatas = result["metadatas"][0]
    distances = result["distances"][0]
    for text, metadata, distance in zip(documents, metadatas, distances):
        retrieved.append({
            "text": text,
            "source": metadata["source"],
            "score": max(0.0, 1.0 - float(distance)),
        })
    return retrieved
