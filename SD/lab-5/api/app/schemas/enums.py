"""Closed value sets shared by the data model and the API."""

from enum import StrEnum


class Exchange(StrEnum):
    NASDAQ = "NASDAQ"
    NYSE = "NYSE"
    NYSE_AMERICAN = "NYSE_AMERICAN"


class SecurityType(StrEnum):
    common_stock = "common_stock"
    adr = "adr"


class Sector(StrEnum):
    """GICS sectors as returned by the Market Data Provider reference data."""

    communication_services = "communication_services"
    consumer_discretionary = "consumer_discretionary"
    consumer_staples = "consumer_staples"
    energy = "energy"
    financials = "financials"
    health_care = "health_care"
    industrials = "industrials"
    information_technology = "information_technology"
    materials = "materials"
    real_estate = "real_estate"
    utilities = "utilities"


class Freshness(StrEnum):
    """Derived at response time from providerTime, the current time and the trading calendar.

    Clients must treat an unknown value like `unavailable`.
    """

    delayed = "delayed"  # in session, age <= 20 min: "Întârziat ~15 min"
    stale = "stale"  # in session, 20 min < age <= 60 min: warning with HH:MM ET
    unavailable = "unavailable"  # in session, age > 60 min, or no accepted price
    at_close = "at_close"  # outside the session: closing price of the last session


class MarketStatus(StrEnum):
    open = "open"
    closed = "closed"


class HistoryRange(StrEnum):
    three_months = "3m"
    six_months = "6m"
    one_year = "1y"
    five_years = "5y"
