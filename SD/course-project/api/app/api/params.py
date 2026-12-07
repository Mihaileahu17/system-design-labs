"""Path, query and header parameters shared by several routes."""

from typing import Annotated
from uuid import UUID

from fastapi import Header, Path, Query

IdempotencyKey = Annotated[
    UUID,
    Header(alias="Idempotency-Key", description=(
            "UUID chosen by the app per user action; repeating it returns the first result (FR-25). "
            "The same key with a different request: 422 idempotency_key_reused"
        ),),
]
RequestIdPath = Annotated[UUID, Path(alias="requestId")]
SessionIdPath = Annotated[UUID, Path(alias="sessionId")]
ProviderIdPath = Annotated[UUID, Path(alias="providerId")]
Limit = Annotated[int, Query(ge=1, le=50)]
Cursor = Annotated[str | None, Query(max_length=200, description="nextCursor from the previous page")]
