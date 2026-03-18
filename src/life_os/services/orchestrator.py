from __future__ import annotations

from dataclasses import dataclass

from life_os.domain.models import IngestCommand, ModuleOutput, ProcessingEnvelope
from life_os.modules.registry import ModuleRegistry
from life_os.services.chunking import ChunkingService
from life_os.services.contracts import ChunkStore, EnvelopeStore
from life_os.services.normalization import NormalizationService
from life_os.services.routing import IntentClassifier


@dataclass
class OrchestratorResult:
    envelope: ProcessingEnvelope
    module_output: ModuleOutput


class IngestionOrchestrator:
    def __init__(
        self,
        normalizer: NormalizationService,
        classifier: IntentClassifier,
        registry: ModuleRegistry,
        envelope_store: EnvelopeStore,
        chunk_store: ChunkStore,
        chunking: ChunkingService,
        min_confidence: float,
    ) -> None:
        self._normalizer = normalizer
        self._classifier = classifier
        self._registry = registry
        self._envelope_store = envelope_store
        self._chunk_store = chunk_store
        self._chunking = chunking
        self._min_confidence = min_confidence

    def process(self, command: IngestCommand) -> OrchestratorResult:
        envelope = self._normalizer.normalize(command)
        candidates = self._classifier.classify(envelope)
        envelope.route_candidates = candidates
        envelope.selected_intent = candidates[0].intent
        envelope.confidence = candidates[0].confidence

        if envelope.confidence < self._min_confidence:
            module = self._registry.fallback()
        else:
            module = self._registry.resolve(envelope.selected_intent)

        envelope.selected_module = module.name
        output = module.handle(envelope)

        self._envelope_store.save_envelope(envelope=envelope, module_output=output)

        chunks = self._chunking.make_chunks(envelope=envelope, summary=output.summary)
        if chunks:
            self._chunk_store.index_chunks(chunks)

        return OrchestratorResult(envelope=envelope, module_output=output)
