from __future__ import annotations

from typing import Any

from pydantic import BaseModel, Field

from life_os.domain.models import IngestCommand, ModuleAction


class IngestRequest(IngestCommand):
    pass


class IngestResponse(BaseModel):
    input_id: str
    selected_intent: str
    selected_module: str
    confidence: float
    title: str
    summary: str
    tags: list[str]
    actions: list[ModuleAction]


class AgentQueryRequest(BaseModel):
    question: str
    top_k: int = Field(default=5, ge=1, le=20)


class AgentQueryResponse(BaseModel):
    answer: str
    evidence: list[dict[str, Any]]


class HealthResponse(BaseModel):
    status: str
    modules: list[str]
