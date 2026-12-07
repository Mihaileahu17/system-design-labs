"""Sessions (accepted requests), cancellation, 'not held' reports, reviews and incidents."""

from datetime import datetime
from uuid import UUID

from pydantic import Field

from .base import ApiModel, InputModel, Page
from .enums import CancelledBy, SessionState
from .requests import AddressView, BeneficiaryDetails, BeneficiaryPreview, ProviderBrief


class Session(ApiModel):
    session_id: UUID
    request_id: UUID
    state: SessionState
    starts_at: datetime
    ends_at: datetime
    provider: ProviderBrief
    client_first_name: str = Field(examples=["Elena"])
    beneficiary: BeneficiaryPreview
    beneficiary_details: BeneficiaryDetails
    address: AddressView
    counterpart_phone: str = Field(examples=["+37369123456"])
    cancelled_by: CancelledBy | None = Field(examples=[None])
    cancel_reason: str | None = Field(examples=[None])
    late_cancellation: bool = Field(description="Cancelled < 24 h before start (FR-12)", examples=[False])
    finalizes_at: datetime = Field(description="endsAt + 48 h: becomes completed unless reported 'not held' (FR-14)")
    can_review: bool = Field(description="Client view: completed, no review yet, within 14 days (FR-15)", examples=[False])


class SessionList(Page):
    sessions: list[Session]


class CancelIn(InputModel):
    reason: str = Field(min_length=3, max_length=300, examples=["Copilul este bolnav"])


class NotHeldIn(InputModel):
    note: str = Field(min_length=3, max_length=500, examples=["Bona nu a venit și nu a răspuns la telefon"])


class ReviewIn(InputModel):
    rating: int = Field(ge=1, le=5, examples=[5])
    text: str = Field(default="", max_length=1000, examples=["Punctuală și atentă cu copilul."])


class ReplyIn(InputModel):
    text: str = Field(min_length=1, max_length=1000, examples=["Mulțumesc, Elena!"])


class ReviewCreated(ApiModel):
    review_id: UUID
    session_id: UUID
    rating: int
    created_at: datetime


class IncidentIn(InputModel):
    session_id: UUID | None = Field(default=None, description="Either sessionId or providerId is required")
    provider_id: UUID | None = None
    description: str = Field(min_length=10, max_length=2000)


class Incident(ApiModel):
    incident_id: UUID
    state: str = Field(examples=["open"], description="`open` or `closed`")
    created_at: datetime
