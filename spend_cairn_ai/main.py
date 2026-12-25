"""The web app of the AI service. Uvicorn runs `spend_cairn_ai.main:app`."""

# Not used yet. They are loaded at startup so that the memory figure includes
# them (plan step 0.2). tests/test_startup.py fails if one is removed.
import langchain_anthropic  # noqa: F401
import langgraph.graph  # noqa: F401
from fastapi import FastAPI

from spend_cairn_ai.tracing import turn_off_tracing

turn_off_tracing()

# No OpenAPI schema, so no /docs or /redoc either. Only the backend calls this
# service, and the docs pages load scripts from a public website.
app = FastAPI(title="SpendCairn AI service", openapi_url=None)


@app.get("/health")
async def health() -> dict[str, str]:
    """Say that the service is running.

    It calls nothing outside the process, so it costs nothing and needs no key.

    Args:
        None.

    Returns:
        `{"status": "UP"}`.

    Raises:
        Nothing.
    """
    return {"status": "UP"}
