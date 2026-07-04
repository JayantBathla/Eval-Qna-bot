import glob
import json

import pandas as pd
import streamlit as st

from src.metrics import summarize


st.set_page_config(
    page_title="Notion Eval Harness",
    layout="wide"
)

st.title("📊 Notion RAG Evaluation Harness")

# ======================================================
# Select Evaluation Run
# ======================================================

runs = sorted(
    glob.glob("data/results/run_*.json"),
    reverse=True
)

if not runs:
    st.error("No evaluation runs found.")
    st.stop()

chosen = st.selectbox(
    "Select Evaluation Run",
    runs
)

with open(chosen, "r", encoding="utf-8") as f:
    records = json.load(f)

summary = summarize(records)

# ======================================================
# Overall Comparison
# ======================================================

st.header("📈 Model Comparison")

rows = []

for model, s in summary.items():

    rows.append({

        "Model": model,

        "Overall Accuracy":
            f"{s['overall_accuracy']:.1%}",

        "Correctness":
            f"{s['correctness']:.1%}",

        "Faithfulness":
            f"{s['faithfulness']:.1%}",

        "Completeness":
            f"{s['completeness']:.1%}",

        "Avg Cost":
            f"${s['average_cost']:.6f}",

        "Total Cost":
            f"${s['total_cost']:.6f}",

        "P50 Latency":
            f"{s['p50_latency']:.2f}s",

        "P95 Latency":
            f"{s['p95_latency']:.2f}s"

    })

st.dataframe(
    pd.DataFrame(rows),
    use_container_width=True
)

# ======================================================
# Accuracy by Difficulty
# ======================================================

st.header("📚 Accuracy by Difficulty")

difficulty_df = pd.DataFrame({
    model: s["accuracy_by_difficulty"]
    for model, s in summary.items()
}).T

st.bar_chart(difficulty_df)

# ======================================================
# Accuracy by Category
# ======================================================

st.header("📂 Accuracy by Category")

category_df = pd.DataFrame({
    model: s["accuracy_by_category"]
    for model, s in summary.items()
}).T

st.bar_chart(category_df)

# ======================================================
# Question Explorer
# ======================================================

st.header("🔍 Inspect Individual Answers")

question_ids = sorted(
    list(
        set(r["id"] for r in records)
    )
)

selected = st.selectbox(
    "Question",
    question_ids
)

selected_records = [
    r for r in records
    if r["id"] == selected
]

col1, col2 = st.columns(2)

for column, record in zip(
    [col1, col2],
    selected_records
):

    with column:

        st.subheader(record["model"].upper())

        st.markdown("### Question")

        st.write(record["question"])

        st.markdown("### Reference")

        st.write(record["reference"])

        st.markdown("### Model Answer")

        st.write(record["output"])

        st.markdown("### Judge Evaluation")

        st.write(
            f"Overall: **{record['overall_score']}**"
        )

        st.write(
            f"Correctness: **{record['correctness']}**"
        )

        st.write(
            f"Faithfulness: **{record['faithfulness']}**"
        )

        st.write(
            f"Completeness: **{record['completeness']}**"
        )

        st.write(
            f"Judge Reason: {record['judge_reason']}"
        )

        st.markdown("### Performance")

        st.write(
            f"Latency: {record['latency']:.2f} seconds"
        )

        st.write(
            f"Cost: ${record['cost']:.6f}"
        )

        st.markdown("---")