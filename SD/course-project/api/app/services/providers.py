"""SearchService, AvailabilityService, ProviderService (section 3.3). STUBS."""

from datetime import date
from uuid import UUID

from ..core.security import Principal
from ..schemas.enums import Category, DocumentKind, Sector, Subject
from ..schemas.providers import (
    Availability,
    BlockedDayIn,
    Document,
    OwnProviderProfile,
    ProviderProfile,
    ProviderProfileIn,
    ProviderSearchResult,
    ReviewList,
    WeeklySchedule,
)
from ._stub import stub


class SearchService:
    """Only Providers searchable on the session date and free for the whole interval (FR-7, FR-22)."""

    def search(self, category: Category, sector: Sector, subject: Subject | None, day: date, starts: str, duration_hours: int, limit: int, cursor: str | None) -> ProviderSearchResult:
        raise stub("searchProviders")

    def get_profile(self, provider_id: UUID) -> ProviderProfile:
        raise stub("getProvider")

    def list_reviews(self, provider_id: UUID, limit: int, cursor: str | None) -> ReviewList:
        raise stub("listProviderReviews")

    def get_photo(self, provider_id: UUID) -> bytes:
        raise stub("getProviderPhoto")


class ProviderService:
    """The Provider's own profile, documents and program."""

    def get_own(self, me: Principal) -> OwnProviderProfile:
        raise stub("getMyProviderProfile")

    def update_own(self, me: Principal, body: ProviderProfileIn) -> OwnProviderProfile:
        raise stub("updateMyProviderProfile")

    def upload_document(self, me: Principal, kind: DocumentKind, issued_on: date | None, content_type: str, data: bytes) -> Document:
        """criminal_record: issuedOn required and <= 90 days ago; file <= 10 MB, PDF/JPEG/PNG."""
        raise stub("uploadDocument")

    def submit(self, me: Principal) -> OwnProviderProfile:
        """draft/rejected/expired -> pending, with decisionDueAt = +3 working days."""
        raise stub("submitForVerification")

    def get_availability(self, me: Principal) -> Availability:
        raise stub("getMyAvailability")

    def replace_schedule(self, me: Principal, body: WeeklySchedule) -> Availability:
        raise stub("replaceWeeklySchedule")

    def block_day(self, me: Principal, body: BlockedDayIn) -> Availability:
        """Refused with 422 when an accepted session falls on that day (FR-6)."""
        raise stub("addBlockedDay")

    def unblock_day(self, me: Principal, day: date) -> None:
        raise stub("removeBlockedDay")
