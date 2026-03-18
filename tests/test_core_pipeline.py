from pathlib import Path

from life_os.core.config import Settings
from life_os.core.container import build_container
from life_os.domain.models import AgentQuery, IngestCommand


def _make_settings(tmp_path: Path) -> Settings:
    return Settings(
        database_url=f"sqlite:///{tmp_path / 'life_os_test.db'}",
        vector_index_path=str(tmp_path / "vector_index_test.json"),
    )


def test_event_route(tmp_path: Path) -> None:
    container = build_container(_make_settings(tmp_path))

    command = IngestCommand(
        source="telegram",
        text="Встреча в пятницу в 19:00 в центре города",
    )
    result = container.orchestrator.process(command)

    assert result.envelope.selected_module == "events"
    assert result.envelope.selected_intent.value == "event"


def test_agent_receives_evidence_after_ingest(tmp_path: Path) -> None:
    container = build_container(_make_settings(tmp_path))

    ingest = IngestCommand(
        source="telegram",
        text="Идея проекта: сделать каталог по реставрации мебели",
    )
    container.orchestrator.process(ingest)

    answer = container.agent.answer(AgentQuery(question="Какие идеи про реставрацию мебели я добавлял?", top_k=3))

    assert answer.evidence
    assert "Нашел релевантные записи" in answer.answer
