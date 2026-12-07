"""Declared responses for the OpenAPI document: success examples and error responses."""

from ..schemas.base import Error

ExampleSet = dict[str, tuple[str, dict]]
ErrorDoc = tuple[str, str, str]  # (description, code, message)


def ok(description: str, examples: ExampleSet) -> dict:
    return {
        "description": description,
        "content": {"application/json": {"examples": {k: {"summary": s, "value": v} for k, (s, v) in examples.items()}}},
    }


_ERRORS: dict[int, ErrorDoc] = {
    400: ("Invalid input", "invalid_starts_at", "startsAt: Input should have timezone info"),
    401: ("Authentication missing, invalid or expired", "authentication_required", "Sign in to continue"),
    403: ("The account's role may not use this operation", "role_not_allowed", "This operation is for: provider"),
    404: ("Resource not visible to this account (missing or someone else's)", "not_found", "Not found"),
    409: ("The state changed meanwhile; the body says what it is now", "request_not_pending", "The request is no longer waiting for an answer"),
    422: ("Well-formed but not allowed by a product rule", "rule_violation", "Not allowed"),
    429: ("Too many requests; wait Retry-After seconds", "rate_limited", "Too many requests, retry after 30 seconds"),
    503: ("Not completed; retrying with the same Idempotency-Key is safe", "service_unavailable", "Temporarily unavailable, retry"),
}

IDEMPOTENCY_KEY_REUSED: ErrorDoc = (
    "The Idempotency-Key was already used by this account with a different request",
    "idempotency_key_reused",
    "This Idempotency-Key was already used with a different request",
)

RETRY_AFTER = {"Retry-After": {"description": "Seconds to wait before retrying", "schema": {"type": "integer", "example": 30}}}


def errors(*statuses: int, overrides: dict[int, ErrorDoc] | None = None) -> dict:
    out: dict = {}
    for status in statuses:
        description, code, message = (overrides or {}).get(status, _ERRORS[status])
        out[status] = {"model": Error, "description": description,
                       "content": {"application/json": {"example": {"error": {"code": code, "message": message}}}}}
        if status in (429, 503):
            out[status]["headers"] = RETRY_AFTER
    return out


AUTHED = (400, 401, 403, 429, 503)
