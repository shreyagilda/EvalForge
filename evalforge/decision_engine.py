
from dataclasses import dataclass

WEIGHTS = {
    "factual_accuracy": 0.35,
    "relevance": 0.20,
    "completeness": 0.20,
    "grammar": 0.10,
    "instruction_following": 0.15,
}


@dataclass
class EvaluationResult:
    score: float
    decision: str
    reason: str


def evaluate_response(scores, critical_error=False):
    missing = set(WEIGHTS) - set(scores)

    if missing:
        raise ValueError(f"Missing dimensions: {missing}")

    for key, value in scores.items():
        if key not in WEIGHTS:
            raise ValueError(f"Unknown dimension: {key}")

        if isinstance(value, bool) or not isinstance(value, (int, float)):
            raise ValueError(f"Invalid score for {key}")

        if not 1 <= value <= 5:
            raise ValueError(f"Score must be between 1 and 5: {key}")

    weighted_score = sum(
        scores[key] * weight
        for key, weight in WEIGHTS.items()
    )

    percentage = round((weighted_score / 5) * 100, 2)

    if critical_error:
        decision = "Fail"
        reason = "Critical error detected"
    elif percentage >= 85:
        decision = "Pass"
        reason = "Meets quality threshold"
    elif percentage >= 60:
        decision = "Review"
        reason = "Needs human review"
    else:
        decision = "Fail"
        reason = "Below quality threshold"

    return EvaluationResult(
        score=percentage,
        decision=decision,
        reason=reason,
    )

