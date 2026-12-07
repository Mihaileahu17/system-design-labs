"""Search and public Provider profiles, for signed-in Clients."""

from datetime import date
from typing import Annotated

from fastapi import APIRouter, Depends, Query
from fastapi.responses import Response

from ...core.security import ClientPrincipal, ParticipantPrincipal
from ...schemas.base import TIME_PATTERN
from ...schemas.enums import Category, Sector, Subject
from ...schemas.providers import ProviderProfile, ProviderSearchResult, ReviewList
from ...services.providers import SearchService
from .. import examples as ex
from ..params import Cursor, Limit, ProviderIdPath
from ..responses import errors, ok

router = APIRouter(prefix="/providers", tags=["Search"])
Search = Annotated[SearchService, Depends()]
NOT_SEARCHABLE = {404: ("Unknown, unverified, suspended or expired Provider", "provider_not_found", "Provider not found")}


@router.get(
    "", operation_id="searchProviders", response_model=ProviderSearchResult,
    summary="Verified Providers free for the whole interval (FR-7)",
    description=(
        "Only Providers approved, not suspended and verified on `date`, whose weekly program covers the interval and who have no "
        "blocked day or accepted session overlapping it. Order: ratingAvg desc (null last), sessionsDone desc, providerId. "
        "Availability may lag up to 60 s; sending a request checks again."
    ),
    responses={
        200: ok("A page of Providers", {"two": ("babysitter, botanica, 2026-12-08 12:00, 4 h", ex.SEARCH), "empty": ("No one free", ex.SEARCH_EMPTY)}),
        **errors(400, 401, 403, 429, 503, overrides={400: ("Invalid filter, or date outside the next 30 days", "invalid_date", "date must be within the next 30 days")}),
    },
)
def search_providers(
    me: ClientPrincipal,
    search: Search,
    category: Category,
    sector: Sector,
    date_: Annotated[date, Query(alias="date", description="Session date, Chișinău time")],
    starts: Annotated[str, Query(pattern=TIME_PATTERN, examples=["12:00"])],
    duration_hours: Annotated[int, Query(alias="durationHours", ge=1, le=8)],
    subject: Subject | None = None,
    limit: Limit = 20,
    cursor: Cursor = None,
) -> ProviderSearchResult:
    return search.search(category, sector, subject, date_, starts, duration_hours, limit, cursor)


@router.get("/{providerId}", operation_id="getProvider", response_model=ProviderProfile, summary="Public profile of a searchable Provider",
            responses=errors(400, 401, 403, overrides=None) | errors(404, overrides=NOT_SEARCHABLE))
def get_provider(me: ParticipantPrincipal, provider_id: ProviderIdPath, search: Search) -> ProviderProfile:
    return search.get_profile(provider_id)


@router.get("/{providerId}/reviews", operation_id="listProviderReviews", response_model=ReviewList, summary="Reviews, newest first (FR-15)",
            responses=errors(400, 401, 403) | errors(404, overrides=NOT_SEARCHABLE))
def list_provider_reviews(me: ParticipantPrincipal, provider_id: ProviderIdPath, search: Search, limit: Limit = 20, cursor: Cursor = None) -> ReviewList:
    return search.list_reviews(provider_id, limit, cursor)


@router.get(
    "/{providerId}/photo", operation_id="getProviderPhoto", response_class=Response, summary="Profile photo (versioned URL)",
    description="Cache-Control: private, max-age=86400. A new photo changes `v` in photoUrl (section 4.6).",
    responses={200: {"description": "JPEG image", "content": {"image/jpeg": {}}}, **errors(401) , **errors(404, overrides=NOT_SEARCHABLE)},
)
def get_provider_photo(me: ParticipantPrincipal, provider_id: ProviderIdPath, search: Search) -> Response:
    return Response(search.get_photo(provider_id), media_type="image/jpeg")
