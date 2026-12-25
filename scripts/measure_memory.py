"""Measures the memory of the service at rest (plan step 0.2).

Run it from the repository folder: `uv run python scripts/measure_memory.py`.
Each run starts a new server, calls /health, waits, reads the memory of the
process that listens on the port, and stops the server.
"""

import argparse
import platform
import socket
import statistics
import subprocess
import sys
import time
import urllib.request
from pathlib import Path

import psutil

_ROOT = Path(__file__).resolve().parent.parent
_MIB = 1024 * 1024
_START_TIMEOUT_SECONDS = 60

# Calls to this PC must not go through a proxy.
_HTTP = urllib.request.build_opener(urllib.request.ProxyHandler({}))


def check_port_is_free(port: int) -> None:
    """Stop early if something already listens, so another program is not measured.

    Args:
        port: The port on 127.0.0.1.

    Returns:
        Nothing.

    Raises:
        SystemExit: If the port is in use.
        OSError: If no socket can be opened.
    """
    with socket.socket() as probe:
        probe.settimeout(1)
        if probe.connect_ex(("127.0.0.1", port)) == 0:
            raise SystemExit(f"Port {port} is in use. Stop that program first.")


def wait_for_health(port: int, server: subprocess.Popen) -> None:
    """Call /health until it answers.

    Args:
        port: The port of the server.
        server: The process that was started, to notice if it ends early.

    Returns:
        Nothing.

    Raises:
        RuntimeError: If the server ends or does not answer in time.
        http.client.HTTPException: If the answer is not valid HTTP.
    """
    deadline = time.monotonic() + _START_TIMEOUT_SECONDS
    while time.monotonic() < deadline:
        if server.poll() is not None:
            raise RuntimeError(f"The server ended with code {server.returncode}.")
        try:
            with _HTTP.open(f"http://127.0.0.1:{port}/health", timeout=2):
                return
        except OSError:
            time.sleep(0.2)
    raise RuntimeError("The server did not answer /health in time.")


def find_listener(started: psutil.Process, port: int) -> psutil.Process:
    """Find the process that serves the port, among the started one and its children.

    On Windows the `python.exe` of a virtual environment only starts the real
    interpreter as a child, so the process that was started is the wrong one.

    Args:
        started: The process that the script started.
        port: The port of the server.

    Returns:
        The process that listens on the port.

    Raises:
        RuntimeError: If none of them listens on it.
        psutil.Error: If a process has ended or may not be read.
    """
    for process in [started, *started.children(recursive=True)]:
        for connection in process.net_connections(kind="tcp"):
            if connection.status == psutil.CONN_LISTEN and connection.laddr.port == port:
                return process
    raise RuntimeError(f"No started process listens on port {port}.")


def stop(started: psutil.Process) -> None:
    """Stop the started process and its children, and no other process.

    Args:
        started: The process that the script started.

    Returns:
        Nothing.

    Raises:
        psutil.AccessDenied: If one of them may not be read or stopped.
    """
    try:
        processes = [*started.children(recursive=True), started]
    except psutil.NoSuchProcess:
        return
    for process in processes:
        try:
            process.terminate()
        except psutil.NoSuchProcess:
            pass
    psutil.wait_procs(processes, timeout=10)


def measure_once(port: int, rest_seconds: float) -> dict[str, float]:
    """Start the server, call it, let it rest, read its memory and stop it.

    Args:
        port: The port to use on 127.0.0.1.
        rest_seconds: How long to wait after the health call.

    Returns:
        Memory in MiB by name. `rss` is what is in RAM (the working set on
        Windows) and `uss` is the part that no other process shares. Windows
        also gives `private`, the memory reserved for this process alone.

    Raises:
        SystemExit: If the port is in use.
        RuntimeError: If the server does not start.
        OSError: If no socket or process can be opened.
        http.client.HTTPException: If the health answer is not valid HTTP.
        psutil.Error: If a process cannot be read or stopped.
    """
    check_port_is_free(port)
    server = subprocess.Popen(
        [sys.executable, "-m", "uvicorn", "spend_cairn_ai.main:app",
         "--host", "127.0.0.1", "--port", str(port), "--workers", "1",
         "--log-level", "warning"],
        cwd=_ROOT,
    )
    started = psutil.Process(server.pid)
    try:
        wait_for_health(port, server)
        time.sleep(rest_seconds)
        listener = find_listener(started, port)
        info = listener.memory_full_info()
        figures = {"rss": info.rss / _MIB, "uss": info.uss / _MIB}
        if hasattr(info, "private"):
            figures["private"] = info.private / _MIB
        if listener.pid != started.pid:
            figures["launcher_rss"] = started.memory_info().rss / _MIB
        return figures
    finally:
        stop(started)


def main() -> None:
    """Measure several times and print each result and the median and highest.

    Args:
        None. The options come from the command line.

    Returns:
        Nothing.

    Raises:
        SystemExit: If an option is wrong or the port is in use.
        RuntimeError: If the server does not start.
        OSError: If no socket or process can be opened.
        http.client.HTTPException: If the health answer is not valid HTTP.
        psutil.Error: If a process cannot be read or stopped.
    """
    parser = argparse.ArgumentParser(description="Measure memory at rest.")
    parser.add_argument("--runs", type=int, default=5)
    parser.add_argument("--rest-seconds", type=float, default=10)
    parser.add_argument("--port", type=int, default=8000)
    options = parser.parse_args()
    if options.runs < 1 or options.rest_seconds < 0 or not 0 < options.port < 65536:
        parser.error("--runs must be 1 or more, --rest-seconds 0 or more, --port 1-65535.")

    print(f"{platform.system()} {platform.release()} {platform.machine()}, "
          f"Python {platform.python_version()}")
    results = []
    for run in range(1, options.runs + 1):
        figures = measure_once(options.port, options.rest_seconds)
        results.append(figures)
        line = ", ".join(f"{name} {value:.1f}" for name, value in figures.items())
        print(f"run {run}: {line} MiB")
    for label, pick in (("median", statistics.median), ("highest", max)):
        line = ", ".join(
            f"{name} {pick(r[name] for r in results):.1f}" for name in results[0]
        )
        print(f"{label}: {line} MiB")


if __name__ == "__main__":
    main()
