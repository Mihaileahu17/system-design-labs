from enum import StrEnum

from sqlalchemy import CheckConstraint, Enum, MetaData
from sqlalchemy.orm import DeclarativeBase

# Fixed constraint names, so migrations generated from the models are stable.
NAMING_CONVENTION = {
    "ix": "ix_%(column_0_label)s",
    "uq": "uq_%(table_name)s_%(column_0_name)s",
    "ck": "ck_%(table_name)s_%(constraint_name)s",
    "fk": "fk_%(table_name)s_%(column_0_name)s_%(referred_table_name)s",
    "pk": "pk_%(table_name)s",
}


class Base(DeclarativeBase):
    metadata = MetaData(naming_convention=NAMING_CONVENTION)


def enum_text(enum: type[StrEnum], name: str) -> Enum:
    """Stored as text with a CHECK constraint: adding a value is a constraint change, not an ALTER TYPE."""
    return Enum(
        enum,
        name=name,
        native_enum=False,
        create_constraint=True,
        length=32,
        values_callable=lambda e: [m.value for m in e],
    )


def array_of(column: str, enum: type[StrEnum], min_items: int = 0) -> CheckConstraint:
    allowed = ",".join(f"'{m.value}'" for m in enum)
    rule = f"{column} <@ ARRAY[{allowed}]::text[]"
    if min_items:
        rule += f" AND cardinality({column}) >= {min_items}"
    return CheckConstraint(rule, name=f"{column}_allowed")
