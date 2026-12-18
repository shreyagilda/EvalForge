import pandas as pd
from evalforge.metrics import mean_dimension_scores, reviewer_kappa, overall_score, DIMENSIONS
from evalforge.validation import validate_evaluation

def test_overall_score():
    row = {key: 4 for key in DIMENSIONS}
    assert overall_score(row) == 4.0

def test_mean_dimension_scores():
    df = pd.DataFrame([{key: 4 for key in DIMENSIONS}, {key: 2 for key in DIMENSIONS}])
    assert (mean_dimension_scores(df) == 3).all()

def test_reviewer_kappa_needs_overlap():
    df = pd.DataFrame([
        {"sample_id": "s1", "reviewer": "a", "decision": "Accept"},
        {"sample_id": "s1", "reviewer": "b", "decision": "Accept"},
        {"sample_id": "s2", "reviewer": "a", "decision": "Reject"},
        {"sample_id": "s2", "reviewer": "b", "decision": "Reject"},
    ])
    assert reviewer_kappa(df) == 1.0

def test_validation_requires_evidence_for_unsupported_claim():
    data = {
        "reviewer": "r1", "decision": "Reject", "rationale": "Unsupported claim",
        "has_unsupported_claim": True, "evidence_note": "",
        **{key: 2 for key in DIMENSIONS}
    }
    assert any("Evidence note" in error for error in validate_evaluation(data))
