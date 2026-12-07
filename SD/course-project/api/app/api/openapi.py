"""OpenAPI post-processing: the document must match the contract, not FastAPI's defaults."""

from fastapi import FastAPI
from fastapi.openapi.utils import get_openapi

from .responses import IDEMPOTENCY_KEY_REUSED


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
        _document_idempotency_key_reuse(schema)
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
    """The contract answers invalid input with 400; 422 is kept only for declared product-rule errors."""
    for path in schema["paths"].values():
        for operation in path.values():
            responses = operation["responses"]
            if "422" in responses and "HTTPValidationError" in str(responses["422"]):
                del responses["422"]
    for name in ("HTTPValidationError", "ValidationError"):
        schema["components"]["schemas"].pop(name, None)


def _document_idempotency_key_reuse(schema: dict) -> None:
    """Every operation with an Idempotency-Key header gets the reuse error next to its own 422 examples."""
    description, code, message = IDEMPOTENCY_KEY_REUSED
    reused = {"summary": description, "value": {"error": {"code": code, "message": message}}}
    for path in schema["paths"].values():
        for operation in path.values():
            headers = [p for p in operation.get("parameters", []) if p["in"] == "header"]
            if not any(p["name"] == "Idempotency-Key" for p in headers):
                continue
            responses = operation["responses"]
            if "422" not in responses:
                responses["422"] = {
                    "description": description,
                    "content": {"application/json": {"schema": {"$ref": "#/components/schemas/Error"}, "examples": {}}},
                }
            else:
                responses["422"]["description"] += f"; or {code}"
            media = responses["422"]["content"]["application/json"]
            examples = media.setdefault("examples", {})
            if "example" in media:
                rule = media.pop("example")
                examples[rule["error"]["code"]] = {"summary": "Product rule", "value": rule}
            examples[code] = reused
