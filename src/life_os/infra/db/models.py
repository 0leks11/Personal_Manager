from __future__ import annotations

from datetime import datetime

from sqlalchemy import DateTime, Float, ForeignKey, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy.types import JSON

from life_os.infra.db.base import Base


class InputRecord(Base):
    __tablename__ = "inputs"

    id: Mapped[str] = mapped_column(String(36), primary_key=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    source: Mapped[str] = mapped_column(String(50), nullable=False)
    raw_text: Mapped[str | None] = mapped_column(Text, nullable=True)
    normalized_text: Mapped[str] = mapped_column(Text, nullable=False, default="")
    detected_language: Mapped[str | None] = mapped_column(String(20), nullable=True)
    metadata_json: Mapped[dict] = mapped_column(JSON, nullable=False, default=dict)

    artifacts: Mapped[list[ArtifactRecord]] = relationship(back_populates="input", cascade="all, delete-orphan")
    decision: Mapped[DecisionRecord | None] = relationship(back_populates="input", cascade="all, delete-orphan")
    module_output: Mapped[ModuleOutputRecord | None] = relationship(back_populates="input", cascade="all, delete-orphan")


class ArtifactRecord(Base):
    __tablename__ = "artifacts"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    input_id: Mapped[str] = mapped_column(ForeignKey("inputs.id", ondelete="CASCADE"), nullable=False)
    kind: Mapped[str] = mapped_column(String(20), nullable=False)
    uri: Mapped[str] = mapped_column(String(1024), nullable=False)
    mime_type: Mapped[str | None] = mapped_column(String(100), nullable=True)

    input: Mapped[InputRecord] = relationship(back_populates="artifacts")


class DecisionRecord(Base):
    __tablename__ = "decisions"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    input_id: Mapped[str] = mapped_column(ForeignKey("inputs.id", ondelete="CASCADE"), unique=True, nullable=False)
    selected_intent: Mapped[str] = mapped_column(String(50), nullable=False)
    selected_module: Mapped[str] = mapped_column(String(100), nullable=False)
    confidence: Mapped[float] = mapped_column(Float, nullable=False)
    candidates_json: Mapped[list[dict]] = mapped_column(JSON, nullable=False, default=list)

    input: Mapped[InputRecord] = relationship(back_populates="decision")


class ModuleOutputRecord(Base):
    __tablename__ = "module_outputs"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    input_id: Mapped[str] = mapped_column(ForeignKey("inputs.id", ondelete="CASCADE"), unique=True, nullable=False)
    module_name: Mapped[str] = mapped_column(String(100), nullable=False)
    title: Mapped[str] = mapped_column(String(300), nullable=False)
    summary: Mapped[str] = mapped_column(Text, nullable=False)
    tags_json: Mapped[list[str]] = mapped_column(JSON, nullable=False, default=list)
    entities_json: Mapped[dict] = mapped_column(JSON, nullable=False, default=dict)
    actions_json: Mapped[list[dict]] = mapped_column(JSON, nullable=False, default=list)

    input: Mapped[InputRecord] = relationship(back_populates="module_output")


class VectorChunkRecord(Base):
    __tablename__ = "vector_chunks"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    input_id: Mapped[str] = mapped_column(ForeignKey("inputs.id", ondelete="CASCADE"), nullable=False)
    chunk_id: Mapped[str] = mapped_column(String(36), unique=True, nullable=False)
    text: Mapped[str] = mapped_column(Text, nullable=False)
    metadata_json: Mapped[dict] = mapped_column(JSON, nullable=False, default=dict)
