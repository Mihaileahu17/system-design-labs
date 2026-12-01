"""Version 1 of the client API. Every operation requires an authenticated User."""

from fastapi import APIRouter, Depends

from ...core.config import API_PREFIX
from ...core.security import current_subject
from . import market, watchlists

router = APIRouter(prefix=API_PREFIX, dependencies=[Depends(current_subject)])
router.include_router(market.router)
router.include_router(watchlists.router)
