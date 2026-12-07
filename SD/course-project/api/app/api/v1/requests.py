"""Session requests (sections 1.6, 3.4, 3.5). Routes only translate HTTP; RequestService applies the rules."""

from typing import Annotated

from fastapi import APIRouter, Depends, Query, status

from ...core.security import ClientPrincipal, ParticipantPrincipal, ProviderPrincipal
from ...schemas.enums import RequestState, ViewAs
from ...schemas.requests import Alternatives, CreateSessionRequest, DeclineIn, RequestGroup, SessionRequestList, SessionRequestView
from ...schemas.sessions import Session
from ...services.requests import RequestService
from .. import examples as ex
from ..params import Cursor, IdempotencyKey, Limit, RequestIdPath
from ..responses import AUTHED, errors, ok

router = APIRouter(prefix="/session-requests", tags=["Session requests"])
Requests = Annotated[RequestService, Depends()]
NOT_VISIBLE = {404: ("No request visible to this account", "request_not_found", "Request not found")}


@router.post(
    "", operation_id="createSessionRequests", status_code=status.HTTP_201_CREATED, response_model=RequestGroup,
    summary="Send the same request to 1-3 Providers (FR-8, FR-9)",
    description=(
        "One transaction: checks again that every Provider is free, computes the deadline in day hours "
        "(min(now + 4 day hours, start − 2 h); start ≥ now + 3 day hours), saves all requests and their notifications. "
        "Nothing is saved if one Provider is no longer free."
    ),
    openapi_extra={"requestBody": {"content": {"application/json": {"examples": {"twoProviders": {"summary": "Ana and Ion", "value": ex.CREATE_BODY}}}}}},
    responses={
        201: ok("Requests sent; the Client sees each one and the deadline", {"created": ("2 requests, deadline 10:00", ex.GROUP_CREATED)}),
        **errors(*AUTHED, 404, 409, 422, overrides={
            404: ("Beneficiary not owned by this Client, or a Provider not searchable", "beneficiary_not_found", "Beneficiary not found"),
            409: ("A Provider is no longer free in this interval", "provider_not_free", "Ion C. is no longer free in this interval"),
            422: ("Start too close, outside the program, more than 30 days ahead, or Beneficiary age outside the category",
                  "start_too_soon", "The session must start at least 3 day hours from now"),
        }),
    },
)
def create_session_requests(me: ClientPrincipal, body: CreateSessionRequest, key: IdempotencyKey, requests: Requests) -> RequestGroup:
    return requests.create(me, body, key)


@router.get(
    "", operation_id="listSessionRequests", response_model=SessionRequestList,
    summary="My requests, as Client or as Provider", description="Newest first. `as` must match the account role.",
    responses=errors(400, 401, 403),
)
def list_session_requests(
    me: ParticipantPrincipal, requests: Requests,
    view_as: Annotated[ViewAs, Query(alias="as")],
    state: RequestState | None = None, limit: Limit = 20, cursor: Cursor = None,
) -> SessionRequestList:
    return requests.list(me, view_as, state, limit, cursor)


@router.get(
    "/{requestId}", operation_id="getSessionRequest", response_model=SessionRequestView,
    summary="One request; the Provider sees the Beneficiary and address only after accepting (FR-19)",
    responses={
        200: ok("The request", {
            "providerBefore": ("Ana, before accepting: no name, needs, address or phone", ex.PROVIDER_VIEW_BEFORE),
            "providerAfter": ("Ana, after accepting", ex.PROVIDER_VIEW_AFTER),
            "withdrawn": ("Ion, after Ana accepted", ex.ION_VIEW_WITHDRAWN),
        }),
        **errors(400, 401, 403, 404, overrides=NOT_VISIBLE),
    },
)
def get_session_request(me: ParticipantPrincipal, request_id: RequestIdPath, requests: Requests) -> SessionRequestView:
    return requests.get(me, request_id)


@router.post(
    "/{requestId}/accept", operation_id="acceptSessionRequest", response_model=Session,
    summary="Accept: creates the session, withdraws the group's other requests (FR-10, FR-11)",
    description="Only from `sent` and before the deadline (database clock). Repeating after a lost response returns the same session.",
    responses={
        200: ok("Session created", {"accepted": ("Ana accepts at 08:40", ex.SESSION_ACCEPTED)}),
        **errors(*AUTHED, 404, 409, overrides={
            **NOT_VISIBLE,
            409: ("Not `sent` anymore: another Provider accepted first, withdrawn, expired, or this Provider is now busy",
                  "client_chose_other_provider", "The client has already chosen another provider"),
        }),
    },
)
def accept_session_request(me: ProviderPrincipal, request_id: RequestIdPath, key: IdempotencyKey, requests: Requests) -> Session:
    return requests.accept(me, request_id, key)


@router.post(
    "/{requestId}/decline", operation_id="declineSessionRequest", response_model=SessionRequestView, summary="Decline (FR-10)",
    responses=errors(*AUTHED, 404, 409, overrides={**NOT_VISIBLE, 409: ("Not `sent` anymore", "request_not_pending", "The request is no longer waiting for an answer")}),
)
def decline_session_request(me: ProviderPrincipal, request_id: RequestIdPath, body: DeclineIn, key: IdempotencyKey, requests: Requests) -> SessionRequestView:
    return requests.decline(me, request_id, body, key)


@router.post(
    "/{requestId}/withdraw", operation_id="withdrawSessionRequest", response_model=SessionRequestView, summary="The Client withdraws a request",
    responses=errors(*AUTHED, 404, 409, overrides={**NOT_VISIBLE, 409: ("Not `sent` anymore (maybe already accepted)", "request_not_pending", "The request was already accepted")}),
)
def withdraw_session_request(me: ClientPrincipal, request_id: RequestIdPath, key: IdempotencyKey, requests: Requests) -> SessionRequestView:
    return requests.withdraw(me, request_id, key)


@router.get(
    "/{requestId}/alternatives", operation_id="listAlternatives", response_model=Alternatives,
    summary="Up to 5 Providers free in the same interval, after a decline or expiry (FR-10)",
    responses=errors(400, 401, 403, 404, 409, overrides={**NOT_VISIBLE, 409: ("The request is still sent or was accepted", "request_not_closed", "Alternatives exist only for declined or expired requests")}),
)
def list_alternatives(me: ClientPrincipal, request_id: RequestIdPath, requests: Requests) -> Alternatives:
    return requests.alternatives(me, request_id)
