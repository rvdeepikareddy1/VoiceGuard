from pydantic import BaseModel
from typing import List


class Violation(BaseModel):
    category: str
    severity: str
    description: str
    evidence: str


class AuditResult(BaseModel):
    conversation_id: str
    status: str
    risk_level: str
    violations: List[Violation]
