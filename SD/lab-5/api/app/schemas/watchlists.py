"""Private Watchlist requests and responses."""

from datetime import date, datetime
from uuid import UUID

from pydantic import Field

from .base import SYMBOL_PATTERN, ApiModel, InputModel
from .market import PriceQuote


class WatchlistSummary(ApiModel):
    watchlist_id: UUID = Field(examples=["5b0c7e1a-8f2d-4c55-9a61-2f0d4b9e7c31"])
    name: str = Field(examples=["My Watchlist"])
    item_count: int = Field(
        ge=0, le=50, description="Derived: number of WatchlistItems", examples=[3]
    )
    created_at: datetime = Field(examples=["2026-10-02T08:15:00Z"])


class WatchlistList(ApiModel):
    watchlists: list[WatchlistSummary]
    next_cursor: str | None = Field(examples=[None])


class WatchlistItem(ApiModel):
    symbol: str = Field(pattern=SYMBOL_PATTERN, examples=["MSFT"])
    name: str = Field(examples=["Microsoft Corporation"])
    active: bool = Field(
        description="false: show 'Stock delistat la <delistedOn>' with the last price",
        examples=[True],
    )
    delisted_on: date | None = Field(examples=[None])
    added_at: datetime = Field(
        description="Set by the server when the item was first added",
        examples=["2026-11-25T15:03:12Z"],
    )
    quote: PriceQuote


class Watchlist(WatchlistSummary):
    items: list[WatchlistItem] = Field(
        description="Newest addedAt first, symbol breaks ties. At most 50 items; no pagination"
    )


class AddWatchlistItem(InputModel):
    """Only the Stock is client input. watchlistId comes from the path, the owner from the token, addedAt from the server."""

    symbol: str = Field(
        pattern=SYMBOL_PATTERN,
        description="Symbol of an active supported Stock",
        examples=["MSFT"],
    )
