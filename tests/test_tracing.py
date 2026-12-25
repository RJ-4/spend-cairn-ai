"""Tests that no traces reach LangSmith, using a fake one on this PC."""

import threading
from collections.abc import Callable, Iterator
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

import pytest

# A graph with one step that does nothing, then a wait for any pending traces.
_RUN_A_GRAPH = """
from langchain_core.tracers.langchain import wait_for_all_tracers
from langgraph.graph import END, START, StateGraph

graph = StateGraph(dict)
graph.add_node("step", lambda state: state)
graph.add_edge(START, "step")
graph.add_edge("step", END)
graph.compile().invoke({"text": "made-up"})
wait_for_all_tracers()
"""


class _FakeLangSmith(ThreadingHTTPServer):
    """A local server that stands in for LangSmith and records each request."""

    def __init__(self) -> None:
        """Start listening on a free port of this PC.

        Args:
            None.

        Returns:
            Nothing.

        Raises:
            OSError: If no port can be opened.
        """
        super().__init__(("127.0.0.1", 0), _RecordingHandler)
        self.requests: list[str] = []


class _RecordingHandler(BaseHTTPRequestHandler):
    """Records a request and answers it with an empty JSON object."""

    def _record(self) -> None:
        """Note the method and path, then reply with success.

        Args:
            None.

        Returns:
            Nothing.

        Raises:
            OSError: If the connection breaks.
        """
        self.rfile.read(int(self.headers.get("Content-Length", 0)))
        self.server.requests.append(f"{self.command} {self.path}")
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", "2")
        self.end_headers()
        self.wfile.write(b"{}")

    do_GET = do_POST = do_PATCH = _record

    def log_message(self, format: str, *args: object) -> None:
        """Keep the test output free of one line per request.

        Args:
            format: The message format, which is ignored.
            *args: The values for the format, which are ignored.

        Returns:
            Nothing.

        Raises:
            Nothing.
        """


@pytest.fixture
def fake_langsmith() -> Iterator[_FakeLangSmith]:
    """Run a fake LangSmith for one test.

    Args:
        None.

    Yields:
        The running server. It is stopped after the test.

    Raises:
        OSError: If no port can be opened.
    """
    server = _FakeLangSmith()
    thread = threading.Thread(target=server.serve_forever)
    thread.start()
    yield server
    server.shutdown()
    thread.join()
    server.server_close()


def _settings(server: _FakeLangSmith, switch: str) -> dict[str, str]:
    """Build environment variables that ask for tracing to the fake server.

    Args:
        server: The fake LangSmith.
        switch: The name of the variable that turns tracing on.

    Returns:
        The variables. The key is made up.

    Raises:
        Nothing.
    """
    url = f"http://127.0.0.1:{server.server_port}"
    return {
        switch: "true",
        "LANGSMITH_ENDPOINT": url,
        "LANGSMITH_API_KEY": "made-up-key",
    }


def test_fake_langsmith_receives_traces(
    run_python: Callable[..., str], fake_langsmith: _FakeLangSmith
) -> None:
    """Check the check: without the app, the same graph run is traced.

    If this fails, the test below proves nothing.

    Args:
        run_python: Runs code in a new process.
        fake_langsmith: The fake server.

    Returns:
        Nothing.

    Raises:
        AssertionError: If the fake server receives no run.
        subprocess.TimeoutExpired: If the new process takes over 60 seconds.
    """
    run_python(_RUN_A_GRAPH, _settings(fake_langsmith, "LANGSMITH_TRACING"))

    assert any(line.startswith("POST /runs") for line in fake_langsmith.requests)


@pytest.mark.parametrize(
    "switch",
    [
        "LANGSMITH_TRACING",
        "LANGSMITH_TRACING_V2",
        "LANGCHAIN_TRACING_V2",
        "LANGCHAIN_TRACING",
        "LANGCHAIN_HANDLER",
    ],
)
def test_priv_7_app_sends_no_traces_to_langsmith(
    run_python: Callable[..., str], fake_langsmith: _FakeLangSmith, switch: str
) -> None:
    """Check that the PC's settings cannot turn tracing on in the service.

    This covers only the "off by default" part of PRIV-7. The full proof, about
    what is sent for real users, comes in R3.

    Args:
        run_python: Runs code in a new process.
        fake_langsmith: The fake server.
        switch: A variable that would turn tracing on, or an old one that
            would make a graph run fail.

    Returns:
        Nothing.

    Raises:
        AssertionError: If the graph run fails or anything is sent.
        subprocess.TimeoutExpired: If the new process takes over 60 seconds.
    """
    run_python(
        "import spend_cairn_ai.main\n" + _RUN_A_GRAPH,
        _settings(fake_langsmith, switch),
    )

    assert fake_langsmith.requests == []
