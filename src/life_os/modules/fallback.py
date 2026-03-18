from life_os.domain.intents import Intent
from life_os.domain.models import ModuleOutput, ProcessingEnvelope
from life_os.domain.module import ProcessingModule


class FallbackModule(ProcessingModule):
    name = "fallback"
    supported_intents = (Intent.UNKNOWN,)

    def handle(self, envelope: ProcessingEnvelope) -> ModuleOutput:
        text = envelope.normalized_text or envelope.raw_text or "Пустой ввод"
        return ModuleOutput(
            module_name=self.name,
            title="Inbox capture",
            summary=text[:300],
            tags=["inbox", "unclassified"],
            entities={"needs_review": True},
        )
