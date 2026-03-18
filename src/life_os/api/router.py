from __future__ import annotations

from fastapi import APIRouter, Depends, Request

from life_os.api.schemas import (
    AgentQueryRequest,
    AgentQueryResponse,
    HealthResponse,
    IngestRequest,
    IngestResponse,
)
from life_os.channels.telegram.parser import TelegramIngestMapper
from life_os.channels.telegram.schemas import TelegramUpdate, TelegramWebhookResponse
from life_os.core.container import Container
from life_os.domain.models import AgentQuery


router = APIRouter()
telegram_mapper = TelegramIngestMapper()


def get_container(request: Request) -> Container:
    return request.app.state.container


def get_telegram_mapper() -> TelegramIngestMapper:
    return telegram_mapper


@router.get("/health", response_model=HealthResponse)
def health(container: Container = Depends(get_container)) -> HealthResponse:
    status = "ok" if container.sql_store.healthcheck() else "degraded"
    return HealthResponse(status=status, modules=container.module_registry.list_modules())


@router.post("/v1/ingest", response_model=IngestResponse)
def ingest(payload: IngestRequest, container: Container = Depends(get_container)) -> IngestResponse:
    result = container.orchestrator.process(payload)
    return IngestResponse(
        input_id=result.envelope.input_id,
        selected_intent=result.envelope.selected_intent.value,
        selected_module=result.envelope.selected_module,
        confidence=result.envelope.confidence,
        title=result.module_output.title,
        summary=result.module_output.summary,
        tags=result.module_output.tags,
        actions=result.module_output.actions,
    )


@router.post("/v1/agent/query", response_model=AgentQueryResponse)
def query_agent(payload: AgentQueryRequest, container: Container = Depends(get_container)) -> AgentQueryResponse:
    answer = container.agent.answer(AgentQuery(question=payload.question, top_k=payload.top_k))
    return AgentQueryResponse(answer=answer.answer, evidence=answer.evidence)


@router.post("/v1/channels/telegram/webhook", response_model=TelegramWebhookResponse)
def telegram_webhook(
    payload: TelegramUpdate,
    container: Container = Depends(get_container),
    mapper: TelegramIngestMapper = Depends(get_telegram_mapper),
) -> TelegramWebhookResponse:
    mapping = mapper.to_ingest_command(payload)
    if mapping.command is None:
        return TelegramWebhookResponse(status="ignored", reason=mapping.reason)

    result = container.orchestrator.process(mapping.command)
    return TelegramWebhookResponse(
        status="processed",
        input_id=result.envelope.input_id,
        selected_module=result.envelope.selected_module,
        selected_intent=result.envelope.selected_intent.value,
    )
