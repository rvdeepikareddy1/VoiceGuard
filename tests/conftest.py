import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))


@pytest.fixture(autouse=True)
def mock_llm_during_tests(monkeypatch):
    from src.services import hybrid_evaluator

    monkeypatch.setattr(
        hybrid_evaluator,
        "evaluate_with_llm",
        lambda transcript: []
    )
