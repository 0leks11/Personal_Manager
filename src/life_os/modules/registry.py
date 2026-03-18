from collections import defaultdict

from life_os.domain.intents import Intent
from life_os.domain.module import ProcessingModule


class ModuleRegistry:
    def __init__(self, fallback_module: ProcessingModule) -> None:
        self._fallback = fallback_module
        self._modules_by_name: dict[str, ProcessingModule] = {fallback_module.name: fallback_module}
        self._modules_by_intent: dict[Intent, list[ProcessingModule]] = defaultdict(list)
        for intent in fallback_module.supported_intents:
            self._modules_by_intent[intent].append(fallback_module)

    def register(self, module: ProcessingModule) -> None:
        self._modules_by_name[module.name] = module
        for intent in module.supported_intents:
            self._modules_by_intent[intent].append(module)

    def resolve(self, intent: Intent) -> ProcessingModule:
        candidates = self._modules_by_intent.get(intent, [])
        if candidates:
            return candidates[0]
        return self._fallback

    def fallback(self) -> ProcessingModule:
        return self._fallback

    def list_modules(self) -> list[str]:
        return sorted(self._modules_by_name.keys())
