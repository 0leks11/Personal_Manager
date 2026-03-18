from __future__ import annotations

from uuid import uuid4

from life_os.domain.models import KnowledgeChunk, ProcessingEnvelope


class ChunkingService:
    def __init__(self, chunk_size: int = 400) -> None:
        self._chunk_size = chunk_size

    def make_chunks(self, envelope: ProcessingEnvelope, summary: str) -> list[KnowledgeChunk]:
        base_text = "\n".join(filter(None, [envelope.normalized_text, summary])).strip()
        if not base_text:
            return []

        raw_chunks = [base_text[idx : idx + self._chunk_size] for idx in range(0, len(base_text), self._chunk_size)]
        chunks: list[KnowledgeChunk] = []
        for raw_chunk in raw_chunks:
            chunks.append(
                KnowledgeChunk(
                    input_id=envelope.input_id,
                    chunk_id=str(uuid4()),
                    text=raw_chunk,
                    metadata={
                        "source": envelope.source,
                        "intent": envelope.selected_intent.value,
                        "module": envelope.selected_module,
                    },
                )
            )
        return chunks
