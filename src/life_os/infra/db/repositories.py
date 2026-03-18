from __future__ import annotations

from contextlib import suppress

from sqlalchemy import select
from sqlalchemy.orm import Session, sessionmaker

from life_os.domain.models import KnowledgeChunk, ModuleOutput, ProcessingEnvelope
from life_os.infra.db.models import (
    ArtifactRecord,
    DecisionRecord,
    InputRecord,
    ModuleOutputRecord,
    VectorChunkRecord,
)


class SqlAlchemyStore:
    def __init__(self, session_factory: sessionmaker[Session]) -> None:
        self._session_factory = session_factory

    def save_envelope(self, envelope: ProcessingEnvelope, module_output: ModuleOutput) -> None:
        with self._session_factory() as session:
            input_record = InputRecord(
                id=envelope.input_id,
                created_at=envelope.created_at,
                source=envelope.source,
                raw_text=envelope.raw_text,
                normalized_text=envelope.normalized_text,
                detected_language=envelope.detected_language,
                metadata_json=envelope.metadata,
            )
            session.add(input_record)

            for artifact in envelope.artifacts:
                session.add(
                    ArtifactRecord(
                        input_id=envelope.input_id,
                        kind=artifact.kind,
                        uri=artifact.uri,
                        mime_type=artifact.mime_type,
                    )
                )

            session.add(
                DecisionRecord(
                    input_id=envelope.input_id,
                    selected_intent=envelope.selected_intent.value,
                    selected_module=envelope.selected_module,
                    confidence=envelope.confidence,
                    candidates_json=[candidate.model_dump(mode="json") for candidate in envelope.route_candidates],
                )
            )

            session.add(
                ModuleOutputRecord(
                    input_id=envelope.input_id,
                    module_name=module_output.module_name,
                    title=module_output.title,
                    summary=module_output.summary,
                    tags_json=module_output.tags,
                    entities_json=module_output.entities,
                    actions_json=[action.model_dump(mode="json") for action in module_output.actions],
                )
            )

            session.commit()

    def index_chunks(self, chunks: list[KnowledgeChunk]) -> None:
        if not chunks:
            return

        with self._session_factory() as session:
            for chunk in chunks:
                session.add(
                    VectorChunkRecord(
                        input_id=chunk.input_id,
                        chunk_id=chunk.chunk_id,
                        text=chunk.text,
                        metadata_json=chunk.metadata,
                    )
                )
            session.commit()

    def recent_chunks(self, limit: int = 100) -> list[KnowledgeChunk]:
        with self._session_factory() as session:
            rows = session.scalars(select(VectorChunkRecord).order_by(VectorChunkRecord.id.desc()).limit(limit)).all()

        return [
            KnowledgeChunk(
                input_id=row.input_id,
                chunk_id=row.chunk_id,
                text=row.text,
                metadata=row.metadata_json,
            )
            for row in rows
        ]

    def get_chunk_by_id(self, chunk_id: str) -> KnowledgeChunk | None:
        with self._session_factory() as session:
            row = session.scalar(select(VectorChunkRecord).where(VectorChunkRecord.chunk_id == chunk_id))

        if row is None:
            return None

        return KnowledgeChunk(
            input_id=row.input_id,
            chunk_id=row.chunk_id,
            text=row.text,
            metadata=row.metadata_json,
        )

    def healthcheck(self) -> bool:
        with suppress(Exception):
            with self._session_factory() as session:
                session.execute(select(1))
            return True
        return False
