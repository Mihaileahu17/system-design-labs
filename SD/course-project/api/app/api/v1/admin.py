"""Administrator console routes. Every action is written to AuditLog."""

from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Depends, Path
from fastapi.responses import Response

from ...core.security import AdminPrincipal
from ...schemas.admin import RejectIn, ResolveDisputeIn, SuspendIn, SuspensionResult, VerificationQueue
from ...schemas.providers import OwnProviderProfile
from ...schemas.sessions import Session
from ...services.admin import AdminService
from ..params import Cursor, IdempotencyKey, Limit, ProviderIdPath, SessionIdPath
from ..responses import AUTHED, errors

router = APIRouter(prefix="/admin", tags=["Admin"])
Admin = Annotated[AdminService, Depends()]
NO_PROVIDER = {404: ("No such Provider", "provider_not_found", "Provider not found")}


@router.get("/verifications", operation_id="listPendingVerifications", response_model=VerificationQueue,
            summary="Profiles waiting for a decision, oldest first (FR-3, FR-5)", responses=errors(400, 401, 403))
def list_pending_verifications(me: AdminPrincipal, admin: Admin, limit: Limit = 20, cursor: Cursor = None) -> VerificationQueue:
    return admin.queue(me, limit, cursor)


@router.get(
    "/providers/{providerId}/documents/{documentId}", operation_id="getProviderDocument", response_class=Response,
    summary="Read one document; the access is logged first (QR-7)",
    description="If the AuditLog entry cannot be written, the document is not returned (503). Never a public URL.",
    responses={200: {"description": "The file", "content": {"application/pdf": {}, "image/jpeg": {}}},
               **errors(401, 403, 503, overrides={503: ("Audit log or document storage unavailable", "document_unavailable", "The document cannot be shown now")}),
               **errors(404, overrides={404: ("No such document for this Provider", "document_not_found", "Document not found")})},
)
def get_provider_document(me: AdminPrincipal, provider_id: ProviderIdPath, document_id: Annotated[UUID, Path(alias="documentId")], admin: Admin) -> Response:
    media_type, data = admin.read_document(me, provider_id, document_id)
    return Response(data, media_type=media_type)


@router.post("/providers/{providerId}/approve", operation_id="approveProvider", response_model=OwnProviderProfile,
             summary="Approve: verified until today + 12 months (FR-3)",
             responses=errors(*AUTHED, 404, 409, overrides={**NO_PROVIDER, 409: ("Not pending", "not_pending", "The profile is not waiting for a decision")}))
def approve_provider(me: AdminPrincipal, provider_id: ProviderIdPath, key: IdempotencyKey, admin: Admin) -> OwnProviderProfile:
    return admin.approve(me, provider_id, key)


@router.post("/providers/{providerId}/reject", operation_id="rejectProvider", response_model=OwnProviderProfile, summary="Reject with a reason (FR-3)",
             responses=errors(*AUTHED, 404, 409, overrides={**NO_PROVIDER, 409: ("Not pending", "not_pending", "The profile is not waiting for a decision")}))
def reject_provider(me: AdminPrincipal, provider_id: ProviderIdPath, body: RejectIn, key: IdempotencyKey, admin: Admin) -> OwnProviderProfile:
    return admin.reject(me, provider_id, body, key)


@router.post(
    "/providers/{providerId}/suspend", operation_id="suspendProvider", response_model=SuspensionResult,
    summary="Suspend: hide, decline pending requests, cancel future sessions, in one transaction (FR-16)",
    responses=errors(*AUTHED, 404, overrides=NO_PROVIDER),
)
def suspend_provider(me: AdminPrincipal, provider_id: ProviderIdPath, body: SuspendIn, key: IdempotencyKey, admin: Admin) -> SuspensionResult:
    return admin.suspend(me, provider_id, body, key)


@router.post(
    "/sessions/{sessionId}/resolve", operation_id="resolveDispute", response_model=Session, summary="Decide a disputed session (FR-14)",
    responses=errors(*AUTHED, 404, 409, overrides={404: ("No such session", "session_not_found", "Session not found"), 409: ("Not disputed", "not_disputed", "The session is not disputed")}),
)
def resolve_dispute(me: AdminPrincipal, session_id: SessionIdPath, body: ResolveDisputeIn, key: IdempotencyKey, admin: Admin) -> Session:
    return admin.resolve_dispute(me, session_id, body, key)
