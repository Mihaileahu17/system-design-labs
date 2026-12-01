"""Personal Investment Dashboard API contract (Lab 5).

Layers:  api/ (HTTP contract)  ->  services/ (business operations)  ->  schemas/ (JSON messages)
         core/ holds configuration, authentication and error handling.

Every service method is a CONTRACT STUB: it raises NotImplementedError, served as
501 not_implemented. Routes, models, validation, errors, auth and examples are real
and are the source of the generated OpenAPI document.
"""

from fastapi import FastAPI

from .api.openapi import install_openapi
from .api.v1 import router as v1_router
from .core.config import API_DESCRIPTION, API_TITLE, API_VERSION, SERVERS
from .core.errors import install_error_handlers


def create_app() -> FastAPI:
    app = FastAPI(
        title=API_TITLE,
        version=API_VERSION,
        description=API_DESCRIPTION,
        servers=SERVERS,
    )
    install_error_handlers(app)
    app.include_router(v1_router)
    install_openapi(app)
    return app


app = create_app()
