from collections import defaultdict


def summarize(results):
    """
    Compute evaluation metrics for each model.
    """

    by_model = defaultdict(list)

    for record in results:
        by_model[record["model"]].append(record)

    summary = {}

    for model, records in by_model.items():

        latencies = sorted(
            record["latency"]
            for record in records
        )

        total_cost = sum(
            record["cost"]
            for record in records
        )

        summary[model] = {

            "n": len(records),

            "overall_accuracy":
                _average(records, "overall_score"),

            "correctness":
                _average(records, "correctness"),

            "faithfulness":
                _average(records, "faithfulness"),

            "completeness":
                _average(records, "completeness"),

            "total_cost":
                total_cost,

            "average_cost":
                total_cost / len(records),

            "average_latency":
                sum(latencies) / len(latencies),

            "p50_latency":
                latencies[len(latencies) // 2],

            "p95_latency":
                latencies[
                    int(len(latencies) * 0.95)
                ],

            "accuracy_by_difficulty":
                _average_by(records, "difficulty"),

            "accuracy_by_category":
                _average_by(records, "category")

        }

    return summary


def _average(records, metric):
    """
    Average a binary metric.
    """

    return (
        sum(record[metric] for record in records)
        / len(records)
    )


def _average_by(records, field):
    """
    Compute accuracy grouped by difficulty/category.
    """

    grouped = defaultdict(list)

    for record in records:

        grouped[record[field]].append(
            record["overall_score"]
        )

    return {

        key: sum(values) / len(values)

        for key, values in grouped.items()

    }