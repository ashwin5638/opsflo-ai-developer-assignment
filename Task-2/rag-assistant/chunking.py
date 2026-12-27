def split_documents(documents: list[dict], chunk_size: int = 300, chunk_overlap: int = 50) -> list[dict]:
    chunks = []
    for document in documents:
        text = document["text"]
        lines = [line.strip() for line in text.splitlines() if line.strip()]
        current = ""
        for line in lines:
            if current and len(current) + len(line) + 1 > chunk_size:
                chunks.append({"text": current.strip(), "source": document["source"]})
                overlap_lines = current.splitlines()[-2:]
                current = "\n".join(overlap_lines) + "\n" + line
            else:
                current = line if not current else current + "\n" + line
        if current.strip():
            chunks.append({"text": current.strip(), "source": document["source"]})
    return chunks
