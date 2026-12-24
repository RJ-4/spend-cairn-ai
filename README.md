# spend-cairn-ai

The AI service of [SpendCairn](https://github.com/RJ-4/spend-cairn), a personal expense tracker for users in India. A user logs in, records expenses, and sees what they really spent, separately from money they paid for others and expect back.

**Status:** no code yet. Instructions for running and testing it will be added with the first version. The AI features come in later releases.

## What it will do

- Suggest a category for an expense
- Run the chat assistant, which finds expenses, reports totals and drafts new ones for the user to confirm

Only the [backend](https://github.com/RJ-4/spend-cairn-api) calls this service. It has no database access, and the backend hides personal details it recognises before sending any text.

## Technology

Python 3.13, FastAPI, LangGraph and the Claude API.

## Documents

- [Specification](https://github.com/RJ-4/spend-cairn/blob/main/docs/spec.md)
- [Technical design](https://github.com/RJ-4/spend-cairn/blob/main/docs/technical-design.md)
