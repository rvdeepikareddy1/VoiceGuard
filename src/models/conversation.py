from pydantic import BaseModel, Field
from typing import List, Optional


class ConversationRequest(BaseModel):
    conversation_id: str
    agent_id: str
    transcript: str = Field(min_length=1)
    customer_id: Optional[str] = None


class BatchConversationRequest(BaseModel):
    conversations: List[ConversationRequest] = Field(
        min_length=1,
        max_length=100
    )
