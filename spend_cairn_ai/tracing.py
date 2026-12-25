"""Keeps LangSmith tracing off (design 8.5)."""

import os

import langsmith

# Settings of LangChain's removed first tracer. If one is set while tracing is
# off, langchain-core raises an error on every run.
_OLD_TRACING_VARIABLES = ("LANGCHAIN_TRACING", "LANGCHAIN_HANDLER")


def turn_off_tracing() -> None:
    """Turn LangSmith tracing off for the whole process.

    A setting made in code wins over the `LANGSMITH_*` and `LANGCHAIN_*`
    tracing variables, so settings on a developer's PC cannot turn tracing on.
    It also removes the two old tracing variables from this process. It covers
    tracing only, not other settings such as `LANGSMITH_GATEWAY`, which sends
    Claude calls through LangSmith.

    Args:
        None.

    Returns:
        Nothing.

    Raises:
        Nothing.
    """
    for name in _OLD_TRACING_VARIABLES:
        os.environ.pop(name, None)
    langsmith.configure(enabled=False)
