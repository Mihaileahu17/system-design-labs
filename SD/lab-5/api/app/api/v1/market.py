"""Market data routes: HTTP contract only; the work is delegated to the services."""

from typing import Annotated

from fastapi import APIRouter, Depends, Query

from ...schemas.enums import Exchange, HistoryRange, Sector, SecurityType
from ...schemas.market import (
    MarketOverview,
    PriceHistory,
    PriceQuote,
    StockDetail,
    StockList,
    TrendingList,
)
from ...services.market import HistoryService, PriceService, StockCatalogService
from .. import examples as ex
from ..params import SymbolPath
from ..responses import STOCK_404, errors, ok

router = APIRouter(tags=["Market data"])

Catalog = Annotated[StockCatalogService, Depends()]
Prices = Annotated[PriceService, Depends()]
History = Annotated[HistoryService, Depends()]


@router.get(
    "/market/overview",
    operation_id="getMarketOverview",
    summary="General market overview for the current or last session",
    response_model=MarketOverview,
    responses={
        200: ok("Market overview", {"open": ("Session open", ex.OVERVIEW)}),
        **errors(401, 429, 503),
    },
)
def get_market_overview(catalog: Catalog) -> MarketOverview:
    return catalog.get_overview()


@router.get(
    "/stocks/trending",
    operation_id="listTrendingStocks",
    summary="Trending Stocks: largest absolute changePercent in the session",
    description=(
        "Ranking: active Stocks with freshness `delayed` (in session) or `at_close` (outside it) and "
        "dayVolume >= 100,000, ordered by |changePercent| desc, then dayVolume desc, then symbol asc. "
        "Top-N list, no pagination."
    ),
    response_model=TrendingList,
    responses={
        200: ok(
            "Ranked Stocks",
            {
                "top3": ("limit=3", ex.TRENDING),
                "empty": ("No Stock qualifies yet (e.g. 09:30 ET)", ex.TRENDING_EMPTY),
            },
        ),
        **errors(
            400,
            401,
            429,
            503,
            overrides={
                400: (
                    "Invalid limit",
                    "invalid_limit",
                    "limit must be between 1 and 25",
                )
            },
        ),
    },
)
def list_trending_stocks(
    catalog: Catalog,
    limit: Annotated[int, Query(ge=1, le=25, description="Number of Stocks")] = 10,
) -> TrendingList:
    return catalog.list_trending(limit)


@router.get(
    "/stocks",
    operation_id="listStocks",
    summary="Filter and search active Stocks",
    description=(
        "Filters are applied before the page limit. Without `query`: ordered by symbol asc. With `query`: exact symbol, "
        "then symbol prefix, then name match; symbol asc inside each group. `cursor` is valid only with the same "
        "query and filters that produced it."
    ),
    response_model=StockList,
    responses={
        200: ok(
            "A page of matching Stocks",
            {
                "filtered": (
                    "sector=information_technology&exchange=NASDAQ&limit=2",
                    ex.STOCKS_FILTERED,
                ),
                "search": ("query=micro&limit=20", ex.STOCKS_SEARCH),
                "empty": ("Valid filters, no match", ex.STOCKS_EMPTY),
            },
        ),
        **errors(
            400,
            401,
            429,
            503,
            overrides={
                400: (
                    "Invalid query, filter, limit or cursor",
                    "invalid_cursor",
                    "cursor does not match the current filters",
                )
            },
        ),
    },
)
def list_stocks(
    catalog: Catalog,
    query: Annotated[
        str | None,
        Query(
            min_length=1,
            max_length=40,
            pattern=r"^[A-Za-z0-9 .&'-]+$",
            description="Name or symbol text, case-insensitive",
        ),
    ] = None,
    exchange: Annotated[Exchange | None, Query()] = None,
    sector: Annotated[Sector | None, Query()] = None,
    security_type: Annotated[SecurityType | None, Query(alias="securityType")] = None,
    limit: Annotated[int, Query(ge=1, le=100)] = 20,
    cursor: Annotated[
        str | None,
        Query(max_length=200, description="nextCursor from the previous page"),
    ] = None,
) -> StockList:
    return catalog.list_stocks(query, exchange, sector, security_type, limit, cursor)


@router.get(
    "/stocks/{symbol}",
    operation_id="getStock",
    summary="Stock details with the latest accepted price",
    description="Returns delisted Stocks too (active=false) so a Watchlist can explain them.",
    response_model=StockDetail,
    responses={
        200: ok("Stock details", {"aapl": ("AAPL in session", ex.STOCK_DETAIL)}),
        **errors(400, 401, 404, 429, 503, overrides=STOCK_404),
    },
)
def get_stock(catalog: Catalog, symbol: SymbolPath) -> StockDetail:
    return catalog.get_stock(symbol)


@router.get(
    "/stocks/{symbol}/price",
    operation_id="getStockPrice",
    summary="Latest accepted price (polled once per second by the Stock page)",
    response_model=PriceQuote,
    responses={
        200: ok(
            "Latest price with derived freshness",
            {
                "delayed": ("Normal ~15 min delay", ex.PRICE_DELAYED),
                "stale": ("20-60 min old: show warning", ex.PRICE_STALE),
                "unavailable": (
                    "Older than 60 min: price is null",
                    ex.PRICE_UNAVAILABLE,
                ),
            },
        ),
        **errors(
            400,
            401,
            404,
            429,
            503,
            overrides={
                **STOCK_404,
                503: (
                    "Price store unreachable",
                    "price_temporarily_unavailable",
                    "Price temporarily unavailable, retry",
                ),
            },
        ),
    },
)
def get_stock_price(prices: Prices, symbol: SymbolPath) -> PriceQuote:
    return prices.get_quote(symbol)


@router.get(
    "/stocks/{symbol}/history",
    operation_id="getStockHistory",
    summary="Daily price history, split-adjusted",
    response_model=PriceHistory,
    responses={
        200: ok(
            "Daily bars, oldest first",
            {
                "oneYear": ("range=1y (shortened)", ex.HISTORY),
                "empty": ("Listed today, no completed session", ex.HISTORY_EMPTY),
            },
        ),
        **errors(
            400,
            401,
            404,
            429,
            503,
            overrides={
                **STOCK_404,
                400: (
                    "Invalid symbol or range",
                    "invalid_range",
                    "range must be one of 3m, 6m, 1y, 5y",
                ),
            },
        ),
    },
)
def get_stock_history(
    history: History,
    symbol: SymbolPath,
    range: Annotated[
        HistoryRange, Query(description="Period ending at the last completed session")
    ] = HistoryRange.one_year,
) -> PriceHistory:
    return history.get_history(symbol, range)
