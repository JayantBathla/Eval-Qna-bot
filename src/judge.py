import json

from src.runner import call_model


# =====================================================
# Evaluation Rubric
# =====================================================

RUBRIC = """
You are evaluating the output of a Retrieval-Augmented Generation (RAG) system.

Question:
{question}

Retrieved Context:
{context}

Reference Answer:
{reference}

Model Answer:
{output}

Evaluate the answer on the following dimensions.

1. Correctness
- Score 1 if the model answer conveys the same meaning as the reference answer, even if the wording is different.
- Otherwise score 0.

2. Faithfulness
- Score 1 if every factual claim is supported by the retrieved context.
- Score 0 if the answer hallucinates or invents information not present in the context.

3. Completeness
- Score 1 if the important information from the reference answer is covered.
- Score 0 if important information is missing.

4. Overall Score
- Score 1 only if the answer is correct, faithful, and sufficiently complete.
- Otherwise score 0.

Respond ONLY with valid JSON.

{{
    "correctness": 0,
    "faithfulness": 0,
    "completeness": 0,
    "overall_score": 0,
    "reason": "One concise sentence."
}}
"""


# =====================================================
# Judge One Answer
# =====================================================

def judge_one(record, judge_model="gpt"):
    """
    Evaluate a single answer using an LLM judge.
    """

    prompt = RUBRIC.format(
        question=record["question"],
        context="\n\n".join(record["context"]),
        reference=record["reference"],
        output=record["output"]
    )

    response = call_model(
        judge_model,
        prompt
    )

    raw = response["text"]

    try:

        # Remove markdown fences if the model returns them
        raw = (
            raw.strip()
            .replace("```json", "")
            .replace("```", "")
            .strip()
        )

        verdict = json.loads(raw)

    except Exception:

        verdict = {
            "correctness": 0,
            "faithfulness": 0,
            "completeness": 0,
            "overall_score": 0,
            "reason": "Judge returned invalid JSON."
        }

    return verdict


# =====================================================
# Judge Entire Evaluation Run
# =====================================================

def judge_run(results_path):
    """
    Evaluate every answer in a completed evaluation run.
    """

    with open(results_path, "r", encoding="utf-8") as f:
        results = json.load(f)

    print(f"Judging {len(results)} answers...\n")

    for i, record in enumerate(results, start=1):

        print(
            f"[{i}/{len(results)}] "
            f"{record['model']} - {record['id']}"
        )

        verdict = judge_one(record)

        record["correctness"] = verdict["correctness"]
        record["faithfulness"] = verdict["faithfulness"]
        record["completeness"] = verdict["completeness"]
        record["overall_score"] = verdict["overall_score"]
        record["judge_reason"] = verdict["reason"]

    with open(results_path, "w", encoding="utf-8") as f:
        json.dump(results, f, indent=4)

    print("\nFinished judging.")
    print(f"Updated file: {results_path}")

    return results_path