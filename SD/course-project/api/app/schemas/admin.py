"""Administrator console: verification queue, decisions, suspension, disputes."""

from datetime import datetime
from uuid import UUID

from pydantic import Field

from .base import ApiModel, InputModel, Page
from .enums import DisputeOutcome
from .providers import Document


class VerificationItem(ApiModel):
    provider_id: UUID
    display_name: str = Field(examples=["Ana M."])
    submitted_at: datetime
    decision_due_at: datetime
    documents: list[Document]


class VerificationQueue(Page):
    items: list[VerificationItem] = Field(description="Oldest submittedAt first")


class RejectIn(InputModel):
    reason: str = Field(min_length=5, max_length=500, examples=["Cazierul are mai mult de 90 de zile"])


class SuspendIn(InputModel):
    reason: str = Field(min_length=5, max_length=500)
    incident_id: UUID | None = None


class SuspensionResult(ApiModel):
    provider_id: UUID
    requests_declined: int = Field(examples=[2])
    sessions_cancelled: int = Field(examples=[1])


class ResolveDisputeIn(InputModel):
    outcome: DisputeOutcome
    note: str = Field(default="", max_length=500)
