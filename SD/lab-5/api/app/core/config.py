"""API metadata published in the OpenAPI document."""

API_TITLE = "Personal Investment Dashboard API"
API_VERSION = "1.0.0"
API_PREFIX = "/v1"
SERVERS = [
    {"url": "https://api.dashboard.example", "description": "Production (example)"}
]

API_DESCRIPTION = """
Read-only market data and a private Watchlist for authenticated Users.

* **Auth:** every operation needs `Authorization: Bearer <access-token>`. The owner of
  private data is the token subject (`sub`); it is never accepted from the client.
* **Versioning:** major version in the path (`/v1`). Adding optional response fields or
  new enum values is compatible; clients must ignore unknown fields and treat an unknown
  `freshness` like `unavailable`.
* **Money:** decimal strings plus `currency`. A missing price is `null`, never `0.00`.
* **Freshness:** derived from `providerTime`, not from when the response was cached.
* **Rate limits:** `429` with `Retry-After`; the client waits at least that long.
* **Status:** all handlers are Lab 5 stubs and return `501 not_implemented`.
"""
