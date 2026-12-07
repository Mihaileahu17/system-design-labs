"""Provider search, public profile, reviews and the Provider's own profile."""

from datetime import date, datetime
from uuid import UUID

from pydantic import Field

from .base import TIME_PATTERN, ApiModel, InputModel, Page
from .enums import Category, DocumentKind, Sector, Subject, VerificationState


class ProviderBase(ApiModel):
    """Fields shared by the public views and the Provider's own view."""

    provider_id: UUID
    display_name: str = Field(examples=["Ana M."])
    categories: list[Category]
    subjects: list[Subject] = Field(description="Only for tutors")
    sectors: list[Sector]
    hourly_rate_mdl: int = Field(ge=0, description="Informative; payment happens outside the system", examples=[120])
    rating_avg: str | None = Field(pattern=r"^[1-5]\.\d{2}$", description="Derived; null with no review", examples=["4.85"])
    rating_count: int = Field(ge=0, examples=[27])
    sessions_done: int = Field(ge=0, description="Derived: completed sessions", examples=[64])
    photo_url: str | None = Field(description="Versioned, authenticated URL; cache privately on the device", examples=["/v1/providers/1f2e3d4c-0000-4000-8000-000000000a01/photo?v=3"])


class ProviderCard(ProviderBase):
    """What a Client sees in search results. Never contains the phone or documents."""

    verified_until: date = Field(description="Shown as 'Verificat până la'", examples=["2027-09-14"])


class ProviderSearchResult(Page):
    providers: list[ProviderCard]


class ProviderProfile(ProviderCard):
    bio: str = Field(examples=["Studentă la Pedagogie, 3 ani experiență cu copii de 3-8 ani."])
    experience_years: int = Field(ge=0, examples=[3])


class Review(ApiModel):
    review_id: UUID
    rating: int = Field(ge=1, le=5, examples=[5])
    text: str = Field(examples=["Punctuală și atentă cu copilul."])
    client_first_name: str = Field(examples=["Elena"])
    session_month: str = Field(pattern=r"^\d{4}-\d{2}$", examples=["2026-11"])
    reply: str | None = Field(examples=[None])
    created_at: datetime


class ReviewList(Page):
    reviews: list[Review]


class ProviderProfileIn(InputModel):
    display_name: str = Field(min_length=2, max_length=40, examples=["Ana M."])
    categories: list[Category] = Field(min_length=1, max_length=3)
    subjects: list[Subject] = Field(default_factory=list, max_length=6)
    sectors: list[Sector] = Field(min_length=1, max_length=5)
    hourly_rate_mdl: int = Field(ge=0, le=2000, examples=[120])
    bio: str = Field(default="", max_length=1000)
    experience_years: int = Field(ge=0, le=60, examples=[3])


class Document(ApiModel):
    document_id: UUID
    kind: DocumentKind
    issued_on: date | None = Field(description="Required for criminal_record", examples=["2026-11-20"])
    uploaded_at: datetime


class OwnProviderProfile(ProviderBase):
    """The Provider's own view: public fields plus verification state, documents and counters."""

    bio: str = Field(examples=["Studentă la Pedagogie, 3 ani experiență cu copii de 3-8 ani."])
    experience_years: int = Field(ge=0, examples=[3])
    verified_until: date | None = Field(description="null until the first approval", examples=["2027-09-14"])
    verification_state: VerificationState
    rejection_reason: str | None = Field(examples=[None])
    decision_due_at: datetime | None = Field(description="Set while pending (FR-5)", examples=[None])
    suspended: bool = Field(examples=[False])
    late_cancellations: int = Field(ge=0, description="Cancellations < 24 h before start (FR-12)", examples=[0])
    documents: list[Document]


class WeeklySlot(InputModel):
    weekday: int = Field(ge=1, le=7, description="ISO weekday: 1 = Monday", examples=[1])
    starts: str = Field(pattern=TIME_PATTERN, examples=["15:00"])
    ends: str = Field(pattern=TIME_PATTERN, examples=["20:00"])


class WeeklySchedule(InputModel):
    slots: list[WeeklySlot] = Field(max_length=21, description="Replaces the whole program. Overlapping slots are rejected (422)")


class BlockedDayIn(InputModel):
    day: date = Field(examples=["2026-12-24"])


class SlotView(ApiModel):
    weekday: int = Field(examples=[1])
    starts: str = Field(examples=["15:00"])
    ends: str = Field(examples=["20:00"])


class Availability(ApiModel):
    slots: list[SlotView] = Field(description="The weekly program as saved")
    blocked_days: list[date] = Field(description="Future blocked days", examples=[["2026-12-24"]])
