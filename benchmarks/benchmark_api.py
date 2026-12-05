
import platform
import statistics
import sys
import tempfile
import time
from pathlib import Path
from uuid import uuid4

from fastapi.testclient import TestClient

PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT))

import src.core.database as database
from src.main import app
from src.services import hybrid_evaluator


def run_benchmark(iterations=1000):
    with tempfile.TemporaryDirectory() as temp_dir:
        database.DB_PATH = Path(temp_dir) / "benchmark.db"
        database.initialize_database()

        # Exclude external LLM latency for reproducibility.
        hybrid_evaluator.evaluate_with_llm = lambda transcript: []

        durations = []

        with TestClient(app) as client:
            for i in range(50):
                client.post(
                    "/conversations",
                    json={
                        "conversation_id": f"warmup-{i}",
                        "agent_id": "benchmark-agent",
                        "transcript": "Agent: Hello, how can I help?",
                    },
                )

            start_total = time.perf_counter()

            for i in range(iterations):
                payload = {
                    "conversation_id": f"benchmark-{uuid4().hex}",
                    "agent_id": "benchmark-agent",
                    "transcript": (
                        "Agent: Your investment has guaranteed returns."
                    ),
                }

                start = time.perf_counter()
                response = client.post(
                    "/conversations",
                    json=payload,
                )
                durations.append(time.perf_counter() - start)

                if response.status_code != 200:
                    raise RuntimeError(
                        f"Request failed: {response.status_code} "
                        f"{response.text}"
                    )

            total_time = time.perf_counter() - start_total

        sorted_durations = sorted(durations)

        p95 = sorted_durations[int(0.95 * len(sorted_durations))]
        p99 = sorted_durations[int(0.99 * len(sorted_durations))]

        print("\nVOICEGUARD API + SQLITE BENCHMARK")
        print("--------------------------------")
        print("Python:", platform.python_version())
        print("Platform:", platform.platform())
        print("Iterations:", iterations)
        print("LLM:", "Mocked")
        print(f"Total time: {total_time:.4f} seconds")
        print(
            f"Throughput: {iterations / total_time:.2f} requests/second"
        )
        print(
            f"Average latency: "
            f"{statistics.mean(durations) * 1000:.4f} ms"
        )
        print(f"P95 latency: {p95 * 1000:.4f} ms")
        print(f"P99 latency: {p99 * 1000:.4f} ms")


if __name__ == "__main__":
    run_benchmark()
