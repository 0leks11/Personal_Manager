from __future__ import annotations

from typing import Protocol

from life_os.domain.models import KnowledgeChunk


class VectorIndex(Protocol):
    def index_chunks(self, chunks: list[KnowledgeChunk]) -> None:
        ...

    def search(self, query: str, top_k: int) -> list[KnowledgeChunk]:
        ...
