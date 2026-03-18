from __future__ import annotations

import json
import hashlib
import math
import threading
from pathlib import Path
from typing import Any

from life_os.domain.models import KnowledgeChunk


class HashingEmbeddingModel:
    """Deterministic local embedder for development and tests."""

    def __init__(self, dimensions: int = 384) -> None:
        self._dimensions = dimensions

    def embed(self, text: str) -> list[float]:
        vector = [0.0] * self._dimensions
        tokens = [token for token in text.lower().split() if token]
        if not tokens:
            return vector

        for token in tokens:
            digest = hashlib.blake2s(token.encode("utf-8"), digest_size=4).digest()
            idx = int.from_bytes(digest, byteorder="big", signed=False) % self._dimensions
            vector[idx] += 1.0

        norm = math.sqrt(sum(value * value for value in vector))
        if norm == 0:
            return vector
        return [value / norm for value in vector]


class LocalVectorIndex:
    def __init__(self, path: str, dimensions: int = 384) -> None:
        self._path = Path(path)
        self._embedder = HashingEmbeddingModel(dimensions=dimensions)
        self._lock = threading.Lock()
        self._records: list[dict[str, Any]] = []
        self._load()

    def index_chunks(self, chunks: list[KnowledgeChunk]) -> None:
        if not chunks:
            return

        with self._lock:
            for chunk in chunks:
                self._records.append(
                    {
                        "chunk": chunk.model_dump(mode="json"),
                        "embedding": self._embedder.embed(chunk.text),
                    }
                )
            self._save()

    def search(self, query: str, top_k: int) -> list[KnowledgeChunk]:
        query_vector = self._embedder.embed(query)
        if not any(query_vector):
            return []

        with self._lock:
            scored = []
            for record in self._records:
                score = self._cosine(query_vector, record["embedding"])
                if score > 0:
                    scored.append((score, record["chunk"]))

        scored.sort(key=lambda item: item[0], reverse=True)
        return [KnowledgeChunk.model_validate(chunk) for _, chunk in scored[:top_k]]

    @staticmethod
    def _cosine(vec_a: list[float], vec_b: list[float]) -> float:
        return sum(a * b for a, b in zip(vec_a, vec_b, strict=False))

    def _load(self) -> None:
        if not self._path.exists():
            return

        payload = json.loads(self._path.read_text(encoding="utf-8"))
        if isinstance(payload, list):
            self._records = payload

    def _save(self) -> None:
        self._path.parent.mkdir(parents=True, exist_ok=True)
        self._path.write_text(json.dumps(self._records, ensure_ascii=False), encoding="utf-8")
