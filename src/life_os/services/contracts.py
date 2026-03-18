from __future__ import annotations

from typing import Protocol

from life_os.domain.models import KnowledgeChunk, ModuleOutput, ProcessingEnvelope


class EnvelopeStore(Protocol):
    def save_envelope(self, envelope: ProcessingEnvelope, module_output: ModuleOutput) -> None:
        ...


class ChunkStore(Protocol):
    def index_chunks(self, chunks: list[KnowledgeChunk]) -> None:
        ...


class ChunkRetriever(Protocol):
    def search(self, query: str, top_k: int) -> list[KnowledgeChunk]:
        ...
