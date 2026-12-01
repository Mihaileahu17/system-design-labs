"""Generate openapi.json and openapi.yaml from the FastAPI source.

Run from this folder:  uv run python generate_openapi.py
"""

import json
from pathlib import Path

import yaml

from app.main import app

here = Path(__file__).parent
schema = app.openapi()
(here / "openapi.json").write_text(
    json.dumps(schema, indent=2, ensure_ascii=False) + "\n"
)
(here / "openapi.yaml").write_text(
    yaml.safe_dump(schema, sort_keys=False, allow_unicode=True, width=120)
)
print(
    f"OpenAPI {schema['openapi']}: {len(schema['paths'])} paths, "
    f"{sum(len(v) for v in schema['paths'].values())} operations -> openapi.json, openapi.yaml"
)
