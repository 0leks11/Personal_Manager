from life_os.domain.intents import Intent
from life_os.domain.models import ModuleAction, ModuleOutput, ProcessingEnvelope
from life_os.domain.module import ProcessingModule


class FinanceModule(ProcessingModule):
    name = "finance"
    supported_intents = (Intent.FINANCE,)

    def handle(self, envelope: ProcessingEnvelope) -> ModuleOutput:
        text = envelope.normalized_text
        return ModuleOutput(
            module_name=self.name,
            title="Finance record candidate",
            summary=text[:500],
            tags=["finance", "expense"],
            entities={"raw_description": text},
            actions=[
                ModuleAction(
                    action_type="finance.extract_receipt_items",
                    payload={"input_id": envelope.input_id},
                )
            ],
        )
