import pytest
from src.models.policy import CompanyPolicy
from src.core.policy_rules import load_policies


def test_load_company_policies():
    policies = load_policies()

    assert len(policies.unsupported_claims) > 0
    assert len(policies.unauthorized_actions) > 0
    assert len(policies.privacy_patterns) > 0


def test_invalid_policy_rejected():
    with pytest.raises(ValueError):
        CompanyPolicy(
            unsupported_claims=[],
            unauthorized_actions=["transfer money without permission"],
            privacy_patterns=[r"\b\d{12}\b"]
        )


def test_missing_policy_field_rejected():
    with pytest.raises(ValueError):
        CompanyPolicy(
            unsupported_claims=["guaranteed returns"],
            unauthorized_actions=["withdraw money without permission"]
        )
