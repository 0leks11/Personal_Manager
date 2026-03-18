from __future__ import annotations

from dataclasses import dataclass

from life_os.channels.telegram.schemas import TelegramMessage, TelegramUpdate
from life_os.domain.models import Artifact, IngestCommand


@dataclass(frozen=True)
class MappingResult:
    command: IngestCommand | None
    reason: str | None = None


class TelegramIngestMapper:
    """Maps raw Telegram updates to the core ingest contract."""

    def to_ingest_command(self, update: TelegramUpdate) -> MappingResult:
        message = update.latest_message
        if message is None:
            return MappingResult(command=None, reason="update_without_message")

        artifacts = self._extract_artifacts(message)
        text = self._extract_text(message)

        if text is None and not artifacts:
            return MappingResult(command=None, reason="message_without_supported_content")

        command = IngestCommand(
            source="telegram",
            text=text,
            language_hint=(message.from_user.language_code if message.from_user else None),
            artifacts=artifacts,
            metadata={
                "update_id": update.update_id,
                "chat_id": message.chat.id,
                "chat_type": message.chat.type,
                "chat_username": message.chat.username,
                "message_id": message.message_id,
                "telegram_timestamp": message.date,
                "user_id": (message.from_user.id if message.from_user else None),
                "username": (message.from_user.username if message.from_user else None),
            },
        )
        return MappingResult(command=command)

    @staticmethod
    def _extract_text(message: TelegramMessage) -> str | None:
        raw_parts = [message.text, message.caption]
        parts = [part.strip() for part in raw_parts if part and part.strip()]
        if not parts:
            return None
        return "\n\n".join(parts)

    def _extract_artifacts(self, message: TelegramMessage) -> list[Artifact]:
        artifacts: list[Artifact] = []

        if message.photo:
            for photo in message.photo:
                artifacts.append(
                    Artifact(
                        kind="image",
                        uri=self._telegram_file_uri(photo.file_id),
                        mime_type="image/jpeg",
                    )
                )

        if message.video:
            artifacts.append(
                Artifact(
                    kind="video",
                    uri=self._telegram_file_uri(message.video.file_id),
                    mime_type=message.video.mime_type,
                )
            )

        if message.voice:
            artifacts.append(
                Artifact(
                    kind="audio",
                    uri=self._telegram_file_uri(message.voice.file_id),
                    mime_type=message.voice.mime_type,
                )
            )

        if message.audio:
            artifacts.append(
                Artifact(
                    kind="audio",
                    uri=self._telegram_file_uri(message.audio.file_id),
                    mime_type=message.audio.mime_type,
                )
            )

        if message.document:
            kind = self._map_document_kind(message.document.mime_type)
            artifacts.append(
                Artifact(
                    kind=kind,
                    uri=self._telegram_file_uri(message.document.file_id),
                    mime_type=message.document.mime_type,
                )
            )

        return artifacts

    @staticmethod
    def _telegram_file_uri(file_id: str) -> str:
        return f"telegram://file/{file_id}"

    @staticmethod
    def _map_document_kind(mime_type: str | None) -> str:
        if mime_type is None:
            return "file"
        if mime_type.startswith("image/"):
            return "image"
        if mime_type.startswith("video/"):
            return "video"
        if mime_type.startswith("audio/"):
            return "audio"
        return "file"
