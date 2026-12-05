
import json
import sys
import time
from pathlib import Path

from sklearn.metrics import (
    accuracy_score,
    precision_score,
    recall_score,
    f1_score,
    confusion_matrix,
)

PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT))

from src.services.hybrid_evaluator import evaluate_hybrid


DATASET_PATH = PROJECT_ROOT / "benchmarks" / "evaluation_cases.json"


def run_evaluation():
    with open(DATASET_PATH, "r", encoding="utf-8") as file:
        cases = json.load(file)

    expected = []
    predicted = []

    print("\nVOICEGUARD DATASET EVALUATION")
    print("=" * 55)

    start_time = time.perf_counter()

    for case in cases:
        violations = evaluate_hybrid(case["transcript"])

        actual_violation = len(violations) > 0

        expected.append(int(case["expected_violation"]))
        predicted.append(int(actual_violation))

        detected_categories = sorted({
            violation["category"]
            for violation in violations
        })

        print(f"\nCase: {case['id']}")
        print(f"Description: {case['description']}")
        print(f"Expected violation: {case['expected_violation']}")
        print(f"Detected violation: {actual_violation}")
        print(f"Detected categories: {detected_categories}")

    total_time = time.perf_counter() - start_time

    accuracy = accuracy_score(expected, predicted)
    precision = precision_score(
        expected, predicted, zero_division=0
    )
    recall = recall_score(
        expected, predicted, zero_division=0
    )
    f1 = f1_score(
        expected, predicted, zero_division=0
    )

    tn, fp, fn, tp = confusion_matrix(
        expected, predicted, labels=[0, 1]
    ).ravel()

    print("\n" + "=" * 55)
    print("EVALUATION METRICS")
    print("=" * 55)

    print(f"Total cases: {len(cases)}")
    print(f"Accuracy:  {accuracy:.2%}")
    print(f"Precision: {precision:.2%}")
    print(f"Recall:    {recall:.2%}")
    print(f"F1-score:  {f1:.2%}")

    print("\nCONFUSION MATRIX")
    print(f"True negatives:  {tn}")
    print(f"False positives: {fp}")
    print(f"False negatives: {fn}")
    print(f"True positives:  {tp}")

    print(f"\nTotal evaluation time: {total_time:.2f} seconds")


if __name__ == "__main__":
    run_evaluation()
