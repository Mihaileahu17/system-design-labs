"""Realistic example payloads, published in the generated OpenAPI document.

Moment used everywhere: 2026-11-25 10:02 ET (15:02 UTC), regular session open.
Prices are fictional but plausible; provider prices are delayed ~15 minutes.
"""


def quote(
    price,
    prev,
    change,
    pct,
    provider_time="2026-11-25T14:47:00Z",
    age=900,
    freshness="delayed",
):
    return {
        "price": price,
        "currency": "USD",
        "providerTime": provider_time,
        "freshness": freshness,
        "ageSeconds": age,
        "previousClose": prev,
        "change": change,
        "changePercent": pct,
    }


AAPL_Q = quote("227.48", "224.10", "3.38", "1.51")
MSFT_Q = quote("418.92", "421.30", "-2.38", "-0.56")
NVDA_Q = quote("141.06", "135.20", "5.86", "4.33")
AMD_Q = quote("131.77", "137.45", "-5.68", "-4.13")
TSLA_Q = quote(
    "338.12",
    "344.80",
    "-6.68",
    "-1.94",
    provider_time="2026-11-25T14:20:00Z",
    age=2520,
    freshness="stale",
)

AAPL = {
    "symbol": "AAPL",
    "name": "Apple Inc.",
    "exchange": "NASDAQ",
    "securityType": "common_stock",
    "sector": "information_technology",
}
MSFT = {
    "symbol": "MSFT",
    "name": "Microsoft Corporation",
    "exchange": "NASDAQ",
    "securityType": "common_stock",
    "sector": "information_technology",
}
NVDA = {
    "symbol": "NVDA",
    "name": "NVIDIA Corporation",
    "exchange": "NASDAQ",
    "securityType": "common_stock",
    "sector": "information_technology",
}
AMD = {
    "symbol": "AMD",
    "name": "Advanced Micro Devices, Inc.",
    "exchange": "NASDAQ",
    "securityType": "common_stock",
    "sector": "information_technology",
}
TSLA = {
    "symbol": "TSLA",
    "name": "Tesla, Inc.",
    "exchange": "NASDAQ",
    "securityType": "common_stock",
    "sector": "consumer_discretionary",
}

OVERVIEW = {
    "marketStatus": "open",
    "sessionDate": "2026-11-25",
    "opensAt": "2026-11-25T14:30:00Z",
    "closesAt": "2026-11-25T21:00:00Z",
    "stockCount": 5612,
    "advancers": 3120,
    "decliners": 2204,
    "unchanged": 251,
    "unavailable": 37,
    "lastPriceUpdateAt": "2026-11-25T14:47:00Z",
}

TRENDING = {
    "sessionDate": "2026-11-25",
    "stocks": [
        {"rank": 1, **NVDA, "quote": NVDA_Q, "dayVolume": 96310442},
        {"rank": 2, **AMD, "quote": AMD_Q, "dayVolume": 41877015},
        {"rank": 3, **AAPL, "quote": AAPL_Q, "dayVolume": 48210334},
    ],
}

STOCKS_FILTERED = {
    "stocks": [
        {**AAPL, "quote": AAPL_Q},
        {**AMD, "quote": AMD_Q},
    ],
    "nextCursor": "eyJhZnRlciI6IkFNRCIsImYiOiJlNGQ5In0",
}

STOCKS_SEARCH = {
    "stocks": [
        {**MSFT, "quote": MSFT_Q},
    ],
    "nextCursor": None,
}

STOCKS_EMPTY = {"stocks": [], "nextCursor": None}

STOCK_DETAIL = {
    **AAPL,
    "quote": AAPL_Q,
    "currency": "USD",
    "active": True,
    "delistedOn": None,
    "dayOpen": "225.02",
    "dayHigh": "228.10",
    "dayLow": "224.85",
    "dayVolume": 48210334,
}

PRICE_DELAYED = AAPL_Q
PRICE_STALE = TSLA_Q
PRICE_UNAVAILABLE = quote(
    None,
    "224.10",
    None,
    None,
    provider_time="2026-11-25T13:40:00Z",
    age=4920,
    freshness="unavailable",
)

HISTORY = {
    "symbol": "AAPL",
    "range": "1y",
    "interval": "1d",
    "splitAdjusted": True,
    "lastBarDate": "2026-11-24",
    "bars": [
        {
            "sessionDate": "2025-11-25",
            "open": "176.20",
            "high": "178.05",
            "low": "175.60",
            "close": "177.84",
            "volume": 54210911,
        },
        {
            "sessionDate": "2025-11-26",
            "open": "177.90",
            "high": "179.30",
            "low": "177.10",
            "close": "178.65",
            "volume": 47120530,
        },
        {
            "sessionDate": "2026-11-24",
            "open": "223.40",
            "high": "225.00",
            "low": "222.95",
            "close": "224.10",
            "volume": 51873220,
        },
    ],
}

HISTORY_EMPTY = {
    "symbol": "NEWC",
    "range": "1y",
    "interval": "1d",
    "splitAdjusted": True,
    "lastBarDate": None,
    "bars": [],
}

WATCHLIST_ID = "5b0c7e1a-8f2d-4c55-9a61-2f0d4b9e7c31"

WATCHLISTS = {
    "watchlists": [
        {
            "watchlistId": WATCHLIST_ID,
            "name": "My Watchlist",
            "itemCount": 2,
            "createdAt": "2026-10-02T08:15:00Z",
        },
    ],
    "nextCursor": None,
}

WATCHLISTS_EMPTY = {"watchlists": [], "nextCursor": None}

MSFT_ITEM = {
    **{k: MSFT[k] for k in ("symbol", "name")},
    "active": True,
    "delistedOn": None,
    "addedAt": "2026-11-25T15:03:12Z",
    "quote": MSFT_Q,
}

WATCHLIST = {
    "watchlistId": WATCHLIST_ID,
    "name": "My Watchlist",
    "itemCount": 2,
    "createdAt": "2026-10-02T08:15:00Z",
    "items": [
        {
            "symbol": "TSLA",
            "name": "Tesla, Inc.",
            "active": True,
            "delistedOn": None,
            "addedAt": "2026-11-20T16:40:05Z",
            "quote": TSLA_Q,
        },
        {
            "symbol": "AAPL",
            "name": "Apple Inc.",
            "active": True,
            "delistedOn": None,
            "addedAt": "2026-10-02T08:16:44Z",
            "quote": AAPL_Q,
        },
    ],
}

WATCHLIST_EMPTY = {
    "watchlistId": WATCHLIST_ID,
    "name": "My Watchlist",
    "itemCount": 0,
    "createdAt": "2026-10-02T08:15:00Z",
    "items": [],
}

TRENDING_EMPTY = {"sessionDate": "2026-11-25", "stocks": []}
