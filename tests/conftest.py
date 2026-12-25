"""Shared test helpers."""

import os
import subprocess
import sys
from collections.abc import Callable, Mapping
from pathlib import Path

import pytest

_ROOT = Path(__file__).resolve().parent.parent

# Settings on the developer's PC that must not change a test's result.
_REMOVED_PREFIXES = ("ANTHROPIC_", "LANGCHAIN_", "LANGSMITH_")


@pytest.fixture
def run_python() -> Callable[..., str]:
    """Give a function that runs Python code in a new process.

    A new process has imported nothing yet, so a test can see what the app
    itself loads and sets. The process gets no Claude or LangSmith settings
    from this PC, only the ones the test passes.

    Args:
        None.

    Returns:
        A function that takes the code and, optionally, extra environment
        variables, and returns what the code printed.

    Raises:
        Nothing.
    """

    def run(code: str, env: Mapping[str, str] | None = None) -> str:
        """Run the code and return its output.

        Args:
            code: The Python source to run, from the repository folder.
            env: Environment variables to add.

        Returns:
            The standard output without surrounding space.

        Raises:
            AssertionError: If the process ends with an error.
            subprocess.TimeoutExpired: If it takes more than 60 seconds.
        """
        clean = {
            name: value
            for name, value in os.environ.items()
            if not name.upper().startswith(_REMOVED_PREFIXES)
        }
        # A proxy must not catch calls to a fake server on this PC.
        clean["NO_PROXY"] = "127.0.0.1,localhost"
        clean.update(env or {})
        done = subprocess.run(
            [sys.executable, "-c", code],
            cwd=_ROOT,
            env=clean,
            capture_output=True,
            text=True,
            timeout=60,
        )
        assert done.returncode == 0, done.stderr
        return done.stdout.strip()

    return run
