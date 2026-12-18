# EvalForge - Human-in-the-Loop LLM Evaluation Framework

EvalForge is a portfolio-ready project for evaluating LLM-generated responses using structured human review. It supports:
- Rubric-based scoring for factual accuracy, relevance, completeness, grammar, and instruction following.
- Overall decisions: Accept, Needs Revision, Reject.
- Hallucination / unsupported-claim tagging with evidence notes.
- Pairwise response preference evaluation.
- Edge-case documentation.
- Reviewer agreement analysis (Cohen's kappa for categorical decisions).
- CSV import/export and a Streamlit dashboard.
- SQLite persistence for submitted evaluations.

> **Important:** EvalForge is an evaluation workflow, not proof that a model is factually correct. Human reviewers must use the supplied reference/context and record evidence. Do not report benchmark results until you have run the project and collected real annotations.

## Quick start

```bash
python -m venv .venv
# Windows: .venv\Scripts\activate
# macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
streamlit run app.py
```

Open the local URL shown by Streamlit.

## Project structure

```text
EvalForge/
├── app.py
├── data/
│   └── sample_evaluation_dataset.csv
├── docs/
│   ├── annotation_guidelines.md
│   ├── evaluation_rubric.md
│   ├── edge_cases.md
│   └── methodology.md
├── evalforge/
│   ├── __init__.py
│   ├── database.py
│   ├── metrics.py
│   └── validation.py
├── reports/
│   └── .gitkeep
├── tests/
│   └── test_metrics.py
├── .gitignore
└── requirements.txt
```

## Workflow

1. Review a sample containing a question, context, reference answer, and model response.
2. Score five dimensions from 1–5.
3. Select an overall decision and identify any unsupported claim.
4. Explain the decision with evidence.
5. Submit the evaluation; it is saved in a local SQLite database.
6. Use Analytics to inspect score distributions, decision rates, common issue tags, and reviewer agreement.
7. Export the collected evaluations to CSV.

## Data format

The CSV import expects these columns:

- `sample_id`
- `question`
- `context`
- `reference_answer`
- `model_response`
- `category`

The included sample data is synthetic and intended for practice. Replace or extend it with properly licensed data and document its source.

## 📸 Project Screenshots

### 1. Evaluation Dashboard
![EvalForge Evaluation](screenshots/evaluation.png)

### 2. Analytics Dashboard
![EvalForge Analytics](screenshots/analytics.png)

### 3. Dataset & Guidelines
![EvalForge Dataset](screenshots/dataset.png)

## Metrics

- **Mean dimension score:** average of submitted 1–5 scores.
- **Decision distribution:** share of Accept / Needs Revision / Reject decisions.
- **Issue frequency:** count of selected issue tags.
- **Cohen's kappa:** agreement between two reviewers on the same sample's categorical decision. Kappa is only computed when at least two reviewers have overlapping samples.

A high score is not automatically a high-quality model. Reviewers should consider task-specific risk, evidence, and annotation guidelines.

## Responsible use and portfolio evidence

Before publishing:
- Add your own screenshots.
- Run the tests.
- Annotate a meaningful sample set yourself.
- Ask a second reviewer to independently label overlapping examples.
- Report actual counts and measured metrics only.
- Do not upload confidential, personal, or proprietary data.
- Keep API keys out of source control if you later add model integrations.

## Future extensions

- Optional LLM response generation through a provider API.
- Blind pairwise comparison.
- Multi-reviewer adjudication queue.
- Dataset versioning and audit logs.
- JSONL export for downstream training workflows.
