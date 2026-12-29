# ADR 0001: Python tooling and CI

- **Status:** Accepted
- **Date:** 2026-12-30
- **Phase:** 0 (Setup)

## Context

This repo will grow into a production-style backend (API, worker, database,
LLM calls) deployed to AWS. From day one we want:

- the same dependency versions on a laptop, in CI and in production;
- bugs caught before merge, not after deploy;
- a fast feedback loop, so checks are actually run.

## Decision

| Concern | Choice |
|---|---|
| Python version | 3.12, pinned in `.python-version` |
| Package / env manager | `uv`, with `uv.lock` committed |
| Project layout | `src/` layout (`src/research_agent/`) |
| Lint + format | `ruff` (lint rules E, F, I, B, UP; formatter) |
| Type checking | `mypy --strict`, on both `src` and `tests` |
| Tests | `pytest`, FastAPI `TestClient` |
| CI | GitHub Actions, one job named `checks`: `uv sync --locked`, ruff check, ruff format check, mypy, pytest |
| Merge policy | `main` protected: PR required, `checks` must pass, branch up to date, applies to admins |

## Alternatives considered

- **pip + requirements.txt / Poetry** instead of uv: pip has no built-in
  lockfile workflow; Poetry is slower and heavier. uv is fast and handles the
  Python install, venv and lockfile in one tool. Trade-off: uv is younger, so
  some docs and company setups still assume pip or Poetry.
- **Flat layout** instead of `src/`: simpler, but tests can pass by importing
  files from the working directory instead of the installed package.
- **pyright** instead of mypy: faster, but mypy is more common in Python
  backend teams. Either works; consistency matters more than the pick.
- **Non-strict mypy:** easier start, but untyped code is hard to make strict
  later. Starting strict while the codebase is tiny is cheapest.
- **flake8 + black + isort** instead of ruff: three tools and three configs
  versus one much faster tool.
- **Action tags (`@v7`)** instead of commit SHAs in CI: easier to read and
  update, but a tag can be moved to point at malicious code (supply-chain
  attack). We pin SHAs with the version in a comment.

## Consequences

- **Good:** reproducible installs (`--locked` fails CI if `pyproject.toml` and
  `uv.lock` disagree); every merge to `main` is linted, typed and tested; CI
  runs in about 10 seconds.
- **Cost:** every function needs type hints, including tests; pinned action
  SHAs must be bumped by hand (a tool like Dependabot can do this later).
- **Coupling to remember:** branch protection requires a status check named
  exactly `checks`. Renaming the CI job without updating the protection rule
  blocks every PR.
