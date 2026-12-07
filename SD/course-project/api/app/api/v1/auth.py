"""Sign-in with phone + SMS code. Public routes: no token yet."""

from typing import Annotated

from fastapi import APIRouter, Depends, status

from ...schemas.accounts import CodeRequest, CodeSent, RefreshRequest, TokenRequest, Tokens
from ...services.accounts import IdentityService
from ..responses import errors

router = APIRouter(prefix="/auth", tags=["Auth"])
Identity = Annotated[IdentityService, Depends()]
PUBLIC = {"security": []}


@router.post(
    "/code", operation_id="sendSignInCode", status_code=status.HTTP_202_ACCEPTED, response_model=CodeSent, openapi_extra=PUBLIC,
    summary="Send a 6-digit sign-in code by SMS",
    description="At most 3 codes per hour per phone. The answer is the same whether or not an account exists.",
    responses=errors(400, 429, 503, overrides={
        400: ("Invalid phone", "invalid_phone", "phone must be a Moldovan number in E.164, e.g. +37369123456"),
        503: ("The SMS provider did not accept the message", "sms_unavailable", "The code cannot be sent now, retry"),
    }),
)
def send_sign_in_code(body: CodeRequest, identity: Identity) -> CodeSent:
    return identity.send_code(body.phone)


@router.post(
    "/token", operation_id="createTokens", response_model=Tokens, openapi_extra=PUBLIC,
    summary="Exchange the SMS code for tokens; creates the account for a new phone",
    responses=errors(400, 422, 429, overrides={
        422: ("Wrong or expired code, or a role is missing for a new phone", "invalid_code", "The code is wrong or expired"),
    }),
)
def create_tokens(body: TokenRequest, identity: Identity) -> Tokens:
    return identity.exchange_code(body.phone, body.code, body.role)


@router.post(
    "/refresh", operation_id="refreshTokens", response_model=Tokens, openapi_extra=PUBLIC,
    summary="New access token from a refresh token (rotates the refresh token)",
    responses=errors(400, 401, overrides={401: ("Refresh token unknown, expired, revoked or account suspended", "refresh_rejected", "Sign in again")}),
)
def refresh_tokens(body: RefreshRequest, identity: Identity) -> Tokens:
    return identity.refresh(body.refresh_token)
