"""Base models, shared patterns and the single error structure.

Stored fields are snake_case in the data model (SOLUTION.md, section 1).
Python attributes stay snake_case; the alias generator publishes camelCase.
"""

from pydantic import BaseModel, ConfigDict, Field
from pydantic.alias_generators import to_camel

# Decimal amounts travel as strings to avoid binary floating-point rounding.
DECIMAL_PATTERN = r"^-?\d+\.\d{2,4}$"
SYMBOL_PATTERN = r"^[A-Z]{1,5}(\.[A-Z]{1,2})?$"


class ApiModel(BaseModel):
    """Response model base: camelCase aliases."""

    model_config = ConfigDict(alias_generator=to_camel, populate_by_name=True)


class InputModel(ApiModel):
    """Request model base: unknown fields (e.g. ownerSubject, addedAt) are rejected with 400."""

    model_config = ConfigDict(
        alias_generator=to_camel, populate_by_name=True, extra="forbid"
    )


class ErrorBody(ApiModel):
    code: str = Field(
        description="Stable machine-readable code", examples=["invalid_symbol"]
    )
    message: str = Field(
        description="Human-readable explanation",
        examples=[
            "symbol must be 1-5 uppercase letters, optionally followed by .A-.ZZ"
        ],
    )


class Error(ApiModel):
    """The single error structure used by every operation."""

    error: ErrorBody
