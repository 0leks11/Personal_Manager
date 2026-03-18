from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path

from life_os.domain.intents import Intent
from life_os.domain.models import ProcessingEnvelope, RouteCandidate


class IntentClassifier:
    def classify(self, envelope: ProcessingEnvelope) -> list[RouteCandidate]:
        raise NotImplementedError


@dataclass(frozen=True)
class KeywordRule:
    intent: Intent
    keywords: tuple[str, ...]


class KeywordIntentClassifier(IntentClassifier):
    """Deterministic fallback classifier used before model-based intent routing."""

    def __init__(self, rules_path: str | None = None) -> None:
        self._rules = self._load_rules(rules_path)

    def classify(self, envelope: ProcessingEnvelope) -> list[RouteCandidate]:
        text = envelope.normalized_text.lower()
        candidates: list[RouteCandidate] = []

        for rule in self._rules:
            score = self._score_text(text, rule.keywords)
            if score > 0:
                candidates.append(
                    RouteCandidate(
                        intent=rule.intent,
                        confidence=min(0.95, 0.45 + score),
                        reason="keyword_match",
                    )
                )

        if not candidates:
            candidates.append(
                RouteCandidate(intent=Intent.UNKNOWN, confidence=0.35, reason="no_rule_match")
            )

        return sorted(candidates, key=lambda item: item.confidence, reverse=True)

    @staticmethod
    def _score_text(text: str, keywords: tuple[str, ...]) -> float:
        if not text:
            return 0.0
        matches = sum(1 for keyword in keywords if keyword in text)
        if matches == 0:
            return 0.0
        return min(0.5, matches * 0.12)

    @staticmethod
    def _load_rules(rules_path: str | None) -> tuple[KeywordRule, ...]:
        path = Path(rules_path) if rules_path else Path(__file__).with_name("routing_rules.json")
        payload = json.loads(path.read_text(encoding="utf-8"))

        rules: list[KeywordRule] = []
        for intent_name, keywords in payload.items():
            intent = Intent(intent_name)
            rules.append(KeywordRule(intent=intent, keywords=tuple(keywords)))

        return tuple(rules)
