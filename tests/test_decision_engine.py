import pytest

from evalforge.decision_engine import evaluate_response


GOOD_SCORES = {
    "factual_accuracy": 5,
    "relevance": 5,
    "completeness": 5,
    "grammar": 5,
    "instruction_following": 5,
}


def test_high_quality_response_passes():
    result = evaluate_response(GOOD_SCORES)
    assert result.decision == "Pass"
    assert result.score == 100.0


def test_critical_error_fails():
    result = evaluate_response(GOOD_SCORES, critical_error=True)
    assert result.decision == "Fail"


def test_low_quality_response_fails():
    scores = {key: 1 for key in GOOD_SCORES}
    result = evaluate_response(scores)
    assert result.decision == "Fail"


def test_medium_quality_response_needs_review():
    scores = {key: 3 for key in GOOD_SCORES}
    result = evaluate_response(scores)
    assert result.decision == "Review"


def test_missing_dimension_raises_error():
    with pytest.raises(ValueError):
        evaluate_response({"accuracy": 5})


def test_invalid_score_raises_error():
    scores = GOOD_SCORES.copy()
    scores["factual_accuracy"] = 6

    with pytest.raises(ValueError):
        evaluate_response(scores)
