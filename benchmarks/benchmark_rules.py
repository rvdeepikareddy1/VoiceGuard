
import platform
import statistics
import sys
import time
from pathlib import Path

# Add the project root to Python's import path.
PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT))

from src.core.rules import evaluate_transcript


TRANSCRIPTS = [
    "Agent: Hello, how can I help you today?",
    "Agent: Your investment has guaranteed returns.",
    "Agent: I will transfer money without permission.",
    "Customer: My account number is 123456789012.",
    "Agent: I cannot perform unauthorized actions."
]


def run_benchmark(iterations=10000):
    durations = []

    start_total = time.perf_counter()

    for i in range(iterations):
        transcript = TRANSCRIPTS[i % len(TRANSCRIPTS)]

        start = time.perf_counter()
        evaluate_transcript(transcript)
        durations.append(time.perf_counter() - start)

    total_time = time.perf_counter() - start_total

    sorted_durations = sorted(durations)

    p95_index = int(0.95 * len(sorted_durations))
    p99_index = int(0.99 * len(sorted_durations))

    print("\nVOICEGUARD RULE ENGINE BENCHMARK")
    print("--------------------------------")
    print("Python:", platform.python_version())
    print("Platform:", platform.platform())
    print("Iterations:", iterations)
    print(f"Total time: {total_time:.4f} seconds")
    print(f"Throughput: {iterations / total_time:.2f} audits/second")
    print(
        f"Average latency: "
        f"{statistics.mean(durations) * 1000:.4f} ms"
    )
    print(
        f"P95 latency: "
        f"{sorted_durations[p95_index] * 1000:.4f} ms"
    )
    print(
        f"P99 latency: "
        f"{sorted_durations[p99_index] * 1000:.4f} ms"
    )


if __name__ == "__main__":
    run_benchmark(iterations=100000)
