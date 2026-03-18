from life_os.domain.intents import Intent
from life_os.domain.models import ModuleAction, ModuleOutput, ProcessingEnvelope
from life_os.domain.module import ProcessingModule


class KnowledgeModule(ProcessingModule):
    name = "knowledge"
    supported_intents = (Intent.IDEA, Intent.SKILL, Intent.WISHLIST, Intent.JOURNAL)

    def handle(self, envelope: ProcessingEnvelope) -> ModuleOutput:
        intent_tag = envelope.selected_intent.value
        text = envelope.normalized_text
        return ModuleOutput(
            module_name=self.name,
            title=f"Knowledge note ({intent_tag})",
            summary=text[:500],
            tags=["knowledge", intent_tag],
            entities={"raw_description": text, "intent": intent_tag},
            actions=[
                ModuleAction(
                    action_type="knowledge.upsert_note",
                    payload={"input_id": envelope.input_id, "intent": intent_tag},
                )
            ],
        )
