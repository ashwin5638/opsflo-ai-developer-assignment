from pathlib import Path


def load_documents(documents_dir: str = "documents") -> list[dict]:
    documents = []
    for path in sorted(Path(documents_dir).glob("*.txt")):
        text = path.read_text(encoding="utf-8").strip()
        if text:
            documents.append({"text": text, "source": path.name})
    return documents
