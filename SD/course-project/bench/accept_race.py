"""Simultaneous acceptances on the real schema (section 6.2): exactly one winner, and what the lock order changes.

Run from api/ after `alembic upgrade head`: PYTHONPATH=. uv run python ../bench/accept_race.py
"""

import threading
import time
import uuid
from collections import Counter
from datetime import datetime, timedelta
from zoneinfo import ZoneInfo

import psycopg
from psycopg import errors
from psycopg.types.json import Jsonb
from psycopg.types.range import Range

from app.core.config import DATABASE_URL

URL = DATABASE_URL.replace("+psycopg", "")
TZ = ZoneInfo("Europe/Chisinau")
ROUNDS = 50
# Widens the window between the first UPDATE and the rest of the transaction, so the interleaving happens every round.
WINDOW = "SELECT pg_sleep(0.02)"


# Lock order tried before the accept's UPDATEs (section 6.2, rule R3): none, the owners, the owners and every request row.
MODES = ("none", "owners", "owners+rows")


def accept(conn: psycopg.Connection, request_id: uuid.UUID, provider_id: uuid.UUID, mode: str) -> str:
    """The accept transaction of section 6.2, rule R4; returns the outcome code."""
    try:
        with conn.transaction():
            row = conn.execute(
                "SELECT g.group_id, g.beneficiary_id, g.client_id, g.during FROM session_request r "
                "JOIN request_group g USING (group_id) WHERE r.request_id = %s AND r.provider_id = %s",
                (request_id, provider_id),
            ).fetchone()
            assert row
            _, beneficiary_id, client_id, during = row
            if mode != "none":
                conn.execute("SELECT 1 FROM beneficiary WHERE beneficiary_id = %s FOR NO KEY UPDATE", (beneficiary_id,))
                conn.execute("SELECT 1 FROM provider_profile WHERE provider_id = %s FOR NO KEY UPDATE", (provider_id,))
            if mode == "owners+rows":
                conn.execute(
                    "SELECT r.request_id FROM session_request r JOIN request_group g USING (group_id) "
                    "WHERE r.request_id = %s OR (r.state = 'sent' AND g.during && %s "
                    "AND (g.beneficiary_id = %s OR r.provider_id = %s)) "
                    "ORDER BY r.request_id FOR NO KEY UPDATE OF r",
                    (request_id, during, beneficiary_id, provider_id),
                )
            won = conn.execute(
                "UPDATE session_request SET state = 'accepted', closed_reason = 'accepted', decided_at = now(), "
                "opened_at = coalesce(opened_at, now()) "
                "WHERE request_id = %s AND provider_id = %s AND state = 'sent' AND now() < deadline_at RETURNING 1",
                (request_id, provider_id),
            ).fetchone()
            if not won:
                state = conn.execute(
                    "SELECT closed_reason FROM session_request WHERE request_id = %s", (request_id,)
                ).fetchone()
                return f"409 {state[0] if state else '?'}"
            conn.execute(WINDOW)
            conn.execute(
                "INSERT INTO session (request_id, provider_id, beneficiary_id, client_id, during, beneficiary_snapshot) "
                "VALUES (%s, %s, %s, %s, %s, %s)",
                (request_id, provider_id, beneficiary_id, client_id, during, Jsonb({"firstName": "Matei", "ageYears": 6})),
            )
            conn.execute(
                "UPDATE session_request SET state = 'withdrawn', closed_reason = 'chose_other_provider', decided_at = now() "
                "WHERE state = 'sent' AND group_id IN "
                "(SELECT group_id FROM request_group WHERE beneficiary_id = %s AND during && %s)",
                (beneficiary_id, during),
            )
            conn.execute(
                "UPDATE session_request r SET state = 'declined', closed_reason = 'provider_busy', decline_reason = 'busy', "
                "decided_at = now() FROM request_group g "
                "WHERE r.group_id = g.group_id AND r.provider_id = %s AND r.state = 'sent' AND g.during && %s",
                (provider_id, during),
            )
            conn.execute(
                "INSERT INTO outbox_message (recipient_id, channel, template, payload, related_request_id) "
                "VALUES (%s, 'push', 'request_accepted', %s, %s)",
                (client_id, Jsonb({"requestId": str(request_id)}), request_id),
            )
        return "200 accepted"
    except errors.DeadlockDetected:
        return "deadlock (40P01)"
    except errors.ExclusionViolation:
        return "409 exclusion (23P01)"
    except errors.UniqueViolation:
        return "409 unique (23505)"


def returning(cur: psycopg.Cursor) -> uuid.UUID:
    row = cur.fetchone()
    assert row
    return row[0]


def fixture(conn: psycopg.Connection, providers: int, beneficiaries: int) -> tuple[list[uuid.UUID], list[uuid.UUID], uuid.UUID]:
    client = uuid.uuid4()
    conn.execute("INSERT INTO account (account_id, role, phone) VALUES (%s, 'client', %s)", (client, f"+3739{uuid.uuid4().int % 10**7:07d}"))
    bens, provs = [], []
    for _ in range(beneficiaries):
        b = returning(conn.execute(
            "INSERT INTO beneficiary (client_id, first_name, age_years, category) VALUES (%s, 'Matei', 6, 'babysitter') "
            "RETURNING beneficiary_id", (client,),
        ))
        bens.append(b)
    for _ in range(providers):
        p = uuid.uuid4()
        conn.execute("INSERT INTO account (account_id, role, phone) VALUES (%s, 'provider', %s)", (p, f"+3738{uuid.uuid4().int % 10**7:07d}"))
        conn.execute(
            "INSERT INTO provider_profile (provider_id, display_name, categories, sectors, hourly_rate_mdl, experience_years, "
            "verification_state, verified_until) VALUES (%s, 'Ana M.', '{babysitter}', '{botanica}', 120, 3, 'approved', current_date + 300)",
            (p,),
        )
        provs.append(p)
    return provs, bens, client


def group(conn: psycopg.Connection, client: uuid.UUID, beneficiary: uuid.UUID, providers: list[uuid.UUID], day: int) -> list[uuid.UUID]:
    starts = datetime.now(TZ).replace(hour=12, minute=0, second=0, microsecond=0) + timedelta(days=day)
    g = returning(conn.execute(
        "INSERT INTO request_group (client_id, beneficiary_id, during, sector, street) "
        "VALUES (%s, %s, %s, 'botanica', 'str. Dacia 23') RETURNING group_id",
        (client, beneficiary, Range(starts, starts + timedelta(hours=4), "[)")),
    ))
    return [
        returning(conn.execute(
            "INSERT INTO session_request (group_id, provider_id, deadline_at) VALUES (%s, %s, now() + interval '1 hour') "
            "RETURNING request_id", (g, p),
        ))
        for p in providers
    ]


def race(attempts: list[tuple[uuid.UUID, uuid.UUID]], mode: str) -> tuple[list[str], float]:
    barrier = threading.Barrier(len(attempts))
    results: list[str] = [""] * len(attempts)
    started = time.perf_counter()

    def run(i: int, request_id: uuid.UUID, provider_id: uuid.UUID) -> None:
        with psycopg.connect(URL) as conn:
            barrier.wait()
            results[i] = accept(conn, request_id, provider_id, mode)

    threads = [threading.Thread(target=run, args=(i, r, p)) for i, (r, p) in enumerate(attempts)]
    for t in threads:
        t.start()
    for t in threads:
        t.join()
    return results, time.perf_counter() - started


def scenario(name: str, mode: str, build) -> None:
    outcomes: Counter[str] = Counter()
    winners: Counter[int] = Counter()
    durations = []
    for n in range(ROUNDS):
        with psycopg.connect(URL, autocommit=True) as conn:
            attempts = build(conn, n)
        results, seconds = race(attempts, mode)
        outcomes.update(results)
        winners[results.count("200 accepted")] += 1
        durations.append(seconds)
    durations.sort()
    print(f"{name:<44} locks={mode:<12} rounds={ROUNDS}  winners per round={dict(winners)}  "
          f"p95 round={durations[int(ROUNDS * 0.95)] * 1000:.0f} ms  outcomes={dict(outcomes)}", flush=True)


def same_group(conn: psycopg.Connection, n: int) -> list[tuple[uuid.UUID, uuid.UUID]]:
    """Ana, Ion and Maria accept the three requests of one group at the same moment."""
    provs, (ben,), client = fixture(conn, providers=3, beneficiaries=1)
    return list(zip(group(conn, client, ben, provs, day=1 + n % 20), provs))


def same_provider(conn: psycopg.Connection, _n: int) -> list[tuple[uuid.UUID, uuid.UUID]]:
    """One Provider accepts two overlapping requests from two Beneficiaries; each group also went to a second Provider."""
    (ana, ion), (b1, b2), client = fixture(conn, providers=2, beneficiaries=2)
    r1 = group(conn, client, b1, [ana, ion], day=1)
    r2 = group(conn, client, b2, [ana, ion], day=1)
    return [(r1[0], ana), (r2[0], ana), (r2[1], ion)]


if __name__ == "__main__":
    for mode in MODES:
        scenario("S1: 3 Providers, same group", mode, same_group)
        scenario("S2: Ana in 2 groups + Ion in the 2nd group", mode, same_provider)
    with psycopg.connect(URL) as conn:
        checks = conn.execute(
            "SELECT (SELECT count(*) FROM (SELECT group_id FROM session_request WHERE state = 'accepted' "
            "GROUP BY 1 HAVING count(*) > 1) x), "
            "(SELECT count(*) FROM session a JOIN session b ON a.session_id < b.session_id AND a.during && b.during "
            "AND (a.provider_id = b.provider_id OR a.beneficiary_id = b.beneficiary_id))"
        ).fetchone()
    print(f"groups with > 1 acceptance: {checks[0] if checks else '?'}; overlapping sessions: {checks[1] if checks else '?'}")
