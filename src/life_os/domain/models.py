from __future__ import annotations

from datetime import datetime, timezone
from typing import Any
from uuid import uuid4

from pydantic import BaseModel, Field

from life_os.domain.intents import Intent


class Artifact(BaseModel):
    kind: str = Field(description="image | video | audio | file | url")
    uri: str
    mime_type: str | None = None


class IngestCommand(BaseModel):
    source: str = Field(description="telegram | web | api")
    text: str | None = None
    language_hint: str | None = None
    artifacts: list[Artifact] = Field(default_factory=list)
    metadata: dict[str, Any] = Field(default_factory=dict)


class RouteCandidate(BaseModel):
    intent: Intent
    confidence: float = Field(ge=0.0, le=1.0)
    reason: str


class ProcessingEnvelope(BaseModel):
    input_id: str = Field(default_factory=lambda: str(uuid4()))
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    source: str
    raw_text: str | None = None
    normalized_text: str = ""
    detected_language: str | None = None
    artifacts: list[Artifact] = Field(default_factory=list)
    metadata: dict[str, Any] = Field(default_factory=dict)
    route_candidates: list[RouteCandidate] = Field(default_factory=list)
    selected_intent: Intent = Intent.UNKNOWN
    selected_module: str = "fallback"
    confidence: float = 0.0


class ModuleAction(BaseModel):
    action_type: str
    payload: dict[str, Any] = Field(default_factory=dict)


class ModuleOutput(BaseModel):
    module_name: str
    title: str
    summary: str
    tags: list[str] = Field(default_factory=list)
    entities: dict[str, Any] = Field(default_factory=dict)
    actions: list[ModuleAction] = Field(default_factory=list)


class KnowledgeChunk(BaseModel):
    input_id: str
    chunk_id: str
    text: str
    metadata: dict[str, Any] = Field(default_factory=dict)


class AgentQuery(BaseModel):
    question: str
    top_k: int = Field(default=5, ge=1, le=20)


class AgentAnswer(BaseModel):
    answer: str
    evidence: list[dict[str, Any]] = Field(default_factory=list)
