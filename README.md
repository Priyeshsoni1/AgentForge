# AgentForge: a multi-tool AI agent API

AgentForge is a ReAct agent built with LangGraph and served through FastAPI. It decides which tool to use, runs it, reads the result and continues until it can answer. Answers can stream live, and conversations are stored in PostgreSQL so they can continue later.

**API docs (live):** [agentforge-5c50.onrender.com/docs](https://agentforge-5c50.onrender.com/docs). It runs on free hosting, so the first load can take a minute or two.

**Stack:** Python, FastAPI, LangGraph, PostgreSQL, Redis, OpenRouter, Tavily, LangSmith, Docker, GitHub Actions

## How it works

```mermaid
flowchart LR
  C[Client] --> A[FastAPI<br/>API key + rate limit]
  A --> M[Model node]
  M -->|needs a tool| T[Tool node]
  T --> M
  M -->|done| E[Answer or SSE stream]
  M -.checkpoints.-> P[(PostgreSQL)]
  A -.counters.-> R[(Redis)]
```

## Tools

| Tool | Safety limit |
| --- | --- |
| Web search (Tavily) | Needs an API key |
| Calculator | Parses the expression tree, never runs raw code |
| Python runner | Runs inside an isolated Docker container with a 5-second timeout |
| File reader | Can only read inside the workspace folder |
| REST caller | HTTPS only, and only to allowed hosts |

## Features

- **Streaming.** `POST /agent/run/stream` sends tool-start, tool-finish and final-answer events. It stops when the client disconnects.
- **Memory.** Send the same `thread_id` to continue a conversation. Each conversation belongs to the API key that created it.
- **Protection.** API-key authentication, rate limits shared through Redis, and a cap on agent steps.
- **Tracing.** LangSmith traces for model and tool calls.

## Run it locally

```bash
uv sync --extra dev
uv run uvicorn agentforge.main:app --reload --app-dir src
```

Create a `.env` file:

```
OPENROUTER_API_KEY=...
TAVILY_API_KEY=...
APP_API_KEYS={"local":"a-long-random-key"}
DATABASE_URL=...   # PostgreSQL
REDIS_URL=...
```

Open http://127.0.0.1:8000/docs and send your key in the `X-API-Key` header.

## Tests

```bash
uv run pytest -v
```

The tests cover the tools, streaming, authentication, rate limits and tracing. They don't need an external database.
