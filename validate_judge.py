import json


# =====================================================
# Load Results
# =====================================================

RESULTS_PATH = "data/results/run_20260629_005835.json"
HUMAN_PATH = "data/human_eval/human_result.json"


with open(RESULTS_PATH, "r", encoding="utf-8") as f:
    results = json.load(f)

with open(HUMAN_PATH, "r", encoding="utf-8") as f:
    human_eval = json.load(f)


# =====================================================
# Convert Human Labels to Lookup Dictionary
# =====================================================

human_lookup = {
    f"{item['id']}:{item['model']}": item
    for item in human_eval
}


# =====================================================
# Agreement Counters
# =====================================================

metrics = [
    "correctness",
    "faithfulness",
    "completeness",
    "overall_score"
]

matches = {
    metric: 0
    for metric in metrics
}

total = 0

disagreements = []


# =====================================================
# Compare Human vs Judge
# =====================================================

for record in results:

    key = f"{record['id']}:{record['model']}"

    if key not in human_lookup:
        continue

    total += 1

    human = human_lookup[key]

    for metric in metrics:

        if record[metric] == human[metric]:
            matches[metric] += 1

        else:

            disagreements.append({

                "id": record["id"],

                "model": record["model"],

                "metric": metric,

                "human": human[metric],

                "judge": record[metric],

                "question": record["question"],

                "reference": record["reference"],

                "output": record["output"],

                "judge_reason": record["judge_reason"]

            })


# =====================================================
# Print Agreement
# =====================================================

print("\n" + "=" * 55)
print("Human vs LLM Judge Agreement")
print("=" * 55)

for metric in metrics:

    agreement = matches[metric] / total

    print(
        f"{metric.capitalize():15}"
        f": {matches[metric]}/{total}"
        f" ({agreement:.1%})"
    )

print("=" * 55)


# =====================================================
# Print Disagreements
# =====================================================

print(f"\nTotal disagreements: {len(disagreements)}\n")

for d in disagreements:

    print("-" * 60)

    print(f"Question : {d['id']}")

    print(f"Model    : {d['model']}")

    print(f"Metric   : {d['metric']}")

    print(f"Human    : {d['human']}")

    print(f"Judge    : {d['judge']}")

    print(f"\nQuestion:\n{d['question']}")

    print(f"\nReference:\n{d['reference']}")

    print(f"\nModel Answer:\n{d['output']}")

    print(f"\nJudge Reason:\n{d['judge_reason']}")

print("\nValidation Complete.")