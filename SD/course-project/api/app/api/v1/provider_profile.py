"""The Provider's own profile, documents and program."""

from datetime import date
from typing import Annotated

from fastapi import APIRouter, Depends, File, Form, Path, Response, UploadFile, status

from ...core.security import ProviderPrincipal
from ...schemas.enums import DocumentKind
from ...schemas.providers import Availability, BlockedDayIn, Document, OwnProviderProfile, ProviderProfileIn, WeeklySchedule
from ...services.providers import ProviderService
from ..params import IdempotencyKey
from ..responses import AUTHED, errors

router = APIRouter(prefix="/provider-profile", tags=["Provider profile"])
Providers = Annotated[ProviderService, Depends()]


@router.get("", operation_id="getMyProviderProfile", response_model=OwnProviderProfile, summary="Own profile with verification state",
            responses=errors(401, 403))
def get_my_provider_profile(me: ProviderPrincipal, providers: Providers) -> OwnProviderProfile:
    return providers.get_own(me)


@router.put("", operation_id="updateMyProviderProfile", response_model=OwnProviderProfile, summary="Create or replace the profile (FR-2)",
            description="Changing categories of an approved profile sends it back to `pending`.", responses=errors(*AUTHED))
def update_my_provider_profile(me: ProviderPrincipal, body: ProviderProfileIn, providers: Providers) -> OwnProviderProfile:
    return providers.update_own(me, body)


@router.post(
    "/documents", operation_id="uploadDocument", status_code=status.HTTP_201_CREATED, response_model=Document,
    summary="Upload one document (multipart, ≤ 10 MB)",
    responses=errors(*AUTHED, 422, overrides={
        422: ("File type or size not allowed, or criminal record older than 90 days or without issuedOn", "criminal_record_too_old",
              "The criminal record must be issued at most 90 days ago"),
        503: ("Document storage unavailable; nothing saved", "upload_failed", "The upload did not succeed, retry"),
    }),
)
async def upload_document(
    me: ProviderPrincipal,
    providers: Providers,
    key: IdempotencyKey,
    kind: Annotated[DocumentKind, Form()],
    file: Annotated[UploadFile, File(description="PDF, JPEG or PNG")],
    issued_on: Annotated[date | None, Form(alias="issuedOn")] = None,
) -> Document:
    return providers.upload_document(me, kind, issued_on, file.content_type or "", await file.read())


@router.post(
    "/submit", operation_id="submitForVerification", response_model=OwnProviderProfile, summary="Send the profile to the Administrator (FR-3)",
    responses=errors(*AUTHED, 409, 422, overrides={
        409: ("Already pending or approved", "already_submitted", "The profile is already waiting for a decision"),
        422: ("A required document is missing", "documents_missing", "Upload id_card_front, id_card_back and criminal_record"),
    }),
)
def submit_for_verification(me: ProviderPrincipal, key: IdempotencyKey, providers: Providers) -> OwnProviderProfile:
    return providers.submit(me)


@router.get("/availability", operation_id="getMyAvailability", response_model=Availability, tags=["Availability"],
            summary="Weekly program and blocked days", responses=errors(401, 403))
def get_my_availability(me: ProviderPrincipal, providers: Providers) -> Availability:
    return providers.get_availability(me)


@router.put("/availability/weekly", operation_id="replaceWeeklySchedule", response_model=Availability, tags=["Availability"],
            summary="Replace the weekly program (FR-6)", description="Accepted sessions stay; they are not checked against the new program.",
            responses=errors(*AUTHED, 422, overrides={422: ("Overlapping or reversed slots", "invalid_schedule", "Slots on Monday overlap")}))
def replace_weekly_schedule(me: ProviderPrincipal, body: WeeklySchedule, providers: Providers) -> Availability:
    return providers.replace_schedule(me, body)


@router.post("/availability/blocked-days", operation_id="addBlockedDay", response_model=Availability, tags=["Availability"],
             summary="Block a day (FR-6)",
             responses=errors(*AUTHED, 422, overrides={422: ("An accepted session falls on that day; cancel it first", "day_has_sessions", "There is an accepted session on 2026-12-24")}))
def add_blocked_day(me: ProviderPrincipal, body: BlockedDayIn, key: IdempotencyKey, providers: Providers) -> Availability:
    return providers.block_day(me, body)


@router.delete("/availability/blocked-days/{day}", operation_id="removeBlockedDay", status_code=status.HTTP_204_NO_CONTENT, response_class=Response,
               tags=["Availability"], summary="Unblock a day", responses=errors(400, 401, 403))
def remove_blocked_day(me: ProviderPrincipal, day: Annotated[date, Path()], providers: Providers) -> None:
    providers.unblock_day(me, day)
