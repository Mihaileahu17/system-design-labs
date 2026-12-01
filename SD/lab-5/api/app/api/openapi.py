"""OpenAPI post-processing: the document must match the contract, not FastAPI's defaults."""

from fastapi import FastAPI
from fastapi.openapi.utils import get_openapi


def install_openapi(app: FastAPI) -> None:
    def custom_openapi() -> dict:
        if app.openapi_schema:
            return app.openapi_schema
        schema = get_openapi(
            title=app.title,
            version=app.version,
            description=app.description,
            routes=app.routes,
            servers=app.servers,
        )
        schema["security"] = [{"bearerAuth": []}]
        _restore_examples(app, schema)
        _drop_default_422(schema)
        app.openapi_schema = schema
        return schema

    app.openapi = custom_openapi


def _restore_examples(app: FastAPI, schema: dict) -> None:
    """get_openapi() drops every null value, including nulls inside examples
    (nextCursor: null, price: null). Restore the examples exactly as declared."""
    for route in app.routes:
        for method in getattr(route, "methods", None) or ():
            operation = (
                schema["paths"]
                .get(getattr(route, "path_format", ""), {})
                .get(method.lower())
            )
            for code, declared in (getattr(route, "responses", None) or {}).items():
                media = declared.get("content", {}).get("application/json", {})
                if operation and "examples" in media:
                    operation["responses"][str(code)]["content"]["application/json"][
                        "examples"
                    ] = media["examples"]


def _drop_default_422(schema: dict) -> None:
    """The contract answers invalid input with 400; 422 is kept only for product-rule errors."""
    for path in schema["paths"].values():
        for operation in path.values():
            responses = operation["responses"]
            if "422" in responses and "stock_not_supported" not in str(
                responses["422"]
            ):
                del responses["422"]
    for name in ("HTTPValidationError", "ValidationError"):
        schema["components"]["schemas"].pop(name, None)
