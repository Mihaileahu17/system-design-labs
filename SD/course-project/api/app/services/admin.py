"""Administrator operations (section 3.3). STUBS. Every action and document read is written to AuditLog."""

from uuid import UUID

from ..core.security import Principal
from ..schemas.admin import RejectIn, ResolveDisputeIn, SuspendIn, SuspensionResult, VerificationQueue
from ..schemas.providers import OwnProviderProfile
from ..schemas.sessions import Session
from ._stub import stub


class AdminService:
    def queue(self, me: Principal, limit: int, cursor: str | None) -> VerificationQueue:
        raise stub("listPendingVerifications")

    def read_document(self, me: Principal, provider_id: UUID, document_id: UUID) -> tuple[str, bytes]:
        """Writes the AuditLog entry first; if that fails, the document is not returned (QR-7)."""
        raise stub("getProviderDocument")

    def approve(self, me: Principal, provider_id: UUID, idempotency_key: UUID) -> OwnProviderProfile:
        raise stub("approveProvider")

    def reject(self, me: Principal, provider_id: UUID, body: RejectIn, idempotency_key: UUID) -> OwnProviderProfile:
        raise stub("rejectProvider")

    def suspend(self, me: Principal, provider_id: UUID, body: SuspendIn, idempotency_key: UUID) -> SuspensionResult:
        raise stub("suspendProvider")

    def resolve_dispute(self, me: Principal, session_id: UUID, body: ResolveDisputeIn, idempotency_key: UUID) -> Session:
        raise stub("resolveDispute")
