from src.core.policy_rules import evaluate_policy_rules


def evaluate_transcript(transcript: str):
    return evaluate_policy_rules(transcript)
