from __future__ import annotations

from life_os.domain.models import IngestCommand, ProcessingEnvelope


class NormalizationService:
    """Prepares a consistent envelope from any incoming channel payload."""

    def normalize(self, command: IngestCommand) -> ProcessingEnvelope:
        normalized_text = (command.text or "").strip()
        return ProcessingEnvelope(
            source=command.source,
            raw_text=command.text,
            normalized_text=normalized_text,
            detected_language=command.language_hint,
            artifacts=command.artifacts,
            metadata=command.metadata,
        )
