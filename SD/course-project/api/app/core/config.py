"""API metadata published in the OpenAPI document, and the database address."""

import os

DATABASE_URL = os.environ.get("DATABASE_URL", "postgresql+psycopg://postgres:postgres@127.0.0.1:5432/sprijin")

API_TITLE = "Sprijin Acasă API"
API_VERSION = "1.0.0"
API_PREFIX = "/v1"
SERVERS = [{"url": "https://api.sprijinacasa.example", "description": "Production (example)"}]

API_DESCRIPTION = """
Backend for the Sprijin Acasă mobile app (Clients, Providers) and admin console.
**All product rules live here**: deadlines, "first acceptance wins", data visibility, expiry.

* **Auth:** phone number + SMS code → `Authorization: Bearer <access-token>` (15 min) and a
  refresh token (30 days). The acting account always comes from the token, never from the body.
* **Roles:** `client`, `provider`, `admin`. A route for another role answers `403 role_not_allowed`.
* **Idempotency:** every POST that creates or changes state (except `/auth/*`) requires `Idempotency-Key` (UUID).
  Repeating it returns the first result (FR-25).
* **Errors:** one structure `{"error": {"code", "message"}}`. `400` invalid input, `404` resource not
  visible to this account, `409` state changed meanwhile, `422` product rule, `429` with `Retry-After`.
* **Time:** ISO 8601 with offset; deadlines are computed in Chișinău day hours (08:00–22:00).
* **Status:** all services are section 5 stubs and return `501 not_implemented`.
"""
