# spend-cairn-ai

The AI service of [SpendCairn](https://github.com/RJ-4/spend-cairn), a personal expense tracker for users in India. A user logs in, records expenses, and sees what they really spent, separately from money they paid for others and expect back.

**Status:** a skeleton. It has a health endpoint and loads LangGraph and the Claude library, but has no features. The AI features come in later releases.

## What it will do

- Suggest a category for an expense
- Run the chat assistant, which finds expenses, reports totals and drafts new ones for the user to confirm

Only the [backend](https://github.com/RJ-4/spend-cairn-api) calls this service. It has no database access, and the backend hides personal details it recognises before sending any text.

## Technology

Python 3.13, FastAPI, LangGraph and the Claude API.

## Run it

You need [uv](https://docs.astral.sh/uv/). It downloads Python 3.13 and the packages on the first run. No key or account is needed.

```
git clone https://github.com/RJ-4/spend-cairn-ai.git
cd spend-cairn-ai
uv run uvicorn spend_cairn_ai.main:app
```

Then open <http://127.0.0.1:8000/health>. It answers `{"status":"UP"}`. Stop the service with Ctrl+C.

It listens only on this PC. There are no `/docs` pages, and LangSmith tracing is off even if your PC has `LANGSMITH_*` or `LANGCHAIN_*` variables set.

## Test it

```
uv run pytest
uv run pytest tests/test_health.py::test_health_returns_up
```

The first command runs all tests, the second only one. They make no calls outside your PC.

On every push, GitHub runs the tests and fails if they cover less than 80% of the lines in `spend_cairn_ai/`. Each run has the report as a download. To run the same check here:

```
uv run pytest --cov
```

GitHub also scans the code with [Semgrep](https://semgrep.dev/docs/) and the packages in `uv.lock` with [Trivy](https://trivy.dev/). A high or critical finding fails the run (SEC-7). Both use current rules and vulnerability lists, so a run can fail although nothing here changed. To run the same scans here (the second needs Trivy installed):

```
uvx semgrep@1.190.0 scan --config p/default --metrics=off --strict
trivy fs --scanners vuln --severity HIGH,CRITICAL --include-dev-deps --exit-code 1 .
```

Semgrep prints findings of every level, and findings alone do not fail it. `--strict` makes it fail when it cannot parse a file or a rule times out. Files over 1 MB are skipped either way. In CI, a later step fails the run on `ERROR`, `HIGH` and `CRITICAL`.

## Memory

The service has a limit of 400 MB on the server ([design 1.2](https://github.com/RJ-4/spend-cairn/blob/main/docs/technical-design.md#12-memory)). First figure, measured on 24 December 2026:

| At rest, one process | Median of 5 runs | Highest |
|---|---|---|
| In RAM (working set) | 140 MiB | 143 MiB |
| Not shared with other processes (USS) | 123 MiB | 125 MiB |
| Reserved for the process (private bytes) | 129 MiB | 131 MiB |

This is Windows 11 on x86_64, not the Linux ARM server, so measure again there. It also has no features yet: the Claude client, chats and tracing will add memory.

To repeat it, free port 8000 and run:

```
uv run python scripts/measure_memory.py
```

Each run starts a new server, calls `/health`, waits 10 seconds, reads the memory of the server process and stops it. On Windows the virtual environment also keeps a small launcher process of about 6 MiB, which is not counted.

## Server image

The server runs this service from a Docker image, built from the `Dockerfile`: Python 3.13 and the packages of `uv.lock`, without the development ones. It runs as an account without rights and listens on port 8000. Only the files named in `.dockerignore` go into the build.

On every push, GitHub builds the image on an ARM machine, as the server has, starts it, calls its health endpoint and scans it with Trivy. It needs no key and no database. A push stores no image. All high and critical findings are listed in the run, and those that have a fix fail it. You do not need Docker on your PC.

## Release a new version

On GitHub: **Actions → Release → Run workflow**, on `main`. Choose patch (the default), minor or major.

The release runs all the checks of a push again. Then it stores the image that passed them in Amazon ECR, under the next version number, and tags the commit, for example `v0.1.0`. The run's summary shows the number. If a check fails, nothing is stored and no number is used. On any other branch, it runs the checks and then refuses to store.

The repository needs the secret `AWS_ROLE_ARN`, as the [AWS setup guide](https://github.com/RJ-4/spend-cairn/blob/main/docs/aws-setup.md) describes.

If a run stored the image but failed at "Tag the commit", add the tag to that commit by hand. Otherwise the next release works out the same number again, and ECR refuses it:

```
git tag v0.1.0 <commit>
git push origin v0.1.0
```

## Documents

- [Specification](https://github.com/RJ-4/spend-cairn/blob/main/docs/spec.md)
- [Technical design](https://github.com/RJ-4/spend-cairn/blob/main/docs/technical-design.md)
