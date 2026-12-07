"""Test data for the search measurement (section 4.4), written into the schema of the real models (section 5.2).

Volumes = design target from section 2.1: 2,000 Providers, 20,000 Clients, ~20,000 sessions per month.
Run from api/ after `alembic upgrade head`: PYTHONPATH=. uv run --group bench python ../bench/seed.py
"""

import random
import sys
import time as clock
import uuid
from collections.abc import Iterable
from datetime import UTC, date, datetime, time, timedelta
from typing import Any
from zoneinfo import ZoneInfo

import psycopg
from faker import Faker
from psycopg import sql
from psycopg.types.json import Jsonb
from psycopg.types.range import Range
from sqlalchemy import Table

from app.core.config import DATABASE_URL
from app.db import Base
from app.db.models import (
    Account,
    Beneficiary,
    BlockedDay,
    ProviderProfile,
    RequestGroup,
    Session,
    SessionRequest,
    WeeklySlot,
)
from app.schemas.enums import Category, Sector, Subject

PROVIDERS = 2_000
CLIENTS = 20_000
SESSION_ATTEMPTS = 260_000
HISTORY_DAYS, FUTURE_DAYS = 365, 30
TZ = ZoneInfo("Europe/Chisinau")

rng = random.Random(42)
fake = Faker("ro_RO")
fake.seed_instance(42)

NOW = datetime.now(TZ).replace(minute=0, second=0, microsecond=0)
TODAY = NOW.date()
STREETS = [fake.street_address() for _ in range(500)]


def new_id() -> uuid.UUID:
    return uuid.UUID(int=rng.getrandbits(128), version=4)


def short_name() -> str:
    return f"{fake.first_name()} {fake.last_name()[0]}."


def make_providers() -> tuple[list[dict], list[dict], list[dict], list[dict]]:
    accounts, profiles, slots, blocked = [], [], [], []
    for n in range(PROVIDERS):
        provider_id = new_id()
        accounts.append({"account_id": provider_id, "role": "provider", "phone": f"+3736{n:07d}", "display_name": None})
        category = rng.choices([Category.babysitter, Category.tutor, Category.elder_carer], weights=[40, 40, 20])[0]
        pending = rng.random() < 0.05
        profiles.append({
            "provider_id": provider_id,
            "display_name": short_name(),
            "categories": [category.value],
            "subjects": [s.value for s in rng.sample(list(Subject), rng.randint(1, 2))] if category is Category.tutor else [],
            "sectors": [s.value for s in rng.sample(list(Sector), rng.randint(1, 3))],
            "hourly_rate_mdl": rng.randrange(60, 260, 10),
            "experience_years": rng.randint(0, 20),
            "verification_state": "pending" if pending else "approved",
            "verified_until": None if pending else TODAY + timedelta(days=rng.randint(30, 360)),
            "submitted_at": NOW - timedelta(days=rng.randint(0, 2)) if pending else None,
            "suspended": not pending and rng.random() < 0.01,
        })
        for weekday in range(1, 8):
            if rng.random() < 4 / 7:
                start = rng.randint(8, 15)
                slots.append({
                    "provider_id": provider_id,
                    "weekday": weekday,
                    "starts": time(start),
                    "ends": time(min(start + rng.randint(3, 8), 22)),
                })
        for day in {TODAY + timedelta(days=rng.randint(0, FUTURE_DAYS)) for _ in range(2)}:
            blocked.append({"provider_id": provider_id, "day": day})
    return accounts, profiles, slots, blocked


def make_clients() -> tuple[list[dict], list[dict]]:
    accounts, beneficiaries = [], []
    ages = {Category.babysitter: (0, 12), Category.tutor: (6, 22), Category.elder_carer: (60, 95)}
    for n in range(CLIENTS):
        client_id = new_id()
        accounts.append({"account_id": client_id, "role": "client", "phone": f"+3737{n:07d}", "display_name": fake.first_name()})
        for _ in range(2 if rng.random() < 0.3 else 1):
            category = rng.choices(list(ages), weights=[45, 35, 20])[0]
            beneficiaries.append({
                "beneficiary_id": new_id(),
                "client_id": client_id,
                "first_name": fake.first_name(),
                "age_years": rng.randint(*ages[category]),
                "category": category.value,
            })
    return accounts, beneficiaries


def make_sessions(profiles: list[dict], beneficiaries: list[dict]) -> tuple[list[dict], list[dict], list[dict]]:
    """Accepted requests on the hour grid; a candidate that would overlap for its Provider or Beneficiary is skipped."""
    bookable = [p for p in profiles if p["verification_state"] == "approved"]
    busy: set[tuple[Any, date, int]] = set()
    groups, requests, sessions = [], [], []
    for _ in range(SESSION_ATTEMPTS):
        provider = rng.choice(bookable)
        beneficiary = rng.choice(beneficiaries)
        day = TODAY + timedelta(days=rng.randrange(-HISTORY_DAYS, FUTURE_DAYS))
        start_hour, hours = rng.randint(8, 19), rng.randint(1, 4)
        keys = [(who, day, h) for who in (provider["provider_id"], beneficiary["beneficiary_id"]) for h in range(start_hour, start_hour + hours)]
        if any(k in busy for k in keys):
            continue
        busy.update(keys)

        starts = datetime.combine(day, time(start_hour), TZ)
        ends = starts + timedelta(hours=hours)
        sent_at = starts - timedelta(days=rng.randint(1, 7), hours=rng.randint(0, 10))
        decided_at = sent_at + timedelta(minutes=rng.randint(5, 200))
        group_id, request_id = new_id(), new_id()
        during = Range(starts, ends, "[)")
        groups.append({
            "group_id": group_id,
            "client_id": beneficiary["client_id"],
            "beneficiary_id": beneficiary["beneficiary_id"],
            "during": during,
            "sector": rng.choice(provider["sectors"]),
            "street": rng.choice(STREETS),
            "created_at": sent_at,
        })
        requests.append({
            "request_id": request_id,
            "group_id": group_id,
            "provider_id": provider["provider_id"],
            "state": "accepted",
            "closed_reason": "accepted",
            "deadline_at": sent_at + timedelta(hours=4),
            "opened_at": decided_at - timedelta(minutes=1),
            "decided_at": decided_at,
            "created_at": sent_at,
        })
        sessions.append({
            "session_id": new_id(),
            "request_id": request_id,
            "provider_id": provider["provider_id"],
            "beneficiary_id": beneficiary["beneficiary_id"],
            "client_id": beneficiary["client_id"],
            "during": during,
            "state": "scheduled" if starts >= NOW else "completed",
            "beneficiary_snapshot": Jsonb({"firstName": beneficiary["first_name"], "ageYears": beneficiary["age_years"]}),
            "created_at": decided_at,
        })
    return groups, requests, sessions


def add_counters(profiles: list[dict], sessions: list[dict]) -> None:
    done: dict[uuid.UUID, int] = {}
    for s in sessions:
        if s["state"] == "completed":
            done[s["provider_id"]] = done.get(s["provider_id"], 0) + 1
    for p in profiles:
        p["sessions_done"] = done.get(p["provider_id"], 0)
        p["rating_count"] = round(p["sessions_done"] * rng.uniform(0.3, 0.7))
        p["rating_sum"] = round(p["rating_count"] * rng.uniform(3.5, 5.0))


def copy_rows(cur: psycopg.Cursor, table: Table, rows: Iterable[dict]) -> int:
    rows = list(rows)
    columns = list(rows[0])
    unknown = set(columns) - set(table.columns.keys())
    if unknown:
        sys.exit(f"{table.name}: columns not in the model: {unknown}")
    statement = sql.SQL("COPY {} ({}) FROM STDIN").format(
        sql.Identifier(table.name), sql.SQL(", ").join(map(sql.Identifier, columns))
    )
    with cur.copy(statement) as copy:
        for row in rows:
            copy.write_row([row[c] for c in columns])
    return len(rows)


def main() -> None:
    t0 = clock.perf_counter()
    provider_accounts, profiles, slots, blocked = make_providers()
    client_accounts, beneficiaries = make_clients()
    groups, requests, sessions = make_sessions(profiles, beneficiaries)
    add_counters(profiles, sessions)
    print(f"generated in {clock.perf_counter() - t0:.1f} s; {SESSION_ATTEMPTS - len(sessions):,} overlapping candidates skipped")

    with psycopg.connect(DATABASE_URL.replace("+psycopg", "")) as conn, conn.cursor() as cur:
        tables = sql.SQL(", ").join(map(sql.Identifier, Base.metadata.tables))
        cur.execute(sql.SQL("TRUNCATE {} RESTART IDENTITY CASCADE").format(tables))
        for model, rows in [
            (Account, provider_accounts + client_accounts),
            (Beneficiary, beneficiaries),
            (ProviderProfile, profiles),
            (WeeklySlot, slots),
            (BlockedDay, blocked),
            (RequestGroup, groups),
            (SessionRequest, requests),
            (Session, sessions),
        ]:
            print(f"{model.__tablename__:>16}: {copy_rows(cur, model.__table__, rows):>7,} rows")
    with psycopg.connect(DATABASE_URL.replace("+psycopg", ""), autocommit=True) as conn:
        conn.execute(sql.SQL("ANALYZE"))
    print(f"done in {clock.perf_counter() - t0:.1f} s (NOW = {NOW.astimezone(UTC):%Y-%m-%d %H:%M} UTC)")


if __name__ == "__main__":
    main()
