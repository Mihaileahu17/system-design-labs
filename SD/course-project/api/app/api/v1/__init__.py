"""Version 1 of the API. Authentication is per route: /auth is public, everything else requires a token and a role."""

from fastapi import APIRouter

from ...core.config import API_PREFIX
from . import admin, auth, me, provider_profile, providers, requests, sessions

router = APIRouter(prefix=API_PREFIX)
for module in (auth, me, providers, provider_profile, requests, sessions, admin):
    router.include_router(module.router)
