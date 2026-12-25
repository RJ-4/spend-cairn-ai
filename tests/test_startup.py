"""Tests for what the service loads at startup (plan step 0.2)."""

from collections.abc import Callable

import pytest


@pytest.mark.parametrize("module", ["langgraph.graph", "langchain_anthropic"])
def test_app_loads_library(run_python: Callable[..., str], module: str) -> None:
    """Check that starting the app loads the library, with no key set.

    Without this, the recorded memory figure could silently leave a library out.

    Args:
        run_python: Runs code in a new process.
        module: The module that must be loaded.

    Returns:
        Nothing.

    Raises:
        AssertionError: If the app does not start or does not load the module.
        subprocess.TimeoutExpired: If the new process takes over 60 seconds.
    """
    output = run_python(
        f"import sys, spend_cairn_ai.main; print({module!r} in sys.modules)"
    )

    assert output == "True"
