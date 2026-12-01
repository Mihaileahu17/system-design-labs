"""Declared responses for the OpenAPI document: success examples and error responses."""

from ..schemas.base import Error

ExampleSet = dict[str, tuple[str, dict]]
ErrorDoc = tuple[str, str, str]  # (description, code, message)


def ok(description: str, examples: ExampleSet) -> dict:
    """A success response with named examples: {name: (summary, value)}."""
    return {
        "description": description,
        "content": {
            "application/json": {
                "examples": {
                    k: {"summary": s, "value": v} for k, (s, v) in examples.items()
                }
            }
        },
    }


_ERRORS: dict[int, ErrorDoc] = {
    400: (
        "Invalid input",
        "invalid_symbol",
        "symbol must be 1-5 uppercase letters, optionally followed by .A-.ZZ",
    ),
    401: (
        "Authentication missing, invalid or expired",
        "authentication_required",
        "Sign in to continue",
    ),
    404: ("Resource not visible to this User", "not_found", "Not found"),
    422: (
        "Well-formed but not allowed by product rules",
        "stock_not_supported",
        "MSFT is not an active supported Stock",
    ),
    429: (
        "Too many requests for this User; wait Retry-After seconds",
        "rate_limited",
        "Too many requests, retry after 5 seconds",
    ),
    503: (
        "The operation cannot be completed now",
        "service_unavailable",
        "Data is temporarily unavailable, retry",
    ),
}

RETRY_AFTER = {
    "Retry-After": {
        "description": "Seconds the client must wait before retrying",
        "schema": {"type": "integer", "example": 5},
    }
}

# Overrides shared by several operations.
STOCK_404: dict[int, ErrorDoc] = {
    404: ("Unknown symbol", "stock_not_found", "No Stock with symbol ZZZZ")
}
WATCHLIST_404: dict[int, ErrorDoc] = {
    404: (
        "No Watchlist visible to this User (missing or owned by someone else)",
        "watchlist_not_found",
        "Watchlist not found",
    )
}
WRITE_503: dict[int, ErrorDoc] = {
    503: (
        "Write not confirmed; retry is safe",
        "change_not_confirmed",
        "The change could not be confirmed, retry",
    )
}


def errors(*statuses: int, overrides: dict[int, ErrorDoc] | None = None) -> dict:
    """Build the `responses=` mapping for the given error statuses with Error schema and an example."""
    out: dict = {}
    for status in statuses:
        description, code, message = (overrides or {}).get(status, _ERRORS[status])
        out[status] = {
            "model": Error,
            "description": description,
            "content": {
                "application/json": {
                    "example": {"error": {"code": code, "message": message}}
                }
            },
        }
        if status in (429, 503):
            out[status]["headers"] = RETRY_AFTER
    return out
