import json
import os
from datetime import datetime, timezone
from pathlib import Path

from google import genai
from google.genai import types


INSUFFICIENT_ANSWER = (
    "I do not have sufficient information in the maintenance knowledge base "
    "to answer this question."
)


def generate_grounded_answer(query: str, retrieved_chunks: list[dict]) -> str:
    if not retrieved_chunks:
        return INSUFFICIENT_ANSWER

    context = "\n\n".join(
        f"[Source: {chunk['source']}]\n{chunk['text']}"
        for chunk in retrieved_chunks
    )

    api_key = os.getenv("GEMINI_API_KEY") or os.getenv("GOOGLE_API_KEY")
    if not api_key:
        return context

    prompt = f"""You are an industrial maintenance assistant.
Answer strictly using the context below.
If the answer is not explicitly contained in the context, say exactly:
{INSUFFICIENT_ANSWER}
Do not use outside knowledge or guess.

Context:
{context}

Question:
{query}
"""
    client = genai.Client(api_key=api_key)
    response = client.models.generate_content(
        model="gemini-3.5-flash-lite",
        contents=prompt,
        config=types.GenerateContentConfig(temperature=0),
    )
    return response.text.strip()


def log_interaction(query: str, retrieved_chunks: list[dict], answer: str,
                    log_path: str = "logs/retrieval_logs.json"):
    Path(log_path).parent.mkdir(parents=True, exist_ok=True)
    existing_logs = []
    if Path(log_path).exists():
        try:
            existing_logs = json.loads(Path(log_path).read_text(encoding="utf-8"))
        except json.JSONDecodeError:
            existing_logs = []

    existing_logs.append({
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "user_query": query,
        "retrieved_chunks": [
            {
                "source": chunk["source"],
                "relevance_score": round(chunk["score"], 4),
                "content": chunk["text"],
            }
            for chunk in retrieved_chunks
        ],
        "generated_response": answer,
    })
    Path(log_path).write_text(json.dumps(existing_logs, indent=4), encoding="utf-8")
