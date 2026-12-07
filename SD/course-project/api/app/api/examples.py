"""Realistic example payloads published in the OpenAPI document.

Moment: Monday 2026-12-07, 23:10 Chișinău time (UTC+2). Elena asks for a babysitter for Matei (6)
on Tuesday 12:00-16:00 from Ana and Ion (section 1.6). Deadline: Tuesday 10:00.
"""

ANA = "1f2e3d4c-0000-4000-8000-000000000a01"
ION = "1f2e3d4c-0000-4000-8000-000000000a02"
GROUP = "7a1c9e20-3b4d-4e5f-8a9b-0c1d2e3f4a50"
REQ_ANA = "7a1c9e20-3b4d-4e5f-8a9b-0c1d2e3f4a51"
REQ_ION = "7a1c9e20-3b4d-4e5f-8a9b-0c1d2e3f4a52"
SESSION = "5e6f7a8b-1c2d-4e3f-9a0b-1c2d3e4f5a60"
BENEFICIARY = "2b3c4d5e-6f70-4182-9394-a5b6c7d8e9f0"

ANA_BRIEF = {"providerId": ANA, "displayName": "Ana M.", "photoUrl": f"/v1/providers/{ANA}/photo?v=3"}
ION_BRIEF = {"providerId": ION, "displayName": "Ion C.", "photoUrl": None}

ANA_CARD = {
    **ANA_BRIEF,
    "categories": ["babysitter"],
    "subjects": [],
    "sectors": ["botanica", "centru"],
    "hourlyRateMdl": 120,
    "ratingAvg": "4.85",
    "ratingCount": 27,
    "sessionsDone": 64,
    "verifiedUntil": "2027-09-14",
}
ION_CARD = {**ION_BRIEF, "categories": ["babysitter", "tutor"], "subjects": ["math"], "sectors": ["botanica"], "hourlyRateMdl": 100,
            "ratingAvg": None, "ratingCount": 0, "sessionsDone": 0, "verifiedUntil": "2027-11-30"}

SEARCH = {"providers": [ANA_CARD, ION_CARD], "nextCursor": None}
SEARCH_EMPTY = {"providers": [], "nextCursor": None}

PREVIEW = {"category": "babysitter", "ageYears": 6}
DETAILS = {"firstName": "Matei", "needs": "Alergic la arahide"}
ADDRESS = {"sector": "botanica", "street": "str. Dacia 23", "details": "bl. 2, ap. 41, interfon 41"}

CREATE_BODY = {
    "beneficiaryId": BENEFICIARY,
    "providerIds": [ANA, ION],
    "startsAt": "2026-12-08T12:00:00+02:00",
    "durationHours": 4,
    "address": ADDRESS,
    "notes": "Matei doarme la 13:00.",
}


def _view(request_id, provider, state="sent", closed=None, details=None, address=None, phone=None, session=None):
    return {
        "requestId": request_id, "groupId": GROUP, "state": state, "closedReason": closed,
        "deadlineAt": "2026-12-08T10:00:00+02:00", "startsAt": "2026-12-08T12:00:00+02:00", "endsAt": "2026-12-08T16:00:00+02:00",
        "repeatWeeks": 1, "provider": provider, "clientFirstName": "Elena", "beneficiary": PREVIEW,
        "beneficiaryDetails": details, "address": address, "sector": "botanica", "notes": "Matei doarme la 13:00.",
        "counterpartPhone": phone, "sessionId": session, "createdAt": "2026-12-07T23:10:04+02:00",
    }


GROUP_CREATED = {"groupId": GROUP, "requests": [_view(REQ_ANA, ANA_BRIEF, address=ADDRESS), _view(REQ_ION, ION_BRIEF, address=ADDRESS)]}
PROVIDER_VIEW_BEFORE = _view(REQ_ANA, ANA_BRIEF)
PROVIDER_VIEW_AFTER = _view(REQ_ANA, ANA_BRIEF, "accepted", "accepted", DETAILS, ADDRESS, "+37369123456", SESSION)
ION_VIEW_WITHDRAWN = _view(REQ_ION, ION_BRIEF, "withdrawn", "chose_other_provider")

SESSION_ACCEPTED = {
    "sessionId": SESSION, "requestId": REQ_ANA, "state": "scheduled",
    "startsAt": "2026-12-08T12:00:00+02:00", "endsAt": "2026-12-08T16:00:00+02:00",
    "provider": ANA_BRIEF, "clientFirstName": "Elena", "beneficiary": PREVIEW, "beneficiaryDetails": DETAILS,
    "address": ADDRESS, "counterpartPhone": "+37369123456", "cancelledBy": None, "cancelReason": None,
    "lateCancellation": False, "finalizesAt": "2026-12-10T16:00:00+02:00", "canReview": False,
}
