"""Sessions, reviews and incidents."""

from datetime import date
from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Depends, Path, Query, Response, status

from ...core.security import ClientPrincipal, ParticipantPrincipal, ProviderPrincipal
from ...schemas.enums import SessionState
from ...schemas.sessions import CancelIn, Incident, IncidentIn, NotHeldIn, ReplyIn, ReviewCreated, ReviewIn, Session, SessionList
from ...services.sessions import ReviewService, SafetyService, SessionService
from ..params import Cursor, IdempotencyKey, Limit, SessionIdPath
from ..responses import AUTHED, errors

router = APIRouter(tags=["Sessions"])
Sessions = Annotated[SessionService, Depends()]
Reviews = Annotated[ReviewService, Depends()]
Safety = Annotated[SafetyService, Depends()]
NOT_VISIBLE = {404: ("No session visible to this account", "session_not_found", "Session not found")}


@router.get("/sessions", operation_id="listSessions", response_model=SessionList, summary="My sessions, by start time",
            responses=errors(400, 401, 403))
def list_sessions(
    me: ParticipantPrincipal, sessions: Sessions, state: SessionState | None = None,
    from_day: Annotated[date | None, Query(alias="from")] = None, to_day: Annotated[date | None, Query(alias="to")] = None,
    limit: Limit = 20, cursor: Cursor = None,
) -> SessionList:
    return sessions.list(me, state, from_day, to_day, limit, cursor)


@router.get("/sessions/{sessionId}", operation_id="getSession", response_model=Session, summary="One session",
            responses=errors(400, 401, 403, 404, overrides=NOT_VISIBLE))
def get_session(me: ParticipantPrincipal, session_id: SessionIdPath, sessions: Sessions) -> Session:
    return sessions.get(me, session_id)


@router.post(
    "/sessions/{sessionId}/cancel", operation_id="cancelSession", response_model=Session,
    summary="Cancel before the start (FR-12)", description="Less than 24 h before the start: lateCancellation = true, counted on the profile.",
    responses=errors(*AUTHED, 404, 409, overrides={**NOT_VISIBLE, 409: ("Already started, cancelled or finished", "session_not_scheduled", "The session has already started")}),
)
def cancel_session(me: ParticipantPrincipal, session_id: SessionIdPath, body: CancelIn, key: IdempotencyKey, sessions: Sessions) -> Session:
    return sessions.cancel(me, session_id, body, key)


@router.post(
    "/sessions/{sessionId}/not-held", operation_id="reportSessionNotHeld", response_model=Session,
    summary="Report that the session did not take place (FR-14)", description="Only between the end and finalizesAt. The session becomes `disputed`.",
    responses=errors(*AUTHED, 404, 409, overrides={**NOT_VISIBLE, 409: ("Not ended yet, or already completed or disputed", "report_window_closed", "The 48 h window has closed")}),
)
def report_session_not_held(me: ParticipantPrincipal, session_id: SessionIdPath, body: NotHeldIn, key: IdempotencyKey, sessions: Sessions) -> Session:
    return sessions.report_not_held(me, session_id, body, key)


@router.post(
    "/sessions/{sessionId}/review", operation_id="createReview", status_code=status.HTTP_201_CREATED, response_model=ReviewCreated, tags=["Reviews"],
    summary="One review for a completed session, within 14 days (FR-15)",
    responses=errors(*AUTHED, 404, 409, 422, overrides={
        **NOT_VISIBLE,
        409: ("A review already exists for this session", "review_exists", "You already reviewed this session"),
        422: ("Session not completed, or more than 14 days ago", "session_not_reviewable", "Only completed sessions can be reviewed"),
    }),
)
def create_review(me: ClientPrincipal, session_id: SessionIdPath, body: ReviewIn, key: IdempotencyKey, reviews: Reviews) -> ReviewCreated:
    return reviews.create(me, session_id, body, key)


@router.post(
    "/reviews/{reviewId}/reply", operation_id="replyToReview", status_code=status.HTTP_204_NO_CONTENT, response_class=Response, tags=["Reviews"],
    summary="The Provider replies once (FR-15)",
    responses=errors(*AUTHED, 404, 409, overrides={404: ("No review of this Provider", "review_not_found", "Review not found"), 409: ("Already replied", "reply_exists", "You already replied")}),
)
def reply_to_review(me: ProviderPrincipal, review_id: Annotated[UUID, Path(alias="reviewId")], body: ReplyIn, key: IdempotencyKey, reviews: Reviews) -> None:
    reviews.reply(me, review_id, body, key)


@router.post(
    "/incidents", operation_id="reportIncident", status_code=status.HTTP_201_CREATED, response_model=Incident, tags=["Safety"],
    summary="Report an incident to the Administrator (FR-16)",
    responses=errors(*AUTHED, 422, overrides={422: ("Neither sessionId nor providerId", "incident_target_missing", "Say which session or provider this is about")}),
)
def report_incident(me: ParticipantPrincipal, body: IncidentIn, key: IdempotencyKey, safety: Safety) -> Incident:
    return safety.report(me, body, key)
