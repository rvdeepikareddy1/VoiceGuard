from pydantic import BaseModel, Field
from typing import List


class CompanyPolicy(BaseModel):
    unsupported_claims: List[str] = Field(min_length=1)
    unauthorized_actions: List[str] = Field(min_length=1)
    privacy_patterns: List[str] = Field(min_length=1)
