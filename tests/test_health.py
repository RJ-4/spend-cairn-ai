"""Tests for the health endpoint and the pages that are switched off."""

import pytest
from fastapi.testclient import TestClient

from spend_cairn_ai.main import app


def test_health_returns_up() -> None:
    """Check the answer that the backend and the server rely on.

    Args:
        None.

    Returns:
        Nothing.

    Raises:
        AssertionError: If the status or the body differs.
    """
    response = TestClient(app).get("/health")

    assert response.status_code == 200
    assert response.json() == {"status": "UP"}


@pytest.mark.parametrize("path", ["/docs", "/redoc", "/openapi.json"])
def test_docs_pages_are_off(path: str) -> None:
    """Check that the service does not describe itself to callers.

    Args:
        path: A page that FastAPI serves unless told not to.

    Returns:
        Nothing.

    Raises:
        AssertionError: If the page exists.
    """
    assert TestClient(app).get(path).status_code == 404
