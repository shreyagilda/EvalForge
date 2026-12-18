from __future__ import annotations

REQUIRED_SAMPLE_COLUMNS = [
    "sample_id", "question", "context", "reference_answer",
    "model_response", "category"
]

def validate_sample(sample: dict) -> list[str]:
    errors = []
    for field in REQUIRED_SAMPLE_COLUMNS:
        if not str(sample.get(field, "")).strip():
            errors.append(f"Missing required field: {field}")
    if len(str(sample.get("question", ""))) < 5:
        errors.append("Question is unusually short; verify the sample.")
    return errors

def validate_evaluation(data: dict) -> list[str]:
    errors = []
    for field in ("reviewer", "decision", "rationale"):
        if not str(data.get(field, "")).strip():
            errors.append(f"{field.replace('_', ' ').title()} is required.")
    for field in ("factual_accuracy", "relevance", "completeness",
                  "grammar", "instruction_following"):
        try:
            value = int(data.get(field))
            if value < 1 or value > 5:
                errors.append(f"{field} must be between 1 and 5.")
        except (TypeError, ValueError):
            errors.append(f"{field} must be an integer from 1 to 5.")
    if data.get("has_unsupported_claim") and not str(data.get("evidence_note", "")).strip():
        errors.append("Evidence note is required when flagging an unsupported claim.")
    return errors
