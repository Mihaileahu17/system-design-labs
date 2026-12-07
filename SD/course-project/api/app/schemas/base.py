"""Base models, shared patterns and the single error structure.

Stored fields are snake_case in the data model (README, section 5.2); the API publishes camelCase.
"""

from pydantic import BaseModel, ConfigDict, Field
from pydantic.alias_generators import to_camel

PHONE_PATTERN = r"^\+373\d{8}$"  # Moldovan numbers in E.164
CODE_PATTERN = r"^\d{6}$"
TIME_PATTERN = r"^([01]\d|2[0-3]):[0-5]\d$"  # HH:MM, Chișinău local time


class ApiModel(BaseModel):
    """Response model base: camelCase aliases."""

    model_config = ConfigDict(alias_generator=to_camel, populate_by_name=True)


class InputModel(ApiModel):
    """Request model base: unknown fields (e.g. clientId, state, deadlineAt) are rejected with 400."""

    model_config = ConfigDict(alias_generator=to_camel, populate_by_name=True, extra="forbid")


class ErrorBody(ApiModel):
    code: str = Field(description="Stable machine-readable code", examples=["request_not_pending"])
    message: str = Field(description="Human-readable explanation", examples=["The client has already chosen another provider"])


class Error(ApiModel):
    """The single error structure used by every operation."""

    error: ErrorBody


class Page(ApiModel):
    next_cursor: str | None = Field(description="Opaque token for the next page with the same filters; null at the end", examples=[None])
