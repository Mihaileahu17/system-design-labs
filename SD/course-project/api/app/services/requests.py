"""RequestService (section 3.3, 3.5). STUBS.

Every decision is one conditional transaction: it changes a request only from `sent` and only while
now() < deadline_at, measured by the database clock. The first commit wins; the others read the final state.
"""

from uuid import UUID

from ..core.security import Principal
from ..schemas.enums import RequestState, ViewAs
from ..schemas.requests import Alternatives, CreateSessionRequest, DeclineIn, RequestGroup, SessionRequestList, SessionRequestView
from ..schemas.sessions import Session
from ._stub import stub


class RequestService:
    def create(self, me: Principal, body: CreateSessionRequest, idempotency_key: UUID) -> RequestGroup:
        raise stub("createSessionRequests")

    def list(self, me: Principal, view_as: ViewAs, state: RequestState | None, limit: int, cursor: str | None) -> SessionRequestList:
        raise stub("listSessionRequests")

    def get(self, me: Principal, request_id: UUID) -> SessionRequestView:
        """Marks the request opened by its Provider (stops the SMS fallback, FR-17)."""
        raise stub("getSessionRequest")

    def accept(self, me: Principal, request_id: UUID, idempotency_key: UUID) -> Session:
        raise stub("acceptSessionRequest")

    def decline(self, me: Principal, request_id: UUID, body: DeclineIn, idempotency_key: UUID) -> SessionRequestView:
        raise stub("declineSessionRequest")

    def withdraw(self, me: Principal, request_id: UUID, idempotency_key: UUID) -> SessionRequestView:
        raise stub("withdrawSessionRequest")

    def alternatives(self, me: Principal, request_id: UUID) -> Alternatives:
        raise stub("listAlternatives")
