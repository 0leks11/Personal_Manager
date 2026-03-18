from __future__ import annotations

from life_os.domain.models import KnowledgeChunk
from life_os.infra.db.repositories import SqlAlchemyStore
from life_os.infra.vector.base import VectorIndex


class HybridChunkStore:
    """Stores chunks in SQL for durability and in vector index for retrieval."""

    def __init__(self, sql_store: SqlAlchemyStore, vector_index: VectorIndex) -> None:
        self._sql_store = sql_store
        self._vector_index = vector_index

    def index_chunks(self, chunks: list[KnowledgeChunk]) -> None:
        self._sql_store.index_chunks(chunks)
        self._vector_index.index_chunks(chunks)

    def search(self, query: str, top_k: int) -> list[KnowledgeChunk]:
        return self._vector_index.search(query=query, top_k=top_k)
