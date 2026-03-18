from __future__ import annotations

from dataclasses import dataclass

from life_os.core.config import Settings
from life_os.infra.db.base import Base
from life_os.infra.db.repositories import SqlAlchemyStore
from life_os.infra.db.session import build_engine, build_session_factory
from life_os.infra.vector.inmemory import LocalVectorIndex
from life_os.modules.events import EventsModule
from life_os.modules.fallback import FallbackModule
from life_os.modules.finance import FinanceModule
from life_os.modules.knowledge import KnowledgeModule
from life_os.modules.registry import ModuleRegistry
from life_os.services.agent import KnowledgeAgent
from life_os.services.chunking import ChunkingService
from life_os.services.indexing import HybridChunkStore
from life_os.services.normalization import NormalizationService
from life_os.services.orchestrator import IngestionOrchestrator
from life_os.services.routing import KeywordIntentClassifier


@dataclass
class Container:
    settings: Settings
    module_registry: ModuleRegistry
    orchestrator: IngestionOrchestrator
    agent: KnowledgeAgent
    sql_store: SqlAlchemyStore


def build_container(settings: Settings) -> Container:
    engine = build_engine(settings)
    session_factory = build_session_factory(engine)

    # Import models before create_all so metadata includes every table.
    from life_os.infra.db import models as _db_models  # noqa: F401

    Base.metadata.create_all(engine)

    sql_store = SqlAlchemyStore(session_factory=session_factory)
    vector_index = LocalVectorIndex(
        path=settings.vector_index_path,
        dimensions=settings.vector_dimensions,
    )
    chunk_store = HybridChunkStore(sql_store=sql_store, vector_index=vector_index)

    fallback = FallbackModule()
    registry = ModuleRegistry(fallback_module=fallback)
    registry.register(EventsModule())
    registry.register(FinanceModule())
    registry.register(KnowledgeModule())

    orchestrator = IngestionOrchestrator(
        normalizer=NormalizationService(),
        classifier=KeywordIntentClassifier(rules_path=settings.routing_rules_path),
        registry=registry,
        envelope_store=sql_store,
        chunk_store=chunk_store,
        chunking=ChunkingService(),
        min_confidence=settings.min_route_confidence,
    )

    agent = KnowledgeAgent(retriever=chunk_store)

    return Container(
        settings=settings,
        module_registry=registry,
        orchestrator=orchestrator,
        agent=agent,
        sql_store=sql_store,
    )
