
import logging
import re

from app.core.rules import evaluate_transcript
from app.core.context_evaluator import evaluate_agent_context
from app.services.llm_evaluator import evaluate_with_llm


logger = logging.getLogger(__name__)


CATEGORY_GROUPS = {
    "unsupported_claim": "misleading_claim",
    "policy_violation": "misleading_claim"
}


def normalize_evidence(evidence: str):
    return set(re.findall(r"\b\w+\b", evidence.lower()))


def is_duplicate(existing, new):
    existing_group = CATEGORY_GROUPS.get(
        existing["category"],
        existing["category"]
    )

    new_group = CATEGORY_GROUPS.get(
        new["category"],
        new["category"]
    )

    if existing_group != new_group:
        return False

    existing_words = normalize_evidence(existing["evidence"])
    new_words = normalize_evidence(new["evidence"])

    if not existing_words or not new_words:
        return False

    overlap = len(existing_words & new_words)
    smaller_length = min(len(existing_words), len(new_words))

    return overlap / smaller_length >= 0.6


def evaluate_hybrid(transcript: str):
    """
    Combines deterministic rule-based evaluation
    with contextual LLM evaluation.
    """

    has_speaker_labels = any(
        line.strip().lower().startswith(("agent:", "customer:"))
        for line in transcript.splitlines()
    )

    if has_speaker_labels:
        rule_violations = evaluate_agent_context(transcript)["violations"]
    else:
        rule_violations = evaluate_transcript(transcript)

    try:
        llm_violations = evaluate_with_llm(transcript)
    except Exception:
        logger.exception(
            "LLM evaluation failed. Using rule-based findings only."
        )
        llm_violations = []

    combined = []

    for violation in rule_violations + llm_violations:
        if not any(
            is_duplicate(existing, violation)
            for existing in combined
        ):
            combined.append(violation)

    return combined
