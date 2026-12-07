"""Tables of the data model (section 5.2). Stored names are snake_case; the API exposes them in camelCase."""

from datetime import date, datetime, time
from typing import Any
from uuid import UUID

from sqlalchemy import (
    BigInteger,
    Boolean,
    CheckConstraint,
    Date,
    DateTime,
    ForeignKey,
    Identity,
    Index,
    Integer,
    LargeBinary,
    SmallInteger,
    String,
    Text,
    Time,
    UniqueConstraint,
    func,
    text,
)
from sqlalchemy.dialects.postgresql import ARRAY, JSONB, TSTZRANGE, ExcludeConstraint, Range
from sqlalchemy.orm import Mapped, mapped_column

from ..schemas.enums import (
    CancelledBy,
    Category,
    ClosedReason,
    DeclineReason,
    DisputeOutcome,
    DocumentKind,
    Platform,
    RequestState,
    Role,
    Sector,
    SessionState,
    Subject,
    VerificationState,
)
from .base import Base, array_of, enum_text

UUID_PK = {"primary_key": True, "server_default": text("gen_random_uuid()")}
Tstz = DateTime(timezone=True)


def created_at() -> Mapped[datetime]:
    return mapped_column(Tstz, server_default=func.now())


class Account(Base):
    __tablename__ = "account"

    account_id: Mapped[UUID] = mapped_column(**UUID_PK)
    role: Mapped[Role] = mapped_column(enum_text(Role, "role"))
    phone: Mapped[str] = mapped_column(String(12), unique=True)
    display_name: Mapped[str | None] = mapped_column(String(40))
    locale: Mapped[str] = mapped_column(String(2), server_default="ro")
    created_at: Mapped[datetime] = created_at()

    __table_args__ = (
        CheckConstraint(r"phone ~ '^\+373\d{8}$'", name="phone_format"),
        CheckConstraint("locale IN ('ro', 'ru')", name="locale"),
    )


class Device(Base):
    __tablename__ = "device"

    device_id: Mapped[UUID] = mapped_column(**UUID_PK)
    account_id: Mapped[UUID] = mapped_column(ForeignKey("account.account_id", ondelete="CASCADE"), index=True)
    platform: Mapped[Platform] = mapped_column(enum_text(Platform, "platform"))
    push_token: Mapped[str] = mapped_column(String(4096))
    created_at: Mapped[datetime] = created_at()
    last_seen_at: Mapped[datetime] = mapped_column(Tstz, server_default=func.now())


class RefreshToken(Base):
    __tablename__ = "refresh_token"

    token_hash: Mapped[bytes] = mapped_column(LargeBinary(32), primary_key=True)
    account_id: Mapped[UUID] = mapped_column(ForeignKey("account.account_id", ondelete="CASCADE"), index=True)
    expires_at: Mapped[datetime] = mapped_column(Tstz)
    revoked_at: Mapped[datetime | None] = mapped_column(Tstz)
    created_at: Mapped[datetime] = created_at()


class SignInCode(Base):
    __tablename__ = "sign_in_code"

    phone: Mapped[str] = mapped_column(String(12), primary_key=True)
    created_at: Mapped[datetime] = mapped_column(Tstz, primary_key=True, server_default=func.now())
    code_hash: Mapped[bytes] = mapped_column(LargeBinary(32))
    expires_at: Mapped[datetime] = mapped_column(Tstz)
    attempts: Mapped[int] = mapped_column(SmallInteger, server_default="0")

    __table_args__ = (CheckConstraint("attempts BETWEEN 0 AND 5", name="attempts"),)


class Beneficiary(Base):
    """The person cared for; described by the Client, without diagnoses."""

    __tablename__ = "beneficiary"

    beneficiary_id: Mapped[UUID] = mapped_column(**UUID_PK)
    client_id: Mapped[UUID] = mapped_column(ForeignKey("account.account_id"), index=True)
    first_name: Mapped[str] = mapped_column(String(40))
    age_years: Mapped[int] = mapped_column(SmallInteger)
    category: Mapped[Category] = mapped_column(enum_text(Category, "category"))
    needs: Mapped[str] = mapped_column(String(500), server_default="")
    created_at: Mapped[datetime] = created_at()
    deleted_at: Mapped[datetime | None] = mapped_column(Tstz)

    __table_args__ = (CheckConstraint("age_years BETWEEN 0 AND 120", name="age_years"),)


class ProviderProfile(Base):
    __tablename__ = "provider_profile"

    provider_id: Mapped[UUID] = mapped_column(ForeignKey("account.account_id"), primary_key=True)
    display_name: Mapped[str] = mapped_column(String(40))
    categories: Mapped[list[str]] = mapped_column(ARRAY(Text))
    subjects: Mapped[list[str]] = mapped_column(ARRAY(Text), server_default="{}")
    sectors: Mapped[list[str]] = mapped_column(ARRAY(Text))
    hourly_rate_mdl: Mapped[int] = mapped_column(Integer)
    bio: Mapped[str] = mapped_column(String(1000), server_default="")
    experience_years: Mapped[int] = mapped_column(SmallInteger)
    verification_state: Mapped[VerificationState] = mapped_column(
        enum_text(VerificationState, "verification_state"), server_default=VerificationState.draft.value
    )
    verified_until: Mapped[date | None] = mapped_column(Date)
    submitted_at: Mapped[datetime | None] = mapped_column(Tstz)
    decision_due_at: Mapped[datetime | None] = mapped_column(Tstz)
    rejection_reason: Mapped[str | None] = mapped_column(String(500))
    suspended: Mapped[bool] = mapped_column(Boolean, server_default="false")
    suspended_reason: Mapped[str | None] = mapped_column(String(500))
    rating_sum: Mapped[int] = mapped_column(Integer, server_default="0")
    rating_count: Mapped[int] = mapped_column(Integer, server_default="0")
    sessions_done: Mapped[int] = mapped_column(Integer, server_default="0")
    late_cancellations: Mapped[int] = mapped_column(Integer, server_default="0")
    photo_version: Mapped[int | None] = mapped_column(Integer)

    __table_args__ = (
        array_of("categories", Category, min_items=1),
        array_of("subjects", Subject),
        array_of("sectors", Sector, min_items=1),
        CheckConstraint("hourly_rate_mdl BETWEEN 0 AND 2000", name="hourly_rate_mdl"),
        CheckConstraint("verification_state <> 'approved' OR verified_until IS NOT NULL", name="approved_has_until"),
        CheckConstraint("rating_sum BETWEEN rating_count AND 5 * rating_count", name="rating_sum"),
        Index(
            "ix_provider_profile_searchable",
            "categories",
            postgresql_using="gin",
            postgresql_where=text("verification_state = 'approved' AND NOT suspended"),
        ),
    )


class ProviderDocument(Base):
    """One uploaded act; the file itself is in the document storage under storage_key."""

    __tablename__ = "provider_document"

    document_id: Mapped[UUID] = mapped_column(**UUID_PK)
    provider_id: Mapped[UUID] = mapped_column(ForeignKey("provider_profile.provider_id"), index=True)
    kind: Mapped[DocumentKind] = mapped_column(enum_text(DocumentKind, "document_kind"))
    storage_key: Mapped[str] = mapped_column(String(200), unique=True)
    issued_on: Mapped[date | None] = mapped_column(Date)
    sha256: Mapped[bytes] = mapped_column(LargeBinary(32))
    uploaded_at: Mapped[datetime] = mapped_column(Tstz, server_default=func.now())

    __table_args__ = (
        CheckConstraint("kind <> 'criminal_record' OR issued_on IS NOT NULL", name="criminal_record_issued_on"),
    )


class WeeklySlot(Base):
    """A window of the weekly program, in Chișinău local time."""

    __tablename__ = "weekly_slot"

    provider_id: Mapped[UUID] = mapped_column(
        ForeignKey("provider_profile.provider_id", ondelete="CASCADE"), primary_key=True
    )
    weekday: Mapped[int] = mapped_column(SmallInteger, primary_key=True)
    starts: Mapped[time] = mapped_column(Time, primary_key=True)
    ends: Mapped[time] = mapped_column(Time)

    __table_args__ = (
        CheckConstraint("weekday BETWEEN 1 AND 7", name="iso_weekday"),
        CheckConstraint("ends > starts", name="ends_after_starts"),
    )


class BlockedDay(Base):
    __tablename__ = "blocked_day"

    provider_id: Mapped[UUID] = mapped_column(
        ForeignKey("provider_profile.provider_id", ondelete="CASCADE"), primary_key=True
    )
    day: Mapped[date] = mapped_column(Date, primary_key=True)


class RequestGroup(Base):
    """The same request sent to 1-3 Providers; the address is private until acceptance."""

    __tablename__ = "request_group"

    group_id: Mapped[UUID] = mapped_column(**UUID_PK)
    client_id: Mapped[UUID] = mapped_column(ForeignKey("account.account_id"), index=True)
    beneficiary_id: Mapped[UUID] = mapped_column(ForeignKey("beneficiary.beneficiary_id"))
    during: Mapped[Range[datetime]] = mapped_column(TSTZRANGE)
    repeat_weeks: Mapped[int] = mapped_column(SmallInteger, server_default="1")
    sector: Mapped[Sector] = mapped_column(enum_text(Sector, "sector"))
    street: Mapped[str] = mapped_column(String(120))
    address_details: Mapped[str] = mapped_column(String(120), server_default="")
    notes: Mapped[str] = mapped_column(String(500), server_default="")
    created_at: Mapped[datetime] = created_at()

    __table_args__ = (CheckConstraint("repeat_weeks BETWEEN 1 AND 12", name="repeat_weeks"),)


class SessionRequest(Base):
    __tablename__ = "session_request"

    request_id: Mapped[UUID] = mapped_column(**UUID_PK)
    group_id: Mapped[UUID] = mapped_column(ForeignKey("request_group.group_id"))
    provider_id: Mapped[UUID] = mapped_column(ForeignKey("provider_profile.provider_id"))
    state: Mapped[RequestState] = mapped_column(
        enum_text(RequestState, "request_state"), server_default=RequestState.sent.value
    )
    closed_reason: Mapped[ClosedReason | None] = mapped_column(enum_text(ClosedReason, "closed_reason"))
    deadline_at: Mapped[datetime] = mapped_column(Tstz)
    opened_at: Mapped[datetime | None] = mapped_column(Tstz)
    decided_at: Mapped[datetime | None] = mapped_column(Tstz)
    decline_reason: Mapped[DeclineReason | None] = mapped_column(enum_text(DeclineReason, "decline_reason"))
    decline_note: Mapped[str | None] = mapped_column(String(300))
    created_at: Mapped[datetime] = created_at()

    __table_args__ = (
        UniqueConstraint("group_id", "provider_id"),
        CheckConstraint(
            "(state = 'sent') = (closed_reason IS NULL AND decided_at IS NULL)", name="closed_iff_decided"
        ),
        CheckConstraint("decline_reason IS NULL OR state = 'declined'", name="decline_reason_only_declined"),
        # FR-11: the first acceptance of a group wins; a second one fails on this index.
        Index("uq_session_request_one_accepted", "group_id", unique=True, postgresql_where=text("state = 'accepted'")),
        Index("ix_session_request_provider_state", "provider_id", "state"),
        Index("ix_session_request_due", "deadline_at", postgresql_where=text("state = 'sent'")),
    )


class Session(Base):
    __tablename__ = "session"

    session_id: Mapped[UUID] = mapped_column(**UUID_PK)
    request_id: Mapped[UUID] = mapped_column(ForeignKey("session_request.request_id"), unique=True)
    provider_id: Mapped[UUID] = mapped_column(ForeignKey("provider_profile.provider_id"))
    beneficiary_id: Mapped[UUID] = mapped_column(ForeignKey("beneficiary.beneficiary_id"))
    client_id: Mapped[UUID] = mapped_column(ForeignKey("account.account_id"), index=True)
    during: Mapped[Range[datetime]] = mapped_column(TSTZRANGE)
    state: Mapped[SessionState] = mapped_column(
        enum_text(SessionState, "session_state"), server_default=SessionState.scheduled.value
    )
    cancelled_by: Mapped[CancelledBy | None] = mapped_column(enum_text(CancelledBy, "cancelled_by"))
    cancel_reason: Mapped[str | None] = mapped_column(String(300))
    late_cancellation: Mapped[bool] = mapped_column(Boolean, server_default="false")
    not_held_by: Mapped[str | None] = mapped_column(String(8))
    dispute_outcome: Mapped[DisputeOutcome | None] = mapped_column(enum_text(DisputeOutcome, "dispute_outcome"))
    beneficiary_snapshot: Mapped[dict[str, Any]] = mapped_column(JSONB)
    created_at: Mapped[datetime] = created_at()

    __table_args__ = (
        CheckConstraint("(state = 'cancelled') = (cancelled_by IS NOT NULL)", name="cancelled_iff_by"),
        CheckConstraint("not_held_by IS NULL OR not_held_by IN ('client', 'provider')", name="not_held_by"),
        # FR-20: two scheduled sessions of one Provider, or of one Beneficiary, never overlap.
        ExcludeConstraint(
            ("provider_id", "="),
            ("during", "&&"),
            name="ex_session_provider_overlap",
            using="gist",
            where="state = 'scheduled'",
        ),
        ExcludeConstraint(
            ("beneficiary_id", "="),
            ("during", "&&"),
            name="ex_session_beneficiary_overlap",
            using="gist",
            where="state = 'scheduled'",
        ),
        Index("ix_session_due_to_finalize", text("upper(during)"), postgresql_where=text("state = 'scheduled'")),
    )


class Review(Base):
    __tablename__ = "review"

    review_id: Mapped[UUID] = mapped_column(**UUID_PK)
    session_id: Mapped[UUID] = mapped_column(ForeignKey("session.session_id"), unique=True)
    provider_id: Mapped[UUID] = mapped_column(ForeignKey("provider_profile.provider_id"))
    client_id: Mapped[UUID] = mapped_column(ForeignKey("account.account_id"))
    rating: Mapped[int] = mapped_column(SmallInteger)
    text: Mapped[str] = mapped_column(String(1000), server_default="")
    reply: Mapped[str | None] = mapped_column(String(1000))
    replied_at: Mapped[datetime | None] = mapped_column(Tstz)
    created_at: Mapped[datetime] = created_at()

    __table_args__ = (
        CheckConstraint("rating BETWEEN 1 AND 5", name="rating"),
        Index("ix_review_provider_created", "provider_id", "created_at"),
    )


class Incident(Base):
    __tablename__ = "incident"

    incident_id: Mapped[UUID] = mapped_column(**UUID_PK)
    reporter_id: Mapped[UUID] = mapped_column(ForeignKey("account.account_id"))
    session_id: Mapped[UUID | None] = mapped_column(ForeignKey("session.session_id"))
    provider_id: Mapped[UUID | None] = mapped_column(ForeignKey("provider_profile.provider_id"))
    description: Mapped[str] = mapped_column(String(2000))
    state: Mapped[str] = mapped_column(String(8), server_default="open")
    created_at: Mapped[datetime] = created_at()

    __table_args__ = (
        CheckConstraint("session_id IS NOT NULL OR provider_id IS NOT NULL", name="has_target"),
        CheckConstraint("state IN ('open', 'closed')", name="state"),
    )


class OutboxMessage(Base):
    """A notification written in the same transaction as the state change it announces."""

    __tablename__ = "outbox_message"

    message_id: Mapped[UUID] = mapped_column(**UUID_PK)
    recipient_id: Mapped[UUID] = mapped_column(ForeignKey("account.account_id"))
    channel: Mapped[str] = mapped_column(String(4))
    template: Mapped[str] = mapped_column(String(40))
    payload: Mapped[dict[str, Any]] = mapped_column(JSONB)
    not_before: Mapped[datetime] = mapped_column(Tstz, server_default=func.now())
    state: Mapped[str] = mapped_column(String(10), server_default="pending")
    attempts: Mapped[int] = mapped_column(SmallInteger, server_default="0")
    last_error: Mapped[str | None] = mapped_column(Text)
    related_request_id: Mapped[UUID | None] = mapped_column(ForeignKey("session_request.request_id"))
    created_at: Mapped[datetime] = created_at()

    __table_args__ = (
        CheckConstraint("channel IN ('push', 'sms')", name="channel"),
        CheckConstraint("state IN ('pending', 'sent', 'failed', 'cancelled')", name="state"),
        Index("ix_outbox_message_pending", "not_before", postgresql_where=text("state = 'pending'")),
        Index("ix_outbox_message_related_request", "related_request_id"),
    )


class IdempotencyRecord(Base):
    __tablename__ = "idempotency_record"

    account_id: Mapped[UUID] = mapped_column(ForeignKey("account.account_id", ondelete="CASCADE"), primary_key=True)
    key: Mapped[UUID] = mapped_column(primary_key=True)
    request_hash: Mapped[bytes] = mapped_column(LargeBinary(32))
    status_code: Mapped[int] = mapped_column(SmallInteger)
    response_body: Mapped[dict[str, Any] | None] = mapped_column(JSONB)
    created_at: Mapped[datetime] = mapped_column(Tstz, server_default=func.now(), index=True)


class AuditLog(Base):
    """Append-only: Administrator actions and every access to a Provider document."""

    __tablename__ = "audit_log"

    entry_id: Mapped[int] = mapped_column(BigInteger, Identity(always=True), primary_key=True)
    admin_id: Mapped[UUID] = mapped_column(ForeignKey("account.account_id"))
    action: Mapped[str] = mapped_column(String(40))
    target_type: Mapped[str] = mapped_column(String(20))
    target_id: Mapped[UUID]
    details: Mapped[dict[str, Any] | None] = mapped_column(JSONB)
    at: Mapped[datetime] = mapped_column(Tstz, server_default=func.now())

    __table_args__ = (Index("ix_audit_log_target", "target_type", "target_id"),)


class Outage(Base):
    """An API outage longer than 5 minutes; open deadlines are extended by its length."""

    __tablename__ = "outage"

    outage_id: Mapped[UUID] = mapped_column(**UUID_PK)
    started_at: Mapped[datetime] = mapped_column(Tstz)
    ended_at: Mapped[datetime | None] = mapped_column(Tstz)

    __table_args__ = (CheckConstraint("ended_at IS NULL OR ended_at > started_at", name="ends_after_start"),)
