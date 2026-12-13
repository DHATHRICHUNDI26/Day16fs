
from enum import Enum

from pydantic import BaseModel, ConfigDict, Field


class TicketCategory(str, Enum):
    TECHNICAL = "Technical"
    BILLING = "Billing"
    ACCOUNT = "Account"
    NETWORK = "Network"
    OTHER = "Other"


class TicketPriority(str, Enum):
    LOW = "Low"
    MEDIUM = "Medium"
    HIGH = "High"
    CRITICAL = "Critical"


class TicketInput(BaseModel):
    model_config = ConfigDict(extra="forbid")

    subject: str = Field(min_length=3, max_length=200)
    description: str = Field(min_length=5, max_length=3000)



class TriageSuggestion(BaseModel):
    category: TicketCategory
    priority: TicketPriority
    suggested_reply: str = Field(min_length=10, max_length=1500)



class FinalTriage(BaseModel):
    """Human-approved ticket triage."""

    model_config = ConfigDict(extra="forbid")

    category: TicketCategory
    priority: TicketPriority
    final_reply: str = Field(min_length=1, max_length=1500)
    accepted_ai_suggestion: bool
