from __future__ import annotations

from abc import ABC, abstractmethod

from life_os.domain.intents import Intent
from life_os.domain.models import ModuleOutput, ProcessingEnvelope


class ProcessingModule(ABC):
    name: str
    supported_intents: tuple[Intent, ...]

    @abstractmethod
    def handle(self, envelope: ProcessingEnvelope) -> ModuleOutput:
        raise NotImplementedError
