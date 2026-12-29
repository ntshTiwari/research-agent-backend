# Research Agent Backend

A backend service where a user submits a research question and an LLM agent
works on it as a background job: it uses tools (web fetch, notes search, save
note), streams progress over SSE, and saves a final report.

Built as a learning project to become job-ready as a backend engineer for
agentic systems. See [docs/learning-plan.md](docs/learning-plan.md).

## Stack
Python 3.12 · FastAPI · Postgres · Redis/arq · Claude API · Docker · Terraform · AWS

## Local development
```bash
uv sync                                  # install dependencies
uv run uvicorn research_agent.main:app --reload
uv run pytest                            # tests
uv run ruff check . && uv run ruff format --check .
uv run mypy
```
