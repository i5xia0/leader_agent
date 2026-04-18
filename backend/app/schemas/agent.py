from dataclasses import dataclass


@dataclass(slots=True)
class ClassificationResult:
    intent: str
    confidence: float
    needs_human: bool


@dataclass(slots=True)
class ReplyPolicy:
    policy_name: str
    tone: str
    rules: list[str]
    escalation_message: str | None = None
