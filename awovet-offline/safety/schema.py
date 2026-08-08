"""
AwoVet Offline — Structured output schema.

Every model response MUST be coerced into this shape before it reaches
the UI or the case database. This is what makes the system auditable:
a judge (or a real vet) can look at any saved case and see exactly what
was concluded, why, and with what confidence — never free-form prose
standing in for a diagnosis.

This file has NO dependency on the LLM. It is pure data + validation,
so it can be unit tested without a model loaded.
"""

from dataclasses import dataclass, field, asdict
from enum import Enum
from typing import List


class RiskLevel(str, Enum):
    LOW = "low"
    MODERATE = "moderate"
    HIGH = "high"
    EMERGENCY = "emergency"  # reserved for hard-coded rule triggers only


class Confidence(str, Enum):
    LIMITED = "limited"       # default — model is not a lab, always start here
    MODERATE = "moderate"
    # NOTE: there is intentionally no "high"/"certain" value.
    # AwoVet never claims certainty. See safety/rules.py SAFETY_INVARIANTS.


@dataclass
class CaseAssessment:
    risk_level: str
    possible_categories: List[str] = field(default_factory=list)
    follow_up_questions: List[str] = field(default_factory=list)
    safe_actions: List[str] = field(default_factory=list)
    do_not_do: List[str] = field(default_factory=list)
    referral_required: bool = False
    reportable_event: bool = False
    confidence: str = Confidence.LIMITED.value
    triggered_rules: List[str] = field(default_factory=list)  # audit trail

    def to_dict(self):
        return asdict(self)


REQUIRED_KEYS = {
    "risk_level",
    "possible_categories",
    "follow_up_questions",
    "safe_actions",
    "do_not_do",
    "referral_required",
    "reportable_event",
    "confidence",
}


class SchemaValidationError(Exception):
    pass


def validate_raw_model_output(data: dict) -> None:
    """
    Raise SchemaValidationError if the model's raw JSON is missing keys
    or uses out-of-vocabulary values. This runs BEFORE any safety rule
    logic — a malformed response should never reach the rule engine.
    """
    if not isinstance(data, dict):
        raise SchemaValidationError("Model output is not a JSON object")

    missing = REQUIRED_KEYS - data.keys()
    if missing:
        raise SchemaValidationError(f"Missing required keys: {missing}")

    if data["risk_level"] not in {r.value for r in RiskLevel}:
        raise SchemaValidationError(f"Invalid risk_level: {data['risk_level']}")

    if data["confidence"] not in {c.value for c in Confidence}:
        raise SchemaValidationError(f"Invalid confidence: {data['confidence']}")

    for key in ("possible_categories", "follow_up_questions", "safe_actions", "do_not_do"):
        if not isinstance(data[key], list):
            raise SchemaValidationError(f"{key} must be a list")

    for key in ("referral_required", "reportable_event"):
        if not isinstance(data[key], bool):
            raise SchemaValidationError(f"{key} must be a boolean")
