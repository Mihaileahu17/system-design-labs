"""Market data responses: prices, Stocks, trending, overview, daily history."""

from datetime import date, datetime

from pydantic import Field

from .base import DECIMAL_PATTERN, SYMBOL_PATTERN, ApiModel
from .enums import Exchange, Freshness, HistoryRange, MarketStatus, Sector, SecurityType


class PriceQuote(ApiModel):
    """Latest accepted price for one Stock, with derived freshness and change."""

    price: str | None = Field(
        pattern=DECIMAL_PATTERN,
        description="Last accepted price. null when no accepted price exists or freshness is `unavailable`; never 0.00 as a placeholder",
        examples=["227.48"],
    )
    currency: str = Field(
        description="ISO 4217 code; always USD in v1", examples=["USD"]
    )
    provider_time: datetime | None = Field(
        description="Time the Market Data Provider assigned to the price (not the time Dashboard received or cached it). null when no price was ever accepted",
        examples=["2026-11-25T14:47:00Z"],
    )
    freshness: Freshness = Field(
        description="Derived from providerTime and the trading calendar",
        examples=["delayed"],
    )
    age_seconds: int | None = Field(
        ge=0,
        description="Derived: now - providerTime, in seconds. null when providerTime is null",
        examples=[900],
    )
    previous_close: str | None = Field(
        pattern=DECIMAL_PATTERN,
        description="Close of the previous trading session (from DailyBar). null if that bar is missing",
        examples=["224.10"],
    )
    change: str | None = Field(
        pattern=DECIMAL_PATTERN,
        description="Derived: price - previousClose. null if either is null",
        examples=["3.38"],
    )
    change_percent: str | None = Field(
        pattern=DECIMAL_PATTERN,
        description="Derived: change / previousClose x 100, 2 decimals. null if either is null",
        examples=["1.51"],
    )


class StockSummary(ApiModel):
    symbol: str = Field(pattern=SYMBOL_PATTERN, examples=["AAPL"])
    name: str = Field(examples=["Apple Inc."])
    exchange: Exchange = Field(examples=["NASDAQ"])
    security_type: SecurityType = Field(examples=["common_stock"])
    sector: Sector | None = Field(
        description="null when the provider has no sector (some ADRs)",
        examples=["information_technology"],
    )
    quote: PriceQuote


class StockList(ApiModel):
    stocks: list[StockSummary]
    next_cursor: str | None = Field(
        description="Opaque token for the next page with the same filters; null at the end",
        examples=[None],
    )


class TrendingStock(StockSummary):
    rank: int = Field(
        ge=1,
        description="1 = largest absolute changePercent in the current or last session",
        examples=[1],
    )
    day_volume: int = Field(
        ge=0,
        description="Shares traded in the session so far, from LatestPrice",
        examples=[48210334],
    )


class TrendingList(ApiModel):
    session_date: date = Field(
        description="Trading session the ranking refers to", examples=["2026-11-25"]
    )
    stocks: list[TrendingStock]


class MarketOverview(ApiModel):
    market_status: MarketStatus = Field(examples=["open"])
    session_date: date = Field(
        description="Current session if open, otherwise the last completed one",
        examples=["2026-11-25"],
    )
    opens_at: datetime = Field(examples=["2026-11-25T14:30:00Z"])
    closes_at: datetime = Field(
        description="Early-close days have an earlier value",
        examples=["2026-11-25T21:00:00Z"],
    )
    stock_count: int = Field(
        ge=0, description="Derived: active supported Stocks", examples=[5612]
    )
    advancers: int = Field(
        ge=0,
        description="Derived: Stocks with change > 0 and a usable price",
        examples=[3120],
    )
    decliners: int = Field(
        ge=0,
        description="Derived: Stocks with change < 0 and a usable price",
        examples=[2204],
    )
    unchanged: int = Field(
        ge=0,
        description="Derived: Stocks with change = 0 and a usable price",
        examples=[251],
    )
    unavailable: int = Field(
        ge=0,
        description="Derived: Stocks whose freshness is `unavailable`",
        examples=[37],
    )
    last_price_update_at: datetime | None = Field(
        description="Derived: newest providerTime among accepted prices; null if none",
        examples=["2026-11-25T14:47:00Z"],
    )


class StockDetail(StockSummary):
    currency: str = Field(examples=["USD"])
    active: bool = Field(
        description="false for a delisted Stock still kept for 1 year", examples=[True]
    )
    delisted_on: date | None = Field(description="null while active", examples=[None])
    day_open: str | None = Field(
        pattern=DECIMAL_PATTERN,
        description="null before the first accepted price of the session",
        examples=["225.02"],
    )
    day_high: str | None = Field(pattern=DECIMAL_PATTERN, examples=["228.10"])
    day_low: str | None = Field(pattern=DECIMAL_PATTERN, examples=["224.85"])
    day_volume: int | None = Field(ge=0, examples=[48210334])


class DailyBar(ApiModel):
    session_date: date = Field(examples=["2026-11-24"])
    open: str = Field(pattern=DECIMAL_PATTERN, examples=["223.40"])
    high: str = Field(pattern=DECIMAL_PATTERN, examples=["225.00"])
    low: str = Field(pattern=DECIMAL_PATTERN, examples=["222.95"])
    close: str = Field(pattern=DECIMAL_PATTERN, examples=["224.10"])
    volume: int = Field(ge=0, examples=[51873220])


class PriceHistory(ApiModel):
    symbol: str = Field(pattern=SYMBOL_PATTERN, examples=["AAPL"])
    range: HistoryRange = Field(examples=["1y"])
    interval: str = Field(description="Always `1d` in v1", examples=["1d"])
    split_adjusted: bool = Field(
        description="Derived: prices and volumes adjusted with accepted Splits",
        examples=[True],
    )
    last_bar_date: date | None = Field(
        description="Derived: newest sessionDate in bars; null when bars is empty",
        examples=["2026-11-24"],
    )
    bars: list[DailyBar] = Field(
        description="Oldest first. At most 1,260 bars (5y); no pagination"
    )
