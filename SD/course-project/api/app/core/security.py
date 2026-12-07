"""Authentication and roles. The acting account comes from the token, never from the request body."""

from dataclasses import dataclass
from typing import Annotated
from uuid import UUID

from fastapi import Depends
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer

from ..schemas.enums import Role
from .errors import ApiError

bearer = HTTPBearer(auto_error=False, scheme_name="bearerAuth", description="Access token from POST /v1/auth/token")


@dataclass(frozen=True)
class Principal:
    account_id: UUID
    role: Role


# STUB (section 5): fixed test identities instead of signature and expiry checks.
# A real implementation verifies the signed token, rejects a suspended account and reads `sub` and `role`.
_STUB_TOKENS = {
    "client-token": Principal(UUID("0c7f2a10-5b1e-4f7a-9d3c-1a2b3c4d5e01"), Role.client),
    "provider-token": Principal(UUID("0c7f2a10-5b1e-4f7a-9d3c-1a2b3c4d5e02"), Role.provider),
    "admin-token": Principal(UUID("0c7f2a10-5b1e-4f7a-9d3c-1a2b3c4d5e03"), Role.admin),
}


def current_principal(credentials: Annotated[HTTPAuthorizationCredentials | None, Depends(bearer)]) -> Principal:
    if credentials is None or credentials.credentials not in _STUB_TOKENS:
        raise ApiError(401, "authentication_required", "Sign in to continue")
    return _STUB_TOKENS[credentials.credentials]


CurrentPrincipal = Annotated[Principal, Depends(current_principal)]


def require_role(*roles: Role):
    def dependency(principal: CurrentPrincipal) -> Principal:
        if principal.role not in roles:
            raise ApiError(403, "role_not_allowed", f"This operation is for: {', '.join(r.value for r in roles)}")
        return principal

    return dependency


ClientPrincipal = Annotated[Principal, Depends(require_role(Role.client))]
ProviderPrincipal = Annotated[Principal, Depends(require_role(Role.provider))]
AdminPrincipal = Annotated[Principal, Depends(require_role(Role.admin))]
ParticipantPrincipal = Annotated[Principal, Depends(require_role(Role.client, Role.provider))]
