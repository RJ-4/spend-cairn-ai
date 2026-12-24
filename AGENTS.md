# AGENTS.md

Instructions for coding agents working on `spend-cairn-ai`, the AI service of SpendCairn: Python 3.13, FastAPI, LangGraph and the Claude API.

**Read [`../AGENTS.md`](https://github.com/RJ-4/spend-cairn/blob/main/AGENTS.md) first.** It has the rules for all SpendCairn repositories: how we work, approval before commits, privacy, and how to keep these files current. This repository is normally cloned inside `spend-cairn`, so the shared documents are in `../docs/`. If they are not there, use the link.

## Status and layout

No code yet. In R1 the service has no features and only loads its libraries, to test memory. Categorization comes in R3 and chat in R4. Replace this section with the real layout when the first code is added.

## Commands

None yet. Add the commands to install, run, run all tests and run one test with the first code. Use `uv` for Python and packages.

## Rules for this code

Sections 7 and 8 of the design explain these.

- **Only the backend calls this service.** It has no database access, and it never receives the user's ID, name, email address or session token.
- **Text arrives redacted.** Keep placeholders such as `[PHONE_1]` unchanged.
- **Tools can read and create drafts, never save.** No tool accepts a user ID.
- **Totals come from the backend.** The model refers to the card and does not calculate.
- **Conversations:** only add to them, never edit earlier content. Put today's date in the user message, not in the system prompt.
- **Claude API:** the model name comes from configuration. Section 7 of the design lists the settings that matter. Check the stop reason before reading an answer.
- **LangSmith:** tracing is off by default. For real users, send only what section 8.5 of the design allows.
- **Memory:** the service has a 400 MB limit, so use one process and think before adding a large library.

## Testing

- Normal tests use a fake AI provider and a fake LangSmith. They never call the real ones.
- Accuracy tests in `evals/` cost money. Run them only when the prompt or model changes, and ask the owner first. Use made-up data only.

## Keeping this file current

Before you call a change finished, compare it with this file and update it in the same pull request:

- **Commands, layout and testing:** add or correct them as the code grows, after checking that they work.
- **Mistakes:** if the owner corrects you, or something fails in a surprising way that could happen again, add a rule that prevents it, with the reason.
- **Old lines:** delete what is wrong, or what a test or tool now enforces. Stay under 150 lines.
- **Summary:** say what you changed here, or that nothing needed changing.

The full rules are in `../AGENTS.md`, under "Keeping the AGENTS.md files current".
