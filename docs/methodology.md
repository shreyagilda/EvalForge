# Methodology and Metric Notes

## Dataset design
The starter dataset is synthetic. For a meaningful portfolio study, create a balanced dataset containing:
- Fully supported answers.
- Partially supported answers.
- Irrelevant answers.
- Incomplete answers.
- Unsupported claims.
- Instruction-following failures.
- Ambiguous questions.

Keep a separate answer key or adjudicated reference labels for any quantitative accuracy claim.

## Human evaluation protocol
1. Create written guidelines before annotation.
2. Have reviewers label a shared subset independently.
3. Do not show one reviewer's labels to the other before submission.
4. Compare disagreements.
5. Adjudicate disagreements and update the guidelines when necessary.
6. Re-run a subset after guideline changes.

## Metrics
- Dimension mean: arithmetic mean of reviewer scores for a rubric dimension.
- Decision distribution: counts and proportions of Accept, Needs Revision, and Reject.
- Issue frequency: count of issue tags.
- Cohen's kappa: chance-adjusted agreement for two reviewers on categorical decisions.

Kappa can be affected by class imbalance and prevalence. Always report sample count and the class distribution alongside it. For more than two reviewers or missing labels, consider an appropriate alternative agreement statistic.

## Reporting template
- Dataset source and license:
- Number of samples:
- Number of reviewers:
- Shared samples:
- Annotation guideline version:
- Mean score by dimension:
- Decision distribution:
- Cohen's kappa and overlap count:
- Most common issue categories:
- Disagreements and adjudication:
- Limitations:
