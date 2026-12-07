"""SessionService, ReviewService, SafetyService (section 3.3). STUBS."""

from datetime import date
from uuid import UUID

from ..core.security import Principal
from ..schemas.enums import SessionState
from ..schemas.sessions import CancelIn, Incident, IncidentIn, NotHeldIn, ReplyIn, ReviewCreated, ReviewIn, Session, SessionList
from ._stub import stub


class SessionService:
    def list(self, me: Principal, state: SessionState | None, from_day: date | None, to_day: date | None, limit: int, cursor: str | None) -> SessionList:
        raise stub("listSessions")

    def get(self, me: Principal, session_id: UUID) -> Session:
        raise stub("getSession")

    def cancel(self, me: Principal, session_id: UUID, body: CancelIn, idempotency_key: UUID) -> Session:
        raise stub("cancelSession")

    def report_not_held(self, me: Principal, session_id: UUID, body: NotHeldIn, idempotency_key: UUID) -> Session:
        raise stub("reportSessionNotHeld")


class ReviewService:
    def create(self, me: Principal, session_id: UUID, body: ReviewIn, idempotency_key: UUID) -> ReviewCreated:
        raise stub("createReview")

    def reply(self, me: Principal, review_id: UUID, body: ReplyIn, idempotency_key: UUID) -> None:
        raise stub("replyToReview")


class SafetyService:
    def report(self, me: Principal, body: IncidentIn, idempotency_key: UUID) -> Incident:
        raise stub("reportIncident")
