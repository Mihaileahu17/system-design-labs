"""Contract checks: auth, validation errors (400), stubs (501) and OpenAPI drift."""

import json
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)
AUTH = {"Authorization": "Bearer test-token"}
WL = "/v1/watchlists/5b0c7e1a-8f2d-4c55-9a61-2f0d4b9e7c31"

OPERATIONS = [
    ("GET", "/v1/market/overview", None),
    ("GET", "/v1/stocks/trending", None),
    ("GET", "/v1/stocks", None),
    ("GET", "/v1/stocks/AAPL", None),
    ("GET", "/v1/stocks/AAPL/price", None),
    ("GET", "/v1/stocks/AAPL/history", None),
    ("GET", "/v1/watchlists", None),
    ("GET", WL, None),
    ("POST", f"{WL}/items", {"symbol": "MSFT"}),
    ("DELETE", f"{WL}/items/MSFT", None),
]


def call(method, url, body=None, headers=AUTH, **kw):
    return client.request(method, url, json=body, headers=headers, **kw)


@pytest.mark.parametrize(("method", "url", "body"), OPERATIONS)
def test_missing_token_is_401(method, url, body):
    r = call(method, url, body, headers={})
    assert r.status_code == 401
    assert r.json() == {
        "error": {"code": "authentication_required", "message": "Sign in to continue"}
    }


@pytest.mark.parametrize(("method", "url", "body"), OPERATIONS)
def test_valid_request_reaches_stub_501(method, url, body):
    r = call(method, url, body)
    assert r.status_code == 501
    assert r.json()["error"]["code"] == "not_implemented"


@pytest.mark.parametrize(
    ("method", "url", "body", "code"),
    [
        ("GET", "/v1/stocks/aapl", None, "invalid_symbol"),
        ("GET", "/v1/stocks/trending?limit=0", None, "invalid_limit"),
        ("GET", "/v1/stocks/AAPL/history?range=2y", None, "invalid_range"),
        ("GET", "/v1/stocks?sector=crypto", None, "invalid_sector"),
        ("GET", "/v1/watchlists/not-a-uuid", None, "invalid_watchlist_id"),
        (
            "POST",
            f"{WL}/items",
            {"symbol": "MSFT", "addedAt": "2026-01-01T00:00:00Z"},
            "unknown_field",
        ),
        ("POST", f"{WL}/items", {"symbol": "msft"}, "invalid_symbol"),
    ],
)
def test_invalid_input_is_400(method, url, body, code):
    r = call(method, url, body)
    assert r.status_code == 400
    assert r.json()["error"]["code"] == code


def test_malformed_json_is_400():
    r = client.post(
        f"{WL}/items",
        content=b"{not json",
        headers={**AUTH, "Content-Type": "application/json"},
    )
    assert r.status_code == 400
    assert r.json() == {
        "error": {"code": "invalid_json", "message": "Request body is not valid JSON"}
    }


def test_committed_openapi_matches_code():
    """Fails when the code changed but openapi.json was not regenerated (uv run python generate_openapi.py)."""
    committed = json.loads((Path(__file__).parents[1] / "openapi.json").read_text())
    assert committed == app.openapi()
