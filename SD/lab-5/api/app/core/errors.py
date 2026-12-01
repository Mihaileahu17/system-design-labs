"""Runtime error handling: one JSON structure for every error, {"error": {"code": ..., "message": ...}}."""

import re

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse


class ApiError(Exception):
    def __init__(
        self,
        status: int,
        code: str,
        message: str,
        headers: dict[str, str] | None = None,
    ):
        self.status, self.code, self.message, self.headers = (
            status,
            code,
            message,
            headers,
        )


def _snake(name: str) -> str:
    return re.sub(r"(?<!^)(?=[A-Z])", "_", name).lower()


def _code_for(error: dict) -> str:
    """Map a validation error to a stable code, e.g. ('query', 'limit') -> invalid_limit."""
    if error.get("type") == "extra_forbidden":
        return "unknown_field"
    if error.get("type") in ("json_invalid", "model_attributes_type"):
        return "invalid_json"
    names = [
        part
        for part in error.get("loc", ())
        if isinstance(part, str) and part not in ("body", "query", "path")
    ]
    return f"invalid_{_snake(names[-1])}" if names else "invalid_request"


def install_error_handlers(app: FastAPI) -> None:
    @app.exception_handler(ApiError)
    async def api_error(_: Request, exc: ApiError):
        return JSONResponse(
            status_code=exc.status,
            content={"error": {"code": exc.code, "message": exc.message}},
            headers=exc.headers,
        )

    @app.exception_handler(RequestValidationError)
    async def validation_error(_: Request, exc: RequestValidationError):
        # The contract uses 400 (not FastAPI's default 422) for invalid input.
        first = exc.errors()[0]
        code = _code_for(first)
        field = ".".join(str(p) for p in first.get("loc", ()))
        message = (
            "Request body is not valid JSON"
            if code == "invalid_json"
            else f"{field}: {first.get('msg')}"
        )
        return JSONResponse(
            status_code=400, content={"error": {"code": code, "message": message}}
        )

    @app.exception_handler(NotImplementedError)
    async def not_implemented(_: Request, exc: NotImplementedError):
        # Lab 5 delivers the contract only. Every handler body is a stub.
        return JSONResponse(
            status_code=501,
            content={
                "error": {
                    "code": "not_implemented",
                    "message": str(exc) or "Contract stub, not implemented in Lab 5",
                }
            },
        )
