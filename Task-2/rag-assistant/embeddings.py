import hashlib
import os
import re

from google import genai
from google.genai import types


class HashEmbeddingFunction:
    def name(self) -> str:
        return "hash-embedding"

    def get_config(self) -> dict:
        return {"dimensions": 256}

    @staticmethod
    def build_from_config(config: dict):
        return HashEmbeddingFunction()

    def __call__(self, input):
        return [self.embed(text) for text in input]

    def embed_query(self, input):
        return [self.embed(text) for text in input]

    def embed_documents(self, input):
        return [self.embed(text) for text in input]

    def embed(self, text: str) -> list[float]:
        vector = [0.0] * 256
        words = re.findall(r"[a-z0-9]+", text.lower())
        normalized_words = []
        synonyms = {
            "vibrating": "vibration",
            "vibrat": "vibration",
            "lubricated": "lubricate",
            "lubricating": "lubricate",
            "lubrication": "lubricate",
            "bearings": "bearing",
            "rollers": "roller",
            "sensors": "sensor",
            "repairs": "repair",
            "repairing": "repair",
        }
        for word in words:
            if len(word) > 5:
                for suffix in ("ing", "ed", "es", "s"):
                    if word.endswith(suffix) and len(word) - len(suffix) >= 4:
                        word = word[:-len(suffix)]
                        break
            normalized_words.append(synonyms.get(word, word))

        words = normalized_words
        for word in words:
            digest = hashlib.sha256(word.encode("utf-8")).digest()
            index = int.from_bytes(digest[:2], "big") % len(vector)
            vector[index] += 1.0
        length = sum(value * value for value in vector) ** 0.5
        return [value / length for value in vector] if length else vector


class GeminiEmbeddingFunction:
    def __init__(self, api_key: str):
        self.client = genai.Client(api_key=api_key)
        self.model = "gemini-embedding-001"

    def name(self) -> str:
        return "gemini-embedding"

    def get_config(self) -> dict:
        return {"model": self.model}

    @staticmethod
    def build_from_config(config: dict):
        api_key = os.getenv("GEMINI_API_KEY") or os.getenv("GOOGLE_API_KEY")
        if not api_key:
            return HashEmbeddingFunction()
        embedding = GeminiEmbeddingFunction(api_key)
        embedding.model = config.get("model", embedding.model)
        return embedding

    def __call__(self, input):
        response = self.client.models.embed_content(
            model=self.model,
            contents=list(input),
            config=types.EmbedContentConfig(task_type="RETRIEVAL_DOCUMENT"),
        )
        return [item.values for item in response.embeddings]

    def embed_query(self, input):
        response = self.client.models.embed_content(
            model=self.model,
            contents=list(input),
            config=types.EmbedContentConfig(task_type="RETRIEVAL_QUERY"),
        )
        return [item.values for item in response.embeddings]

    def embed_documents(self, input):
        response = self.client.models.embed_content(
            model=self.model,
            contents=list(input),
            config=types.EmbedContentConfig(task_type="RETRIEVAL_DOCUMENT"),
        )
        return [item.values for item in response.embeddings]


def get_embedding_function():
    api_key = os.getenv("GEMINI_API_KEY") or os.getenv("GOOGLE_API_KEY")
    if api_key:
        return GeminiEmbeddingFunction(api_key), "Gemini"
    return HashEmbeddingFunction(), "built-in hash (no API key)"
