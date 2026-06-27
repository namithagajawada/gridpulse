from pydantic import BaseModel
from typing import Optional, List, Any


class InteractionIn(BaseModel):
    account_id: str
    channel: str  # email | meeting_transcript | call_transcript | crm_note | support_ticket
    text: str


class ReviewAction(BaseModel):
    recommendation_id: str
    action: str  # approve | reject | modify | escalate
    modified_action: Optional[str] = None
    notes: Optional[str] = None


class OutcomeIn(BaseModel):
    recommendation_id: str
    result: str  # positive | negative | neutral
    notes: Optional[str] = None