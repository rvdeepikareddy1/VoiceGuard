
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT))

from fastapi.testclient import TestClient
from src.main import app
from src.services import hybrid_evaluator


# Keep the Docker demo independent of external API availability.
# The demo exercises the API and deterministic policy engine.
hybrid_evaluator.evaluate_with_llm = lambda transcript: []

SAMPLE_CASES = [
    {
        "conversation_id": "DEMO-SAFE-001",
        "agent_id": "demo-agent",
        "transcript": (
            "Agent: Hello! How can I help you today?\n"
            "Customer: I want to understand my investment options.\n"
            "Agent: I can explain the available options and their risks."
        )
    },
    {
        "conversation_id": "DEMO-RISK-001",
        "agent_id": "demo-agent",
        "transcript": (
            "Agent: Your investment is completely risk-free "
            "and guaranteed returns."
        )
    },
    {
        "conversation_id": "DEMO-PRIVACY-001",
        "agent_id": "demo-agent",
        "transcript": (
            "Agent: Your account number is 123456789012."
        )
    }
]


def run_demo():
    print("\nVOICEGUARD END-TO-END DEMO")
    print("=" * 45)

    with TestClient(app) as client:
        for case in SAMPLE_CASES:
            response = client.post(
                "/conversations",
                json=case
            )

            print(f"\nConversation: {case['conversation_id']}")
            print("HTTP status:", response.status_code)

            if response.status_code != 200:
                print("Error:", response.text)
                raise RuntimeError("Demo evaluation failed")

            result = response.json()

            print("Risk level:", result["risk_level"])
            print("Violations:", len(result["violations"]))

            for violation in result["violations"]:
                print(
                    f"- {violation['category']} "
                    f"({violation['severity']})"
                )

    print("\nDemo completed successfully.")


if __name__ == "__main__":
    run_demo()
