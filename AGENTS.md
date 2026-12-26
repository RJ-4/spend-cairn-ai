# AGENTS.md

Instructions for coding agents working on `spend-cairn-ai`, the AI service of SpendCairn: Python 3.13, FastAPI, LangGraph and the Claude API.

**Read [`../AGENTS.md`](https://github.com/RJ-4/spend-cairn/blob/main/AGENTS.md) first.** It has the rules for all SpendCairn repositories: how we work, approval before commits, privacy, and how to keep these files current. This repository is normally cloned inside `spend-cairn`, so the shared documents are in `../docs/`. If they are not there, use the link.

## Status and layout

A skeleton: a health endpoint, with LangGraph and the Claude library loaded but unused. In R1 the service has no features. Categorization comes in R3 and chat in R4.

| Path | Contents |
|---|---|
| `spend_cairn_ai/main.py` | The FastAPI app and `GET /health` |
| `spend_cairn_ai/tracing.py` | Keeps LangSmith tracing off |
| `tests/` | pytest tests. `conftest.py` has the shared helper. |
| `.github/` | CI, the Release button (`release.yml`, which calls `ci.yml`), and the script that works out version numbers, with its test |
| `scripts/measure_memory.py` | Measures memory at rest. The figures are in `README.md`. |
| `Dockerfile`, `.dockerignore` | The server image. CI builds, starts and scans it. Docker is not needed on the PC. |

The code runs from this folder. There is no package to build.

## Commands

| Task | Command |
|---|---|
| Install | `uv sync` |
| Run on port 8000 | `uv run uvicorn spend_cairn_ai.main:app` |
| All tests | `uv run pytest` |
| All tests with the 80% check, as in CI | `uv run pytest --cov` |
| One test | `uv run pytest tests/test_health.py::test_health_returns_up` |
| Scan the code with Semgrep | `uvx semgrep@1.190.0 scan --config p/default --metrics=off --strict` |
| Test the version script of releases, in Git Bash | `bash .github/scripts/test_next_version.sh` |
| Memory at rest | `uv run python scripts/measure_memory.py` |

Pin direct dependencies to exact versions in `pyproject.toml`, and commit `uv.lock`.

## Rules for this code

Sections 7 and 8 of the design explain these.

- **Layers:** route, service or LangGraph graph, client. Routes only handle the request and response. Only clients call Claude or the backend, so tests can replace them with fakes. There is no repository layer, because there is no database.
- **Only the backend calls this service.** It has no database access, and it never receives the user's ID, name, email address or session token.
- **Text arrives redacted.** Keep placeholders such as `[PHONE_1]` unchanged.
- **Tools can read and create drafts, never save.** No tool accepts a user ID.
- **Totals come from the backend.** The model refers to the card and does not calculate.
- **Conversations:** only add to them, never edit earlier content. Put today's date in the user message, not in the system prompt.
- **Claude API:** the model name comes from configuration. Section 7 of the design lists the settings that matter. Check the stop reason before reading an answer.
- **LangSmith:** tracing is off by default. For real users, send only what section 8.5 of the design allows. `LANGSMITH_GATEWAY` is separate from tracing and sends Claude calls through LangSmith, so pass `base_url` explicitly when creating the Claude client: it wins over the variable.
- **Server image:** it gets only `pyproject.toml`, `uv.lock` and `spend_cairn_ai/`. A new file or folder that the service needs goes into both `Dockerfile` and `.dockerignore`.
- **Releases:** `release.yml` stores the image that `ci.yml` built and checked, so never build a second one for it. Keep `--provenance=false`, or ECR may count extra entries among the images it keeps. `.github/scripts/` is the same in `spend-cairn-api`: change both.
- **Memory:** the service has a 400 MB limit, so use one process and think before adding a large library.
- **Docstrings:** every module, class and function has one, private and test ones too, in Google style. Say the purpose and use `Args:`, `Returns:` and `Raises:`. If nothing is raised, write "Raises: Nothing."

## Testing

- Normal tests use a fake AI provider and a fake LangSmith. They never call the real ones.
- To check what the app loads or sends at startup, use the `run_python` fixture. It starts a new process without this PC's Claude and LangSmith variables, because the test process has already imported too much.
- `tests/test_tracing.py` has the fake LangSmith, a local server. A test that expects nothing to arrive needs a partner that proves something would.
- Accuracy tests in `evals/` cost money. Run them only when the prompt or model changes, and ask the owner first. Use made-up data only.

## Keeping this file current

Before you call a change finished, compare it with this file and update it in the same pull request:

- **Commands, layout and testing:** add or correct them as the code grows, after checking that they work.
- **Mistakes:** if the owner corrects you, or something fails in a surprising way that could happen again, add a rule that prevents it, with the reason.
- **Old lines:** delete what is wrong, or what a test or tool now enforces. Stay under 150 lines.
- **Summary:** say what you changed here, or that nothing needed changing.

The full rules are in `../AGENTS.md`, under "Keeping the AGENTS.md files current".
