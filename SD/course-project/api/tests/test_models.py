"""Data model checks without a database: the rules of section 5.2 exist in the DDL, enum checks follow the API enums, the migration covers every table."""

import subprocess

import pytest
from sqlalchemy import CheckConstraint, Enum
from sqlalchemy.dialects import postgresql
from sqlalchemy.schema import CreateIndex, CreateTable

from app.db import Base
from app.schemas import enums

TABLES = Base.metadata.tables
dialect = postgresql.dialect()


def ddl(table: str) -> str:
    t = TABLES[table]
    parts = [str(CreateTable(t).compile(dialect=dialect))]
    parts += [str(CreateIndex(i).compile(dialect=dialect)) for i in t.indexes]
    return "\n".join(parts)


def test_seventeen_entities_in_eighteen_tables():
    assert len(TABLES) == 18  # WeeklySlot and BlockedDay are one entity in 5.2


@pytest.mark.parametrize(
    ("table", "fragment"),
    [
        ("session", "EXCLUDE USING gist (provider_id WITH =, during WITH &&) WHERE (state = 'scheduled')"),
        ("session", "EXCLUDE USING gist (beneficiary_id WITH =, during WITH &&) WHERE (state = 'scheduled')"),
        ("session", "UNIQUE (request_id)"),
        ("session_request", "CREATE UNIQUE INDEX uq_session_request_one_accepted ON session_request (group_id) WHERE state = 'accepted'"),
        ("session_request", "UNIQUE (group_id, provider_id)"),
        ("review", "UNIQUE (session_id)"),
        ("review", "CHECK (rating BETWEEN 1 AND 5)"),
        ("account", "UNIQUE (phone)"),
        ("idempotency_record", "PRIMARY KEY (account_id, key)"),
        ("provider_profile", "CHECK (verification_state <> 'approved' OR verified_until IS NOT NULL)"),
        ("provider_document", "CHECK (kind <> 'criminal_record' OR issued_on IS NOT NULL)"),
    ],
)
def test_rule_is_enforced_by_the_database(table, fragment):
    assert fragment in ddl(table)


def test_constraint_names_are_unique():
    names = [c.name for t in TABLES.values() for c in (*t.constraints, *t.indexes)]
    assert len(names) == len(set(names))


def test_enum_columns_store_the_api_values():
    for table in TABLES.values():
        for column in table.columns:
            if isinstance(column.type, Enum) and column.type.enum_class:
                enum_class = column.type.enum_class
                assert enum_class.__module__ == enums.__name__
                assert list(column.type.enums) == [m.value for m in enum_class], column


def test_array_columns_allow_only_the_api_values():
    checks = {c.name: str(c.sqltext) for c in TABLES["provider_profile"].constraints if isinstance(c, CheckConstraint)}
    for column, enum_class in [("categories", enums.Category), ("sectors", enums.Sector), ("subjects", enums.Subject)]:
        rule = checks[f"ck_provider_profile_{column}_allowed"]
        assert all(f"'{m.value}'" in rule for m in enum_class)


def test_migration_creates_every_table_and_both_exclusions():
    sql = subprocess.run(
        ["alembic", "upgrade", "head", "--sql"], capture_output=True, text=True, check=True
    ).stdout
    assert "CREATE EXTENSION IF NOT EXISTS btree_gist" in sql
    for name in TABLES:
        assert f"CREATE TABLE {name} (" in sql
    assert sql.count("EXCLUDE USING gist") == 2
