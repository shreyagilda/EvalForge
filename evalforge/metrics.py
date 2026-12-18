from __future__ import annotations

from typing import Iterable
import pandas as pd
from sklearn.metrics import cohen_kappa_score

DIMENSIONS = [
    "factual_accuracy",
    "relevance",
    "completeness",
    "grammar",
    "instruction_following",
]

def mean_dimension_scores(df: pd.DataFrame) -> pd.Series:
    """Return mean 1–5 score for each rubric dimension."""
    if df.empty:
        return pd.Series(dtype=float)
    present = [c for c in DIMENSIONS if c in df.columns]
    return df[present].apply(pd.to_numeric, errors="coerce").mean()

def decision_distribution(df: pd.DataFrame) -> pd.Series:
    if df.empty or "decision" not in df:
        return pd.Series(dtype=int)
    return df["decision"].value_counts()

def issue_frequency(df: pd.DataFrame) -> pd.Series:
    if df.empty or "issue_tags" not in df:
        return pd.Series(dtype=int)
    tags = []
    for value in df["issue_tags"].dropna():
        tags.extend([x.strip() for x in str(value).split(";") if x.strip()])
    return pd.Series(tags).value_counts() if tags else pd.Series(dtype=int)

def reviewer_kappa(df: pd.DataFrame) -> float | None:
    """Cohen's kappa over overlapping sample IDs for the first two reviewers."""
    needed = {"sample_id", "reviewer", "decision"}
    if df.empty or not needed.issubset(df.columns):
        return None
    reviewers = sorted(df["reviewer"].dropna().astype(str).unique())
    if len(reviewers) < 2:
        return None
    a = df[df["reviewer"].astype(str) == reviewers[0]][["sample_id", "decision"]]
    b = df[df["reviewer"].astype(str) == reviewers[1]][["sample_id", "decision"]]
    merged = a.merge(b, on="sample_id", suffixes=("_a", "_b"))
    if len(merged) < 2:
        return None
    return float(cohen_kappa_score(merged["decision_a"], merged["decision_b"]))

def overall_score(row: dict) -> float:
    values = [float(row[k]) for k in DIMENSIONS if row.get(k) is not None]
    return round(sum(values) / len(values), 2) if values else 0.0
