
from pathlib import Path

import pandas as pd
import plotly.express as px
import streamlit as st

from evalforge.database import (
    save_evaluation,
    save_pairwise,
    load_evaluations,
    load_pairwise,
)
from evalforge.metrics import (
    DIMENSIONS,
    mean_dimension_scores,
    decision_distribution,
    issue_frequency,
    reviewer_kappa,
    overall_score,
)
from evalforge.validation import (
    validate_evaluation,
    REQUIRED_SAMPLE_COLUMNS,
)
from evalforge.decision_engine import evaluate_response


st.set_page_config(
    page_title="EvalForge",
    page_icon="🧪",
    layout="wide",
)

DATA_PATH = Path("data/sample_evaluation_dataset.csv")
DEFAULT_DATA = pd.read_csv(DATA_PATH)

st.title("🧪 EvalForge")
st.caption("Human-in-the-loop evaluation for LLM-generated responses")
st.markdown(
    "Evaluate response quality, record evidence, compare alternatives, "
    "and audit reviewer consistency."
)

if "dataset" not in st.session_state:
    st.session_state.dataset = DEFAULT_DATA.copy()


with st.sidebar:
    st.header("Workspace")
    page = st.radio(
        "Navigate",
        [
            "Evaluate responses",
            "Pairwise comparison",
            "Analytics",
            "Dataset & guidelines",
        ],
    )
    st.divider()
    st.caption("Portfolio project · Synthetic practice data")


def get_sample(sample_id):
    rows = st.session_state.dataset[
        st.session_state.dataset["sample_id"].astype(str)
        == str(sample_id)
    ]
    return rows.iloc[0].to_dict() if not rows.empty else None


# --------------------------------------------------
# PAGE 1: EVALUATE RESPONSES
# --------------------------------------------------

if page == "Evaluate responses":

    st.subheader("Response evaluation")

    sample_ids = (
        st.session_state.dataset["sample_id"].astype(str).tolist()
    )

    selected_id = st.selectbox("Select sample", sample_ids)
    sample = get_sample(selected_id)

    left, right = st.columns(2)

    with left:
        st.markdown("#### User question")
        st.info(sample["question"])

        st.markdown("#### Supporting context")
        st.write(
            sample["context"]
            if sample["context"]
            else "No context supplied."
        )

        st.markdown("#### Reference answer")
        st.success(
            sample["reference_answer"]
            if sample["reference_answer"]
            else "No reference answer supplied."
        )

    with right:
        st.markdown("#### Model response")
        st.warning(sample["model_response"])

    st.divider()
    st.markdown("#### Reviewer assessment")

    reviewer = st.text_input(
        "Reviewer ID",
        placeholder="e.g. reviewer_01",
    )

    cols = st.columns(5)

    labels = {
        "factual_accuracy": "Factual accuracy",
        "relevance": "Relevance",
        "completeness": "Completeness",
        "grammar": "Grammar",
        "instruction_following": "Instruction following",
    }

    scores = {}

    for col, key in zip(cols, DIMENSIONS):
        with col:
            scores[key] = st.select_slider(
                labels[key],
                options=[1, 2, 3, 4, 5],
                value=3,
                help="1 = poor, 5 = excellent",
            )

    decision = st.radio(
        "Overall human reviewer decision",
        ["Accept", "Needs Revision", "Reject"],
        horizontal=True,
    )

    issue_options = [
        "Hallucination / unsupported claim",
        "Irrelevant content",
        "Missing information",
        "Instruction violation",
        "Grammar / readability",
        "Contradiction",
        "Unsafe or inappropriate content",
        "Ambiguous prompt",
        "Other",
    ]

    issue_tags = st.multiselect("Issue tags", issue_options)

    has_unsupported = st.checkbox(
        "I identified at least one unsupported claim"
    )

    evidence_note = st.text_area(
        "Evidence note (required if unsupported claim is flagged)",
        placeholder=(
            "Quote the claim and explain which context/reference "
            "evidence does not support it."
        ),
    )

    rationale = st.text_area(
        "Decision rationale",
        placeholder=(
            "Explain the main reasons for your scores and decision."
        ),
    )

    preview = {
        **scores,
        "reviewer": reviewer,
        "decision": decision,
        "rationale": rationale,
        "has_unsupported_claim": has_unsupported,
        "evidence_note": evidence_note,
    }

    st.metric(
        "Average rubric score",
        f"{overall_score(preview):.2f} / 5",
    )

    # Automated evaluation
    automated_result = evaluate_response(
        scores,
        critical_error=has_unsupported,
    )

    st.divider()
    st.markdown("#### Automated quality assessment")

    col1, col2 = st.columns(2)

    with col1:
        st.metric(
            "Automated quality score",
            f"{automated_result.score:.2f}%",
        )

    with col2:
        st.metric(
            "Automated decision",
            automated_result.decision,
        )

    st.caption(automated_result.reason)

    st.info(
        "The automated decision is separate from the human reviewer's "
        "decision. Both are stored for comparison."
    )

    # Save evaluation
    if st.button("Submit evaluation", type="primary"):

        errors = validate_evaluation(preview)

        if errors:
            for error in errors:
                st.error(error)

        else:
            record = {
                "sample_id": str(selected_id),
                "reviewer": reviewer.strip(),
                **scores,
                "decision": decision,
                "automated_score": automated_result.score,
                "automated_decision": automated_result.decision,
                "automated_reason": automated_result.reason,
                "issue_tags": ";".join(issue_tags),
                "has_unsupported_claim": has_unsupported,
                "evidence_note": evidence_note.strip(),
                "rationale": rationale.strip(),
            }

            save_evaluation(record)

            st.success(
                "Evaluation saved to the local EvalForge database."
            )


# --------------------------------------------------
# PAGE 2: PAIRWISE COMPARISON
# --------------------------------------------------

elif page == "Pairwise comparison":

    st.subheader("Pairwise response comparison")

    st.write(
        "Compare two candidate responses to the same prompt. "
        "Judge quality, not length or writing style alone."
    )

    sample_ids = (
        st.session_state.dataset["sample_id"].astype(str).tolist()
    )

    selected_id = st.selectbox(
        "Select comparison sample",
        sample_ids,
        key="pair_sample",
    )

    sample = get_sample(selected_id)

    st.markdown("#### Question")
    st.info(sample["question"])

    st.markdown("#### Context")
    st.write(sample["context"])

    st.markdown("#### Candidate A")
    st.write(sample["model_response"])

    candidate_b = st.text_area(
        "Candidate B (enter an alternative response)",
        height=150,
        placeholder="Paste or write a second candidate response.",
    )

    reviewer = st.text_input(
        "Reviewer ID",
        key="pair_reviewer",
        placeholder="e.g. reviewer_01",
    )

    preference = st.radio(
        "Which response is better?",
        ["A", "B", "Tie", "Both unacceptable"],
        horizontal=True,
    )

    rationale = st.text_area(
        "Why did you choose this outcome?",
        key="pair_rationale",
    )

    if st.button("Save pairwise judgment", type="primary"):

        if (
            not reviewer.strip()
            or not candidate_b.strip()
            or not rationale.strip()
        ):
            st.error(
                "Reviewer ID, Candidate B, and rationale are required."
            )

        else:
            save_pairwise(
                {
                    "sample_id": str(selected_id),
                    "reviewer": reviewer.strip(),
                    "preference": preference,
                    "rationale": rationale.strip(),
                }
            )

            st.success("Pairwise judgment saved.")


# --------------------------------------------------
# PAGE 3: ANALYTICS
# --------------------------------------------------

elif page == "Analytics":

    st.subheader("Evaluation analytics")

    df = load_evaluations()
    pair_df = load_pairwise()

    if df.empty:

        st.info(
            "No evaluations yet. Submit a few reviews to populate "
            "the dashboard."
        )

    else:

        c1, c2, c3, c4 = st.columns(4)

        c1.metric("Evaluations", len(df))
        c2.metric("Unique reviewers", df["reviewer"].nunique())
        c3.metric(
            "Unsupported claims flagged",
            int(df["has_unsupported_claim"].sum()),
        )
        c4.metric(
            "Mean rubric score",
            f"{df[DIMENSIONS].mean().mean():.2f}/5",
        )

        # Human reviewer decisions
        scores_df = (
            mean_dimension_scores(df)
            .rename_axis("Dimension")
            .reset_index(name="Mean score")
        )

        st.plotly_chart(
            px.bar(
                scores_df,
                x="Dimension",
                y="Mean score",
                range_y=[0, 5],
                title="Average score by evaluation dimension",
            ),
            use_container_width=True,
        )

        decisions = (
            decision_distribution(df)
            .rename_axis("Decision")
            .reset_index(name="Count")
        )

        st.plotly_chart(
            px.pie(
                decisions,
                names="Decision",
                values="Count",
                title="Human reviewer decision distribution",
            ),
            use_container_width=True,
        )

        # Automated decisions
        if "automated_decision" in df.columns:

            automated_df = df.dropna(
                subset=["automated_decision"]
            )

            if not automated_df.empty:

                st.markdown("#### Automated decision distribution")

                automated_counts = (
                    automated_df["automated_decision"]
                    .value_counts()
                    .rename_axis("Automated decision")
                    .reset_index(name="Count")
                )

                st.plotly_chart(
                    px.pie(
                        automated_counts,
                        names="Automated decision",
                        values="Count",
                        title="Automated Pass / Review / Fail distribution",
                    ),
                    use_container_width=True,
                )

                if "automated_score" in automated_df.columns:
                    st.metric(
                        "Mean automated quality score",
                        f"{automated_df['automated_score'].mean():.2f}%",
                    )

        # Issue frequency
        issues = issue_frequency(df)

        if not issues.empty:

            issue_df = (
                issues.rename_axis("Issue")
                .reset_index(name="Count")
            )

            st.plotly_chart(
                px.bar(
                    issue_df,
                    x="Issue",
                    y="Count",
                    title="Most frequent issue tags",
                ),
                use_container_width=True,
            )

        # Reviewer agreement
        kappa = reviewer_kappa(df)

        st.metric(
            "Cohen's kappa (first two reviewers, overlapping samples)",
            f"{kappa:.3f}"
            if kappa is not None
            else "Not enough overlapping reviewer data",
        )

        st.caption(
            "Interpret kappa with the task context and class distribution; "
            "do not treat it as a standalone quality verdict."
        )

        # Saved evaluations
        st.markdown("#### Saved evaluations")

        st.dataframe(
            df,
            use_container_width=True,
            hide_index=True,
        )

        st.download_button(
            "Download evaluations CSV",
            df.to_csv(index=False).encode("utf-8"),
            file_name="evalforge_evaluations.csv",
            mime="text/csv",
        )

    # Pairwise analytics
    if not pair_df.empty:

        st.markdown("#### Pairwise judgments")

        st.dataframe(
            pair_df,
            use_container_width=True,
            hide_index=True,
        )

        st.download_button(
            "Download pairwise CSV",
            pair_df.to_csv(index=False).encode("utf-8"),
            file_name="evalforge_pairwise.csv",
            mime="text/csv",
        )


# --------------------------------------------------
# PAGE 4: DATASET & GUIDELINES
# --------------------------------------------------

elif page == "Dataset & guidelines":

    st.subheader("Dataset and annotation guidance")

    uploaded = st.file_uploader(
        "Upload a CSV dataset",
        type=["csv"],
    )

    if uploaded:

        try:
            candidate = pd.read_csv(uploaded).fillna("")

            missing = [
                c for c in REQUIRED_SAMPLE_COLUMNS
                if c not in candidate.columns
            ]

            if missing:

                st.error(
                    f"Missing required columns: {', '.join(missing)}"
                )

            else:

                st.session_state.dataset = candidate

                st.success(
                    f"Loaded {len(candidate)} samples for this session."
                )

        except Exception as exc:

            st.error(f"Could not read CSV: {exc}")

    st.caption(
        "Uploaded data is held in the current Streamlit session. "
        "The included starter dataset remains available in the repository."
    )

    st.markdown("#### Dataset preview")

    st.dataframe(
        st.session_state.dataset,
        use_container_width=True,
        hide_index=True,
    )

    st.markdown("#### Annotation documents")

    for path, title in [
        ("docs/annotation_guidelines.md", "Annotation guidelines"),
        ("docs/evaluation_rubric.md", "Evaluation rubric"),
        ("docs/edge_cases.md", "Edge-case handling"),
        ("docs/methodology.md", "Methodology and metric notes"),
    ]:

        with st.expander(title):
            st.markdown(
                Path(path).read_text(encoding="utf-8")
            )
