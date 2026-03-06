from __future__ import annotations

import hashlib
import math


class EmbeddingService:
    """Small, dependency-light embedding fallback.

    Replace `embed_text` with OpenAI/Cohere/SentenceTransformer calls in production.
    """

    def __init__(self, dimension: int = 256) -> None:
        self.dimension = dimension

    def embed_text(self, text: str) -> list[float]:
        vec = [0.0] * self.dimension
        if not text.strip():
            return vec
        tokens = text.lower().split()
        for token in tokens:
            digest = hashlib.blake2b(token.encode("utf-8"), digest_size=8).digest()
            idx = int.from_bytes(digest[:4], "little") % self.dimension
            sign = 1.0 if digest[4] % 2 == 0 else -1.0
            vec[idx] += sign
        magnitude = math.sqrt(sum(v * v for v in vec))
        if magnitude:
            vec = [v / magnitude for v in vec]
        return vec


def cosine_similarity(a: list[float], b: list[float]) -> float:
    return sum(x * y for x, y in zip(a, b))
