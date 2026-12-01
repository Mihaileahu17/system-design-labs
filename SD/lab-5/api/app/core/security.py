"""Authentication: the owner of private data is the token subject (`sub`), never client input."""

from typing import Annotated

from fastapi import Depends
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer

from .errors import ApiError

bearer = HTTPBearer(
    auto_error=False,
    scheme_name="bearerAuth",
    description="Signed session token from the Dashboard identity service",
)


def current_subject(
    credentials: Annotated[HTTPAuthorizationCredentials | None, Depends(bearer)],
) -> str:
    """Return the authenticated User's subject (`sub`). NOT IMPLEMENTED: signature/expiry check."""
    if credentials is None:
        raise ApiError(401, "authentication_required", "Sign in to continue")
    # STUB (Lab 5): a real implementation verifies the signature and expiry of
    # credentials.credentials and returns its `sub` claim, or raises 401.
    return "stub-subject"


Subject = Annotated[str, Depends(current_subject)]
