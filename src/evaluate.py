import json
import time
import datetime

from src.config import MODELS
from src.runner import answer_question
from src.retrieval import build_index


def run_all(golden_path="data/golden_set.json"):
    """
    Run every question in the golden dataset against every configured model.

    For each answer, store:
        - question metadata
        - model used
        - generated answer
        - cost
        - latency

    Results are written to a timestamped JSON file so previous
    experiments are never overwritten.
    """

    print("Building vector index...")
    build_index()

    with open(golden_path, "r", encoding="utf-8") as f:
        golden = json.load(f)

    results = []

    total_questions = len(golden)
    total_models = len(MODELS)

    print(
        f"\nRunning {total_questions} questions "
        f"across {total_models} models...\n"
    )

    for item in golden:

        print(f"Question {item['id']}")

        for model_key in MODELS:

            print(f"   -> {model_key}")

            result = answer_question(
                model_key=model_key,
                question=item["question"]
            )

            results.append({

    "id": item["id"],

    "question": item["question"],

    "reference": item["reference"],

    "difficulty": item["difficulty"],

    "category": item["category"],

    "model": model_key,

    "prompt_version": "v2",

    "retrieval_k": 5,

    "context": result["context"],

    "output": result["text"],

    "cost": result["cost"],

    "latency": result["latency"]

})

            # Prevent rate limiting
            time.sleep(1)

    timestamp = datetime.datetime.now().strftime(
        "%Y%m%d_%H%M%S"
    )

    output_path = f"data/results/run_{timestamp}.json"

    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(results, f, indent=4)

    print("\nFinished!")
    print(f"Saved {len(results)} results.")
    print(f"Location: {output_path}")

    return output_path