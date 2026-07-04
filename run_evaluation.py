from src.evaluate import run_all
from src.judge import judge_run


def main():
    print("Starting evaluation...\n")

    results_path = run_all()

    print("\nStarting judging...\n")

    judge_run(results_path)

    print("\nEvaluation complete!")


if __name__ == "__main__":
    main()