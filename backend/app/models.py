# from pydantic import BaseModel
# from typing import Optional, List, Any


# class InteractionIn(BaseModel):
#     account_id: str
#     channel: str  # email | meeting_transcript | call_transcript | crm_note | support_ticket
#     text: str


# class ReviewAction(BaseModel):
#     recommendation_id: str
#     action: str  # approve | reject | modify | escalate
#     modified_action: Optional[str] = None
#     notes: Optional[str] = None


# class OutcomeIn(BaseModel):
#     recommendation_id: str
#     result: str  # positive | negative | neutral
#     notes: Optional[str] = None

from pydantic import BaseModel
from typing import Optional, List, Any


class AccountIn(BaseModel):
    name: str
    industry: str
    segment: str = "Mid-Market"  # Enterprise | Mid-Market | SMB
    arr: float = 0
    renewal_date: Optional[str] = None  # "YYYY-MM-DD"
    sites: int = 1
    health_score: float = 70

class AccountIn(BaseModel):
    name: str
    industry: str
    segment: str = "Mid-Market"
    arr: float = 0
    renewal_date: Optional[str] = None
    sites: int = 1
    health_score: float = 70
    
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