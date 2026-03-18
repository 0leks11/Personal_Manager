from __future__ import annotations

from life_os.domain.models import AgentAnswer, AgentQuery
from life_os.services.contracts import ChunkRetriever


class KnowledgeAgent:
    """RAG-ready agent shell using retriever evidence.

    This version is intentionally provider-agnostic and can be connected to any LLM later.
    """

    def __init__(self, retriever: ChunkRetriever) -> None:
        self._retriever = retriever

    def answer(self, query: AgentQuery) -> AgentAnswer:
        chunks = self._retriever.search(query.question, query.top_k)
        if not chunks:
            return AgentAnswer(
                answer="Пока недостаточно данных в базе. Добавь больше заметок/событий, и я смогу отвечать точнее.",
                evidence=[],
            )

        evidence = [
            {
                "chunk_id": chunk.chunk_id,
                "input_id": chunk.input_id,
                "text": chunk.text,
                "metadata": chunk.metadata,
            }
            for chunk in chunks
        ]

        answer_lines = ["Нашел релевантные записи в твоем хранилище:"]
        for idx, chunk in enumerate(chunks, start=1):
            snippet = chunk.text.replace("\n", " ")
            answer_lines.append(f"{idx}. {snippet[:180]}")

        return AgentAnswer(answer="\n".join(answer_lines), evidence=evidence)
