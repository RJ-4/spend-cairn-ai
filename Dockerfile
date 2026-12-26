# The AI service's server image. CI builds it on an ARM machine, the same processor type as
# the server. Each base image is fixed by its digest: change a tag and its digest together.

# The same uv version as in ci.yml.
FROM ghcr.io/astral-sh/uv:0.12.5@sha256:e85be844203885286c60ffad8a858d48afb6c5a5c237ca0e67f12e74b8f174b1 AS uv

# Installs the exact packages of uv.lock, without the development ones.
FROM python:3.13.18-slim-trixie@sha256:8ecf205d1da0963036b80808e1d91b2a92c6eb305ecf9e663b5b4934e33d0f1f AS build
COPY --from=uv /uv /bin/uv
WORKDIR /app
COPY pyproject.toml uv.lock ./
ENV UV_PYTHON_DOWNLOADS=0 UV_COMPILE_BYTECODE=1 UV_LINK_MODE=copy
RUN uv sync --locked --no-dev

# What runs on the server: Python, the packages and the service. uv stays behind.
FROM python:3.13.18-slim-trixie@sha256:8ecf205d1da0963036b80808e1d91b2a92c6eb305ecf9e663b5b4934e33d0f1f
# The service never installs anything, and the copies of libraries inside pip have known
# flaws, so pip is removed.
RUN python -m pip uninstall --yes pip
# An account without rights, so that a fault in the program cannot change the image's files.
RUN useradd --system --no-create-home --uid 10001 app
WORKDIR /app
COPY --from=build /app/.venv .venv
COPY spend_cairn_ai spend_cairn_ai
USER 10001
EXPOSE 8000
# One process, to stay within the memory limit. It listens inside the container only, until
# Compose or "docker run" says who may reach it.
ENTRYPOINT ["/app/.venv/bin/uvicorn", "spend_cairn_ai.main:app", "--host", "0.0.0.0", "--port", "8000"]
