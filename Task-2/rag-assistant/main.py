import os
import re

from dotenv import load_dotenv

from chunking import split_documents
from document_loader import load_documents
from embeddings import get_embedding_function
from llm_handler import generate_grounded_answer, log_interaction
from retriever import retrieve_chunks
from vector_store import get_vector_store, index_chunks


MIN_RELEVANCE_SCORE = 0.05


def has_meaningful_overlap(query: str, chunk: dict) -> bool:
    stop_words = {
        "about", "before", "do", "does", "how", "invented", "often", "should",
        "the", "what", "when", "where", "which", "who", "why",
    }

    def terms(text):
        words = re.findall(r"[a-z0-9]+", text.lower())
        normalized = []
        for word in words:
            synonyms = {
                "vibrating": "vibration",
                "vibrat": "vibration",
                "lubricated": "lubricate",
                "lubrication": "lubricate",
                "bearings": "bearing",
                "rollers": "roller",
                "repairing": "repair",
                "repairs": "repair",
            }
            word = synonyms.get(word, word)
            if len(word) > 5 and word.endswith("s"):
                word = word[:-1]
            if len(word) > 5 and word.endswith("ing"):
                word = word[:-3]
            if word not in stop_words and len(word) > 3:
                normalized.append(word)
        return set(normalized)

    return len(terms(query) & terms(chunk["text"])) >= 2


def initialize_rag():
    load_dotenv()
    embedding_function, embedding_name = get_embedding_function()
    collection = get_vector_store(embedding_function)

    if collection.count() == 0:
        print("Ingesting maintenance documents...")
        documents = load_documents("documents")
        chunks = split_documents(documents)
        index_chunks(collection, chunks)
        print(f"Indexed {len(chunks)} chunks using {embedding_name}.")
    else:
        print(f"Loaded the existing vector database using {embedding_name}.")
    return collection


def main():
    collection = initialize_rag()
    print("\n=== OpsFlo Maintenance RAG Assistant ===")
    print("Type 'exit' to quit.\n")

    while True:
        query = input("Ask a maintenance question: ").strip()
        if query.lower() in {"exit", "quit"}:
            break
        if not query:
            continue

        retrieved = retrieve_chunks(collection, query, k=6)
        relevant = [
            chunk
            for chunk in retrieved
            if chunk["score"] >= MIN_RELEVANCE_SCORE
            and has_meaningful_overlap(query, chunk)
        ]

        print("\n--- Retrieved Chunks ---")
        if not relevant:
            print("No sufficiently relevant chunks found.")
        for chunk in relevant:
            print(f"[Source: {chunk['source']} | Score: {chunk['score']:.4f}]")
            print(chunk["text"])
            print()

        answer = generate_grounded_answer(query, relevant)
        print("--- Generated Answer ---")
        print(answer)
        print("-" * 40 + "\n")

        log_interaction(query, retrieved, answer)


if __name__ == "__main__":
    main()
