"""Closed value sets shared by the data model and the API (wire values are English, UI text is ro/ru)."""

from enum import StrEnum


class Role(StrEnum):
    client = "client"
    provider = "provider"
    admin = "admin"


class Category(StrEnum):
    babysitter = "babysitter"    # bonă: children 0-12
    elder_carer = "elder_carer"  # îngrijitor: older adults, no medical acts
    tutor = "tutor"              # meditator: pupils and students


class Sector(StrEnum):
    """Sectors of Chișinău municipality."""

    botanica = "botanica"
    buiucani = "buiucani"
    centru = "centru"
    ciocana = "ciocana"
    riscani = "riscani"


class Subject(StrEnum):
    math = "math"
    romanian = "romanian"
    english = "english"
    physics = "physics"
    chemistry = "chemistry"
    informatics = "informatics"


class Platform(StrEnum):
    android = "android"
    ios = "ios"


class VerificationState(StrEnum):
    draft = "draft"        # profile started, not submitted
    pending = "pending"    # waiting for the Administrator (FR-5: 3 working days)
    approved = "approved"  # searchable until verifiedUntil, unless suspended
    rejected = "rejected"  # rejectionReason set; documents can be sent again
    expired = "expired"    # 12 months passed (FR-4)


class DocumentKind(StrEnum):
    id_card_front = "id_card_front"
    id_card_back = "id_card_back"
    criminal_record = "criminal_record"  # detailed record, issued <= 90 days before upload
    diploma = "diploma"
    photo = "photo"


class RequestState(StrEnum):
    sent = "sent"
    accepted = "accepted"
    declined = "declined"
    expired = "expired"
    withdrawn = "withdrawn"


class ClosedReason(StrEnum):
    """Why a request left `sent`. Unknown future values must be shown as a generic 'closed'."""

    accepted = "accepted"
    declined_by_provider = "declined_by_provider"
    provider_busy = "provider_busy"            # the Provider accepted an overlapping request
    chose_other_provider = "chose_other_provider"  # another request of the group was accepted first
    withdrawn_by_client = "withdrawn_by_client"
    deadline_passed = "deadline_passed"
    provider_unavailable = "provider_unavailable"  # suspended or verification expired


class DeclineReason(StrEnum):
    busy = "busy"
    not_suitable = "not_suitable"
    other = "other"


class SessionState(StrEnum):
    scheduled = "scheduled"
    cancelled = "cancelled"
    completed = "completed"  # 48 h after the end without a "not held" report, or by admin decision
    disputed = "disputed"    # one party reported "not held"; waits for the Administrator


class CancelledBy(StrEnum):
    client = "client"
    provider = "provider"
    system = "system"  # suspension, expired verification, no-show decision


class DisputeOutcome(StrEnum):
    held = "held"
    no_show_client = "no_show_client"
    no_show_provider = "no_show_provider"


class ViewAs(StrEnum):
    client = "client"
    provider = "provider"
