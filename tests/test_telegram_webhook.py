from pathlib import Path

from fastapi import FastAPI
from fastapi.testclient import TestClient

from life_os.api.router import router
from life_os.channels.telegram.parser import TelegramIngestMapper
from life_os.channels.telegram.schemas import TelegramUpdate
from life_os.core.config import Settings
from life_os.core.container import build_container


def _make_client(tmp_path: Path) -> TestClient:
    settings = Settings(
        database_url=f"sqlite:///{tmp_path / 'life_os_telegram_test.db'}",
        vector_index_path=str(tmp_path / "vector_telegram_test.json"),
    )
    app = FastAPI()
    app.state.container = build_container(settings)
    app.include_router(router)
    return TestClient(app)


def test_mapper_extracts_artifacts_and_text() -> None:
    mapper = TelegramIngestMapper()
    update = TelegramUpdate.model_validate(
        {
            "update_id": 100,
            "message": {
                "message_id": 50,
                "date": 1710000000,
                "chat": {"id": 42, "type": "private"},
                "from": {"id": 777, "is_bot": False, "language_code": "ru"},
                "caption": "Сохрани это",
                "photo": [
                    {"file_id": "photo_a", "width": 90, "height": 90},
                    {"file_id": "photo_b", "width": 1200, "height": 1200},
                ],
            },
        }
    )

    mapped = mapper.to_ingest_command(update)

    assert mapped.command is not None
    assert mapped.command.text == "Сохрани это"
    assert len(mapped.command.artifacts) == 2
    assert mapped.command.artifacts[0].uri.startswith("telegram://file/")


def test_telegram_webhook_processes_message(tmp_path: Path) -> None:
    client = _make_client(tmp_path)

    response = client.post(
        "/v1/channels/telegram/webhook",
        json={
            "update_id": 1,
            "message": {
                "message_id": 10,
                "date": 1710000000,
                "chat": {"id": 111, "type": "private"},
                "from": {"id": 222, "is_bot": False, "language_code": "ru"},
                "text": "Встреча завтра в 19:00 в центре",
            },
        },
    )

    assert response.status_code == 200
    payload = response.json()
    assert payload["status"] == "processed"
    assert payload["selected_module"] == "events"


def test_telegram_webhook_ignores_empty_update(tmp_path: Path) -> None:
    client = _make_client(tmp_path)

    response = client.post("/v1/channels/telegram/webhook", json={"update_id": 2})

    assert response.status_code == 200
    payload = response.json()
    assert payload["status"] == "ignored"
    assert payload["reason"] == "update_without_message"
