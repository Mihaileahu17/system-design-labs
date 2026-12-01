"""Path parameters shared by several routes."""

from typing import Annotated
from uuid import UUID

from fastapi import Path

from ..schemas.base import SYMBOL_PATTERN
from .examples import WATCHLIST_ID

SymbolPath = Annotated[
    str,
    Path(
        pattern=SYMBOL_PATTERN,
        description="Stock symbol, uppercase",
        openapi_examples={"AAPL": {"value": "AAPL"}},
    ),
]
WatchlistIdPath = Annotated[
    UUID,
    Path(
        alias="watchlistId",
        description="Watchlist ID (UUID)",
        openapi_examples={"mine": {"value": WATCHLIST_ID}},
    ),
]
