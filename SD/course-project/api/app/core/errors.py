"""Runtime error handling: one JSON structure for every error, {"error": {"code": ..., "message": ...}}."""

import re

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse


class ApiError(Exception):
    def __init__(self, status: int, code: str, message: str, headers: dict[str, str] | None = None):
        self.status, self.code, self.message, self.headers = status, code, message, headers


def _snake(name: str) -> str:
    """camelCase or Header-Name -> snake_case: startsAt -> starts_at, Idempotency-Key -> idempotency_key."""
    return re.sub(r"(?<=[a-z0-9])(?=[A-Z])", "_", name).replace("-", "_").lower()


def _code_for(error: dict) -> str:
    """Map a validation error to a stable code, e.g. ('query', 'limit') -> invalid_limit."""
    if error.get("type") == "extra_forbidden":
        return "unknown_field"
    if error.get("type") in ("json_invalid", "model_attributes_type"):
        return "invalid_json"
    loc = error.get("loc", ())
    if error.get("type") == "missing" and len(loc) >= 2 and loc[0] == "header":
        return f"{_snake(str(loc[1]))}_required"
    names = [p for p in loc if isinstance(p, str) and p not in ("body", "query", "path", "header")]
    return f"invalid_{_snake(names[-1])}" if names else "invalid_request"


def install_error_handlers(app: FastAPI) -> None:
    @app.exception_handler(ApiError)
    async def api_error(_: Request, exc: ApiError):
        return JSONResponse(status_code=exc.status, content={"error": {"code": exc.code, "message": exc.message}}, headers=exc.headers)

    @app.exception_handler(RequestValidationError)
    async def validation_error(_: Request, exc: RequestValidationError):
        # The contract uses 400 (not FastAPI's default 422) for invalid input; 422 means a product rule.
        first = exc.errors()[0]
        code = _code_for(first)
        field = ".".join(str(p) for p in first.get("loc", ()))
        message = "Request body is not valid JSON" if code == "invalid_json" else f"{field}: {first.get('msg')}"
        return JSONResponse(status_code=400, content={"error": {"code": code, "message": message}})

    @app.exception_handler(NotImplementedError)
    async def not_implemented(_: Request, exc: NotImplementedError):
        return JSONResponse(status_code=501, content={"error": {"code": "not_implemented", "message": str(exc) or "Contract stub"}})
