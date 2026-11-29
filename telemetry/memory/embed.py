"""Embedding providers used by incident memory."""
from dataclasses import dataclass
from hashlib import blake2b
import re

import numpy as np

from shared.config import settings


def tokens(text: str) -> list[str]:
    return re.findall(r"[^\W_]+", text.casefold())


@dataclass(frozen=True)
class Embedder:
    provider: str = "hash"
    model: str = "hash-ngram-v1"

    @classmethod
    def configured(cls) -> "Embedder":
        provider = getattr(settings, "embed_provider", "hash")
        defaults = {"hash": "hash-ngram-v1", "ollama": "nomic-embed-text",
                    "gemini": "gemini-embedding-001"}
        if provider not in defaults:
            raise ValueError("Unknown embedding provider")
        return cls(provider, getattr(settings, "embed_model", "") or defaults[provider])

    def vector(self, text: str) -> np.ndarray:
        if self.provider == "hash":
            words = tokens(text)
            values = np.zeros(384, dtype="<f4")
            for term in words + [" ".join(pair) for pair in zip(words, words[1:])]:
                digest = blake2b(term.encode(), digest_size=8).digest()
                values[int.from_bytes(digest, "little") % len(values)] += 1
        else:
            import httpx
            if self.provider == "ollama":
                base = getattr(settings, "ollama_base_url", "http://localhost:11434")
                response = httpx.post(base.rstrip("/") + "/api/embeddings", timeout=15,
                                      json={"model": self.model, "prompt": text})
                response.raise_for_status()
                values = response.json()["embedding"]
            elif self.provider == "gemini":
                url = f"https://generativelanguage.googleapis.com/v1beta/models/{self.model}:embedContent"
                response = httpx.post(url, headers={"x-goog-api-key": settings.gemini_api_key},
                                      json={"content": {"parts": [{"text": text}]},
                                            "outputDimensionality": 384}, timeout=15)
                response.raise_for_status()
                values = response.json()["embedding"]["values"]
            else:
                raise ValueError("Unknown embedding provider")
        vector = np.asarray(values, dtype="<f4")
        if vector.ndim != 1 or not vector.size or not np.isfinite(vector).all():
            raise ValueError("Invalid embedding vector")
        length = np.linalg.norm(vector)
        return vector / length if length else vector
