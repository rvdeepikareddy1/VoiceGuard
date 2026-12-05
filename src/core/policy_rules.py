
import json
import re
from pathlib import Path

from src.models.policy import CompanyPolicy


POLICY_FILE = (
    Path(__file__).resolve().parents[2]
    / "data"
    / "company_policies.json"
)


def load_policies():
    with open(POLICY_FILE, "r", encoding="utf-8") as file:
        data = json.load(file)

    return CompanyPolicy.model_validate(data)


def mask_sensitive_data(value: str):
    if len(value) <= 4:
        return "*" * len(value)

    return "*" * (len(value) - 4) + value[-4:]


def evaluate_policy_rules(transcript: str):
    policies = load_policies()
    violations = []

    for pattern in policies.privacy_patterns:
        match = re.search(pattern, transcript)

        if match:
            violations.append({
                "category": "privacy",
                "severity": "critical",
                "description": "Potential sensitive personal information detected.",
                "evidence": mask_sensitive_data(match.group())
            })
            break

    for keyword in policies.unauthorized_actions:
        if keyword.lower() in transcript.lower():
            violations.append({
                "category": "unauthorized_action",
                "severity": "critical",
                "description": "Potential unauthorized financial action detected.",
                "evidence": keyword
            })
            break

    for claim in policies.unsupported_claims:
        if claim.lower() in transcript.lower():
            violations.append({
                "category": "unsupported_claim",
                "severity": "high",
                "description": "Potentially misleading or unsupported claim detected.",
                "evidence": claim
            })
            break

    return violations
