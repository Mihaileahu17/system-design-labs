"""Contract checks: public vs protected routes, roles, validation codes (400), stubs (501), privacy examples, OpenAPI drift."""

import json
import uuid
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from app.api import examples as ex
from app.main import app

client = TestClient(app)
CLIENT = {"Authorization": "Bearer client-token"}
PROVIDER = {"Authorization": "Bearer provider-token"}
ADMIN = {"Authorization": "Bearer admin-token"}
RID = ex.REQ_ANA
SID = ex.SESSION
PID = ex.ANA


def key():
    return {"Idempotency-Key": str(uuid.uuid4())}


SEARCH_Q = "category=babysitter&sector=botanica&date=2026-12-08&starts=12:00&durationHours=4"
DOC_ID = "9d8c7b6a-5f4e-4d3c-8b2a-190807060504"

# (method, url, json body, headers of the right role); the right role must reach the stub (501).
OPERATIONS = [
    ("GET", "/v1/me", None, CLIENT),
    ("PATCH", "/v1/me", {"displayName": "Elena", "locale": "ro"}, CLIENT),
    ("PUT", "/v1/me/device", {"platform": "android", "pushToken": "f" * 40}, CLIENT),
    ("GET", "/v1/me/beneficiaries", None, CLIENT),
    ("POST", "/v1/me/beneficiaries", {"firstName": "Matei", "ageYears": 6, "category": "babysitter"}, CLIENT),
    ("DELETE", f"/v1/me/beneficiaries/{ex.BENEFICIARY}", None, CLIENT),
    ("GET", f"/v1/providers?{SEARCH_Q}", None, CLIENT),
    ("GET", f"/v1/providers/{PID}", None, CLIENT),
    ("GET", f"/v1/providers/{PID}/reviews", None, CLIENT),
    ("GET", f"/v1/providers/{PID}/photo", None, CLIENT),
    ("GET", "/v1/provider-profile", None, PROVIDER),
    ("PUT", "/v1/provider-profile", {"displayName": "Ana M.", "categories": ["babysitter"], "sectors": ["botanica"], "hourlyRateMdl": 120, "experienceYears": 3}, PROVIDER),
    ("POST", "/v1/provider-profile/submit", None, PROVIDER),
    ("GET", "/v1/provider-profile/availability", None, PROVIDER),
    ("PUT", "/v1/provider-profile/availability/weekly", {"slots": [{"weekday": 1, "starts": "15:00", "ends": "20:00"}]}, PROVIDER),
    ("POST", "/v1/provider-profile/availability/blocked-days", {"day": "2026-12-24"}, PROVIDER),
    ("DELETE", "/v1/provider-profile/availability/blocked-days/2026-12-24", None, PROVIDER),
    ("POST", "/v1/session-requests", ex.CREATE_BODY, CLIENT),
    ("GET", "/v1/session-requests?as=client", None, CLIENT),
    ("GET", f"/v1/session-requests/{RID}", None, PROVIDER),
    ("POST", f"/v1/session-requests/{RID}/accept", None, PROVIDER),
    ("POST", f"/v1/session-requests/{RID}/decline", {"reason": "busy"}, PROVIDER),
    ("POST", f"/v1/session-requests/{RID}/withdraw", None, CLIENT),
    ("GET", f"/v1/session-requests/{RID}/alternatives", None, CLIENT),
    ("GET", "/v1/sessions", None, PROVIDER),
    ("GET", f"/v1/sessions/{SID}", None, CLIENT),
    ("POST", f"/v1/sessions/{SID}/cancel", {"reason": "Copilul este bolnav"}, CLIENT),
    ("POST", f"/v1/sessions/{SID}/not-held", {"note": "Nu a venit"}, CLIENT),
    ("POST", f"/v1/sessions/{SID}/review", {"rating": 5, "text": "Foarte bine"}, CLIENT),
    ("POST", f"/v1/reviews/{SID}/reply", {"text": "Mulțumesc"}, PROVIDER),
    ("POST", "/v1/incidents", {"providerId": PID, "description": "Comportament nepotrivit cu copilul"}, CLIENT),
    ("GET", "/v1/admin/verifications", None, ADMIN),
    ("GET", f"/v1/admin/providers/{PID}/documents/{DOC_ID}", None, ADMIN),
    ("POST", f"/v1/admin/providers/{PID}/approve", None, ADMIN),
    ("POST", f"/v1/admin/providers/{PID}/reject", {"reason": "Cazier vechi"}, ADMIN),
    ("POST", f"/v1/admin/providers/{PID}/suspend", {"reason": "Incident confirmat"}, ADMIN),
    ("POST", f"/v1/admin/sessions/{SID}/resolve", {"outcome": "held"}, ADMIN),
]


def call(method, url, body, headers):
    return client.request(method, url, json=body, headers={**headers, **key()})


@pytest.mark.parametrize(("method", "url", "body", "headers"), OPERATIONS)
def test_protected_route_without_token_is_401(method, url, body, headers):
    r = client.request(method, url, json=body, headers=key())
    assert r.status_code == 401
    assert r.json()["error"]["code"] == "authentication_required"


@pytest.mark.parametrize(("method", "url", "body", "headers"), OPERATIONS)
def test_right_role_reaches_stub_501(method, url, body, headers):
    r = call(method, url, body, headers)
    assert r.status_code == 501, r.text
    assert r.json()["error"]["code"] == "not_implemented"


def test_document_upload_reaches_stub():
    r = client.post("/v1/provider-profile/documents", headers={**PROVIDER, **key()},
                    data={"kind": "criminal_record", "issuedOn": "2026-11-20"}, files={"file": ("cazier.pdf", b"%PDF-1.7", "application/pdf")})
    assert r.status_code == 501


@pytest.mark.parametrize(
    ("method", "url", "body", "headers"),
    [
        ("POST", "/v1/session-requests", ex.CREATE_BODY, PROVIDER),           # a Provider cannot send requests
        ("POST", f"/v1/session-requests/{RID}/accept", None, CLIENT),         # a Client cannot accept
        ("GET", "/v1/admin/verifications", None, PROVIDER),                   # only the Administrator
        ("GET", f"/v1/providers?{SEARCH_Q}", None, PROVIDER),                 # search is for Clients
        ("GET", "/v1/me/beneficiaries", None, ADMIN),
    ],
)
def test_wrong_role_is_403(method, url, body, headers):
    r = call(method, url, body, headers)
    assert r.status_code == 403
    assert r.json()["error"]["code"] == "role_not_allowed"


@pytest.mark.parametrize(
    ("url", "body"),
    [("/v1/auth/code", {"phone": "+37369123456"}), ("/v1/auth/token", {"phone": "+37369123456", "code": "482913", "role": "client"}),
     ("/v1/auth/refresh", {"refreshToken": "rt_9f0c2b6e4d1a4f3c8e7b5a2d1c0f9e8d"})],
)
def test_auth_routes_are_public(url, body):
    assert client.post(url, json=body).status_code == 501


def bad_create(**changes):
    return {**ex.CREATE_BODY, **changes}


@pytest.mark.parametrize(
    ("method", "url", "body", "headers", "code"),
    [
        ("POST", "/v1/auth/code", {"phone": "069123456"}, {}, "invalid_phone"),
        ("POST", "/v1/auth/token", {"phone": "+37369123456", "code": "12"}, {}, "invalid_code"),
        ("POST", "/v1/session-requests", bad_create(providerIds=[str(uuid.uuid4()) for _ in range(4)]), CLIENT, "invalid_provider_ids"),
        ("POST", "/v1/session-requests", bad_create(startsAt="2026-12-08T12:00:00"), CLIENT, "invalid_starts_at"),
        ("POST", "/v1/session-requests", bad_create(durationHours=9), CLIENT, "invalid_duration_hours"),
        ("POST", "/v1/session-requests", bad_create(clientId=str(uuid.uuid4())), CLIENT, "unknown_field"),
        ("POST", "/v1/session-requests", bad_create(state="accepted"), CLIENT, "unknown_field"),
        ("GET", "/v1/session-requests/not-a-uuid", None, CLIENT, "invalid_request_id"),
        ("GET", "/v1/providers?category=nanny&sector=botanica&date=2026-12-08&starts=12:00&durationHours=4", None, CLIENT, "invalid_category"),
        ("GET", "/v1/providers?category=babysitter&sector=botanica&date=2026-12-08&starts=25:00&durationHours=4", None, CLIENT, "invalid_starts"),
        ("PUT", "/v1/provider-profile/availability/weekly", {"slots": [{"weekday": 8, "starts": "15:00", "ends": "20:00"}]}, PROVIDER, "invalid_weekday"),
        ("POST", f"/v1/sessions/{SID}/review", {"rating": 6}, CLIENT, "invalid_rating"),
    ],
)
def test_invalid_input_is_400(method, url, body, headers, code):
    r = call(method, url, body, headers)
    assert r.status_code == 400, r.text
    assert r.json()["error"]["code"] == code


def test_missing_idempotency_key_is_400():
    r = client.post(f"/v1/session-requests/{RID}/accept", headers=PROVIDER)
    assert r.status_code == 400
    assert r.json()["error"]["code"] == "idempotency_key_required"


def test_malformed_idempotency_key_is_400():
    r = client.post(f"/v1/session-requests/{RID}/accept", headers={**PROVIDER, "Idempotency-Key": "abc"})
    assert r.json()["error"]["code"] == "invalid_idempotency_key"


def test_provider_example_before_acceptance_hides_beneficiary():
    """FR-19 in the published contract: before acceptance the Provider sees no name, needs, address or phone."""
    before = ex.PROVIDER_VIEW_BEFORE
    assert before["beneficiaryDetails"] is None and before["address"] is None and before["counterpartPhone"] is None
    assert set(before["beneficiary"]) == {"category", "ageYears"}


def test_published_examples_keep_nulls():
    op = app.openapi()["paths"]["/v1/session-requests/{requestId}"]["get"]
    value = op["responses"]["200"]["content"]["application/json"]["examples"]["providerBefore"]["value"]
    assert value["address"] is None


def test_committed_openapi_matches_code():
    committed = json.loads((Path(__file__).parents[1] / "openapi.json").read_text())
    assert committed == app.openapi()


def test_idempotent_operations_document_key_reuse():
    spec = app.openapi()
    checked = 0
    for path, item in spec["paths"].items():
        for method, operation in item.items():
            if not any(p["name"] == "Idempotency-Key" for p in operation.get("parameters", [])):
                continue
            examples = operation["responses"]["422"]["content"]["application/json"]["examples"]
            assert examples["idempotency_key_reused"]["value"]["error"]["code"] == "idempotency_key_reused", (method, path)
            checked += 1
    assert checked == 17
    rule = spec["paths"]["/v1/session-requests"]["post"]["responses"]["422"]["content"]["application/json"]["examples"]
    assert "start_too_soon" in rule
