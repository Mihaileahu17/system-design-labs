"""Session requests: creation for up to 3 Providers, the provider and client views, decisions."""

from datetime import datetime
from typing import Annotated
from uuid import UUID

from pydantic import AwareDatetime, Field

from .base import ApiModel, InputModel, Page
from .enums import Category, ClosedReason, DeclineReason, RequestState, Sector


class Address(InputModel):
    sector: Sector
    street: str = Field(min_length=3, max_length=120, examples=["str. Dacia 23"])
    details: str = Field(default="", max_length=120, examples=["bl. 2, ap. 41, interfon 41"])


class AddressView(ApiModel):
    sector: Sector
    street: str = Field(examples=["str. Dacia 23"])
    details: str = Field(examples=["bl. 2, ap. 41, interfon 41"])


class CreateSessionRequest(InputModel):
    """The client, state and deadline are never input: they come from the token and the server (FR-9)."""

    beneficiary_id: UUID
    provider_ids: Annotated[list[UUID], Field(min_length=1, max_length=3, description="1-3 distinct Providers; the first to accept wins (FR-11)")]
    starts_at: AwareDatetime = Field(description="With offset; at least 3 day hours from now (FR-9)", examples=["2026-12-08T12:00:00+02:00"])
    duration_hours: int = Field(ge=1, le=8, examples=[4])
    address: Address
    notes: str = Field(default="", max_length=500, examples=["Matei doarme la 13:00."])
    repeat_weeks: int = Field(default=1, ge=1, le=12, description="2-12 asks for a weekly series accepted as a whole (FR-13, SHOULD)")


class BeneficiaryPreview(ApiModel):
    """Visible before acceptance: no name, no needs."""

    category: Category
    age_years: int = Field(examples=[6])


class BeneficiaryDetails(ApiModel):
    first_name: str = Field(examples=["Matei"])
    needs: str = Field(examples=["Alergic la arahide"])


class ProviderBrief(ApiModel):
    provider_id: UUID
    display_name: str = Field(examples=["Ana M."])
    photo_url: str | None = Field(examples=["/v1/providers/1f2e3d4c-0000-4000-8000-000000000a01/photo?v=3"])


class SessionRequestView(ApiModel):
    """One request as seen by its Client or its Provider. Fields marked 'after acceptance' are null before it for the Provider (FR-19)."""

    request_id: UUID
    group_id: UUID = Field(description="Requests sent together for the same Beneficiary and interval")
    state: RequestState
    closed_reason: ClosedReason | None = Field(description="null while `sent`")
    deadline_at: datetime = Field(description="Computed by the server in day hours; may be extended after an outage (section 2.3)")
    starts_at: datetime
    ends_at: datetime
    repeat_weeks: int = Field(examples=[1])
    provider: ProviderBrief
    client_first_name: str = Field(examples=["Elena"])
    beneficiary: BeneficiaryPreview
    beneficiary_details: BeneficiaryDetails | None = Field(description="Provider view: only after acceptance")
    address: AddressView | None = Field(description="Client view: always. Provider view: only after acceptance")
    sector: Sector = Field(description="Always visible, so the Provider can judge the distance")
    notes: str = Field(description="Visible to the Provider before acceptance; must not contain contact data")
    counterpart_phone: str | None = Field(description="Only after acceptance, for both sides", examples=[None])
    session_id: UUID | None = Field(description="Set when accepted", examples=[None])
    created_at: datetime


class RequestGroup(ApiModel):
    group_id: UUID
    requests: list[SessionRequestView]


class SessionRequestList(Page):
    requests: list[SessionRequestView]


class DeclineIn(InputModel):
    reason: DeclineReason
    note: str = Field(default="", max_length=300)


class Alternatives(ApiModel):
    """Offered to the Client after a decline or expiry (FR-10): up to 5 Providers free in the same interval."""

    for_request_id: UUID
    providers: list[ProviderBrief] = Field(max_length=5)
