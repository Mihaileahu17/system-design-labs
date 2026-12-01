"""Private Watchlist routes: HTTP contract only; ownership is enforced by WatchlistService."""

from typing import Annotated

from fastapi import APIRouter, Depends, Query, Response, status

from ...schemas.watchlists import (
    AddWatchlistItem,
    Watchlist,
    WatchlistItem,
    WatchlistList,
)
from ...services.watchlists import WatchlistService
from .. import examples as ex
from ..params import SymbolPath, WatchlistIdPath
from ..responses import WATCHLIST_404, WRITE_503, errors, ok

router = APIRouter(tags=["Watchlist"])

Watchlists = Annotated[WatchlistService, Depends()]


@router.get(
    "/watchlists",
    operation_id="listMyWatchlists",
    summary="Watchlists owned by the authenticated User",
    description="Owner = token subject. Ordered by createdAt asc, watchlistId breaks ties.",
    response_model=WatchlistList,
    responses={
        200: ok(
            "The User's Watchlists",
            {
                "one": ("One Watchlist", ex.WATCHLISTS),
                "empty": ("No Watchlist yet", ex.WATCHLISTS_EMPTY),
            },
        ),
        **errors(
            400,
            401,
            429,
            503,
            overrides={
                400: (
                    "Invalid limit or cursor",
                    "invalid_limit",
                    "limit must be between 1 and 50",
                )
            },
        ),
    },
)
def list_my_watchlists(
    watchlists: Watchlists,
    limit: Annotated[int, Query(ge=1, le=50)] = 20,
    cursor: Annotated[str | None, Query(max_length=200)] = None,
) -> WatchlistList:
    return watchlists.list_mine(limit, cursor)


@router.get(
    "/watchlists/{watchlistId}",
    operation_id="getWatchlist",
    summary="Read one private Watchlist with prices",
    description="Read from the write leader (read-your-writes, Lab 4). Same 404 for missing and not owned.",
    response_model=Watchlist,
    responses={
        200: ok(
            "Watchlist",
            {
                "withItems": ("Two Stocks", ex.WATCHLIST),
                "empty": ("No Stocks yet", ex.WATCHLIST_EMPTY),
            },
        ),
        **errors(
            400,
            401,
            404,
            429,
            503,
            overrides={
                **WATCHLIST_404,
                400: (
                    "Invalid watchlistId",
                    "invalid_watchlist_id",
                    "watchlistId must be a UUID",
                ),
            },
        ),
    },
)
def get_watchlist(watchlists: Watchlists, watchlist_id: WatchlistIdPath) -> Watchlist:
    return watchlists.get(watchlist_id)


@router.post(
    "/watchlists/{watchlistId}/items",
    operation_id="addWatchlistItem",
    summary="Add a Stock to a private Watchlist (idempotent)",
    description=(
        "201 when the Stock was added, 200 when it was already in the Watchlist (same body, original addedAt). "
        "Safe to retry after a lost response. Success is returned only after the write is confirmed."
    ),
    status_code=status.HTTP_201_CREATED,
    response_model=WatchlistItem,
    responses={
        201: ok("Added", {"added": ("MSFT added", ex.MSFT_ITEM)})
        | {
            "headers": {
                "Location": {
                    "description": "URL of the Watchlist",
                    "schema": {"type": "string"},
                }
            }
        },
        200: {
            "model": WatchlistItem,
            **ok(
                "Already present, nothing changed",
                {"present": ("MSFT already there", ex.MSFT_ITEM)},
            ),
        },
        **errors(
            400,
            401,
            404,
            422,
            429,
            503,
            overrides={
                **WATCHLIST_404,
                **WRITE_503,
                400: (
                    "Invalid body or watchlistId",
                    "unknown_field",
                    "body.addedAt: Extra inputs are not permitted",
                ),
                422: (
                    "stock_not_supported (unknown or inactive Stock) or watchlist_full (50 items)",
                    "stock_not_supported",
                    "MSFT is not an active supported Stock",
                ),
            },
        ),
    },
)
def add_watchlist_item(
    watchlists: Watchlists,
    watchlist_id: WatchlistIdPath,
    body: AddWatchlistItem,
    response: Response,
) -> WatchlistItem:
    item, created = watchlists.add_item(watchlist_id, body.symbol)
    if not created:
        response.status_code = status.HTTP_200_OK
    return item


@router.delete(
    "/watchlists/{watchlistId}/items/{symbol}",
    operation_id="removeWatchlistItem",
    summary="Remove a Stock from a private Watchlist (idempotent)",
    description="204 also when the Stock was not in the Watchlist. 404 only when the Watchlist is not visible to this User.",
    status_code=status.HTTP_204_NO_CONTENT,
    response_class=Response,
    responses=errors(400, 401, 404, 429, 503, overrides={**WATCHLIST_404, **WRITE_503}),
)
def remove_watchlist_item(
    watchlists: Watchlists, watchlist_id: WatchlistIdPath, symbol: SymbolPath
) -> None:
    watchlists.remove_item(watchlist_id, symbol)
