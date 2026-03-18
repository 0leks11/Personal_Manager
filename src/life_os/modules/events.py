from life_os.domain.intents import Intent
from life_os.domain.models import ModuleAction, ModuleOutput, ProcessingEnvelope
from life_os.domain.module import ProcessingModule


class EventsModule(ProcessingModule):
    name = "events"
    supported_intents = (Intent.EVENT,)

    def handle(self, envelope: ProcessingEnvelope) -> ModuleOutput:
        text = envelope.normalized_text
        return ModuleOutput(
            module_name=self.name,
            title="Event candidate",
            summary=text[:500],
            tags=["event", "calendar"],
            entities={"raw_description": text},
            actions=[
                ModuleAction(
                    action_type="calendar.upsert_candidate",
                    payload={"input_id": envelope.input_id},
                )
            ],
        )
