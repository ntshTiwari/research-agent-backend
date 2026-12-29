# Agent Backend Learning Plan

> **For any AI reading this:** This document describes who I am, what I want to learn, how I want to learn it, and the project I am building. Read it fully before helping. Act as my **tutor and pair programmer**, not as a code generator. Follow the "Rules for the AI" section strictly. Check the "Progress Tracker" to see where I am, and continue from there.

---

## 1. About me

- I am a professional **Flutter mobile developer** working on a production app with AI features (SSE streaming chat, voice conversations, LLM-backed flows).
- I am comfortable with: Dart/Flutter, REST APIs from the client side, SSE, state management, testing, CI, Git/GitHub, and using AI coding tools daily.
- I am **new to backend engineering**: servers, databases, queues, cloud infrastructure, deployment, scaling, logging and monitoring.
- I learn best by **building a real system**, with short targeted reading before each step.

## 2. Goal

Become **job-ready as a backend engineer for agentic (LLM-agent) systems**, within about 22 weeks at 8–10 hours per week.

"Job-ready" means I can:
1. Design, build and explain a backend that runs LLM agents reliably in production.
2. Deploy it to AWS with infrastructure as code and CI/CD.
3. Make it observable (logs, metrics, traces, alerts, SLOs) and debug it from that data.
4. Load-test and scale it, and explain the bottlenecks and fixes.
5. Evaluate and secure the agent (evals in CI, prompt-injection defense, cost control).
6. Whiteboard the whole system **without AI help** in an interview.

Not a goal: certifications, collecting courses, or frontend/web work.

## 3. Learning method: the five-step loop

Every phase follows the same loop. Do not skip steps.

1. **Read:** the listed references for the phase (1–2 days). The AI may summarize them, but I read the source.
2. **Plan:** the AI drafts a short design doc for the phase (components, data flow, trade-offs, open questions). I question it and approve it before any code.
3. **Build:** **I write the core piece myself** (named in each phase). The AI writes boilerplate, then reviews my core code.
4. **Ship:** open a PR, CI green, merge to `main`, deploy (from Phase 4 onward).
5. **Prove:** pass the phase checkpoint **without AI**, then write a short ADR (Architecture Decision Record) in `docs/adr/`.

## 4. Rules for the AI

1. **Teach, don't just do.** Explain *why* before *how*. For every design choice, give the alternatives and the trade-off.
2. **Let me write the core piece** of each phase. Give hints, not full solutions, unless I explicitly ask.
3. **Quiz me.** Before showing an answer, ask me to predict what happens (e.g. "What happens if the worker dies here?"). At the end of each session, ask 3 short questions on what we did.
4. **Review my code critically.** Point out bugs, race conditions, missing error handling, security issues. No flattery.
5. **Cite sources.** Point to official docs or the reference books when stating facts. Say clearly when you are unsure or your information may be outdated.
6. **Keep scope tight.** Build only what the current phase needs. No speculative abstractions. Flag scope creep.
7. **Protect my budget.** Follow the cost rules in section 7. Warn me before anything that costs money (cloud resources, large LLM runs).
8. **Small steps.** One focused change at a time, each one runnable and tested.
9. **Production habits from day one:** tests, typed code, linting, meaningful commits, no secrets in code.
10. When a phase is done, update the Progress Tracker (section 10) with me.

## 5. The project: Research Assistant Agent backend

A backend service where a user submits a research question; an LLM agent works on it as a background job using tools, streams progress to the client, and saves a final report.

### Core features
- User sign-up/login (JWT auth).
- Submit a research question → creates a **job**.
- Agent runs the job in a **background worker** using tools:
  - `web_fetch(url)` – fetch and clean a web page.
  - `search_notes(query)` – search the user's saved notes (Postgres full-text first; pgvector later if useful).
  - `save_note(title, content)` – store findings.
- **SSE endpoint** streams job progress (agent steps, tool calls, partial output).
- Final **report** saved and retrievable.
- Per-run token and cost tracking; per-user rate limits and cost budget.

### Sketch of API
- `POST /auth/signup`, `POST /auth/login`
- `POST /jobs` (body: question) → `202 Accepted` + job id (supports `Idempotency-Key` header)
- `GET /jobs/{id}` → status, result
- `GET /jobs/{id}/events` → SSE stream
- `GET /reports`, `GET /reports/{id}`
- `GET /notes?q=`, `POST /notes`
- `GET /health`, `GET /ready`

### Sketch of data model
- `users(id, email, password_hash, created_at)`
- `jobs(id, user_id, question, status, idempotency_key, attempts, error, created_at, updated_at)`
- `job_events(id, job_id, type, payload, created_at)`
- `reports(id, job_id, user_id, content, created_at)`
- `notes(id, user_id, title, content, created_at)` + full-text index
- `llm_usage(id, job_id, model, input_tokens, output_tokens, cost_usd, created_at)`

Optional: a small Flutter client screen to submit questions and watch the SSE stream.

## 6. Tech stack

| Area | Choice |
|---|---|
| Language | Python 3.12+, typed |
| Tooling | `uv`, `ruff`, `mypy` or `pyright`, `pytest` |
| API | FastAPI |
| Database | Postgres, SQLAlchemy 2.x, Alembic migrations |
| Queue / cache | Redis, `arq` workers (SQS optional later) |
| LLM | Claude API via the official `anthropic` Python SDK |
| Containers | Docker, Docker Compose (local) |
| Infra as code | Terraform |
| Cloud | AWS: ECS Fargate, RDS Postgres, ElastiCache Redis, ALB, ACM, Route 53, Secrets Manager |
| CI/CD | GitHub Actions |
| Observability | Structured JSON logs, OpenTelemetry, Grafana Cloud (free tier), Langfuse for LLM traces |
| Load testing | k6 |

## 7. Constraints and cost rules

- **LLM budget:** about $50 of API credits to start. Set a monthly spend limit in the provider console.
  - Use **Claude Haiku 5.5** for daily development and debugging.
  - Use **Claude Sonnet 5.5 / Opus 5.5** only for quality checks and eval runs.
  - Use **prompt caching** for the system prompt and tool definitions.
  - **Never load-test against the real LLM.** Use a mock LLM endpoint with realistic latency.
  - Keep eval sets small (30–50 cases); run them before merges, not on every commit.
- **AWS:** use a new account with free-tier credits (up to $200). Pick the **Paid plan** so resources are not deleted when the free plan ends.
  - Create a **budget alert** (e.g. $10/month) on day one.
  - NAT gateways, load balancers and RDS bill hourly. `terraform destroy` when not in use.
- **Time:** 8–10 hours per week.
- **Ownership:** this is a personal project on personal accounts. It must not reuse any employer code, data or domain.

## 8. Roadmap

Each phase lists: **Read** → **Build** (core piece I write myself is marked ★) → **Ship** → **Prove** (no-AI checkpoint) → **Done when**.

### Phase 0 – Setup (week 1)
- **Read:** The Twelve-Factor App (12factor.net). Anthropic's "Building effective agents".
- **Build:** repo with `uv`, `ruff`, `pytest`; FastAPI `/health`; GitHub Actions for lint + tests; protected `main`. ★ Write the CI workflow myself.
- **Ship:** first PR merged with CI green.
- **Prove:** explain each of the 12 factors and how this app will follow it.
- **Done when:** clean repo, CI green, README with project goal.

### Phase 1 – Backend core (weeks 2–4)
- **Read:** official FastAPI tutorial; *DDIA* chapters 1–3; Postgres docs on indexes.
- **Build:** users + JWT auth; CRUD for notes and reports; SQLAlchemy models + Alembic migrations; Docker Compose (API, Postgres, Redis); tests. ★ Auth flow and DB schema.
- **Ship:** PR merged, CI green.
- **Prove:** explain the auth flow, the schema, and why each index exists.
- **Done when:** full local stack runs with one command; endpoints tested.

### Phase 2 – Agent core (weeks 5–6)
- **Read:** Claude API docs on tool use, streaming, prompt caching.
- **Build:** agent loop with the 3 tools; SSE endpoint streaming progress; token + cost logging per run. ★ The agent loop (stop reasons, tool errors, max-steps guard).
- **Ship:** PR merged; demo works via `curl` (Flutter client optional).
- **Prove:** draw the agent loop on paper, including stop reasons and tool-error handling.
- **Done when:** a question produces a report, with streamed steps and logged cost.

### Phase 3 – Async jobs and reliability (weeks 7–9)
- **Read:** *DDIA* chapter on transactions; Stripe blog "Designing robust and predictable APIs with idempotency"; AWS Builders' Library "Timeouts, retries, and backoff with jitter".
- **Build:** Redis + `arq` job queue; separate worker process; retries with exponential backoff + jitter; idempotency keys; timeouts; dead-letter handling; LLM 429 handling. ★ Retry + idempotency logic.
- **Ship:** PR merged.
- **Prove:** kill a worker mid-job; the job must recover or fail cleanly. Explain why.
- **Done when:** jobs survive worker crashes and duplicate submissions.

### Phase 4 – Deploy to AWS (weeks 10–12)
- **Read:** HashiCorp "Get Started – AWS" Terraform tutorial; AWS ECS Fargate getting-started guide; AWS Well-Architected Framework overview.
- **Build:** Terraform for VPC, RDS, ElastiCache, ECS (API + worker services), ALB; Secrets Manager; domain + TLS (ACM, Route 53); GitHub Actions CD on merge. ★ The Terraform networking (VPC, subnets, security groups).
- **Ship:** live HTTPS URL.
- **Prove:** deploy a bad build and roll it back; `terraform destroy` and re-apply from scratch.
- **Done when:** merge to `main` deploys automatically; infra fully reproducible.

### Phase 5 – Logging and monitoring (weeks 13–15)
- **Read:** Google SRE book chapter 6 "Monitoring Distributed Systems" (free online); *Observability Engineering* chapters 1–5; OpenTelemetry Python docs.
- **Build:** structured JSON logs with request/job IDs; OpenTelemetry traces across API → queue → worker → LLM; RED metrics (rate, errors, duration); Grafana dashboards + alerts; Langfuse agent traces; define SLOs (e.g. p95 API latency, job success rate). ★ Trace propagation from API to worker.
- **Ship:** PR merged; dashboards live.
- **Prove:** inject a fault (e.g. a slow tool) and find it from dashboards/traces before reading the code.
- **Done when:** any failed job can be diagnosed from telemetry alone.

### Phase 6 – Scaling (weeks 16–18)
- **Read:** *System Design Interview* Vol 1 chapter 1 "Scale from zero to millions of users" (or ByteByteGo equivalent); k6 docs; re-read *DDIA* chapter 1.
- **Build:** mock LLM endpoint; k6 load tests; find the bottleneck; fix with Redis caching, DB connection pooling, ECS autoscaling, per-user rate limits, LLM model fallback, per-user cost budget. ★ Rate limiter.
- **Ship:** PR merged + write-up with before/after numbers.
- **Prove:** explain the bottleneck found and why the fix worked.
- **Done when:** documented throughput and p95 latency under load, with autoscaling working.

### Phase 7 – Agent quality and safety (weeks 19–20)
- **Read:** *AI Engineering* (Chip Huyen) evaluation chapters; OWASP Top 10 for LLM Applications; Claude API docs on evals.
- **Build:** eval set (30–50 cases) run in CI before merge; prompt-injection defense for fetched web content; output guardrails. ★ The eval harness and scoring.
- **Ship:** PR merged with eval scores shown in the PR.
- **Prove:** demonstrate a prompt-injection attack the system now blocks.
- **Done when:** eval score is tracked over time; known injection cases are blocked.

### Phase 8 – Job-ready package (weeks 21–22)
- README with architecture diagram, ADR index, dashboard screenshots, load-test results, one postmortem.
- Blog/LinkedIn post: "How I built and scaled an agent backend".
- Mock interviews: whiteboard this system from memory; then classic system-design problems (URL shortener, rate limiter, chat system, job queue).
- **Done when:** I can present and defend the full system in 30 minutes without notes.

## 9. Resources

**Books (buy):**
- *Designing Data-Intensive Applications*, 2nd edition – Kleppmann & Riccomini
- *Observability Engineering* – Majors, Fong-Jones, Miranda
- *AI Engineering* – Chip Huyen
- Optional: *System Design Interview* Vol 1 & 2 – Alex Xu (or ByteByteGo subscription)

**Free:**
- The Twelve-Factor App – 12factor.net
- Google SRE book – sre.google/books
- AWS Builders' Library – aws.amazon.com/builders-library
- Anthropic "Building effective agents" + Claude API docs
- FastAPI, SQLAlchemy, Alembic, Postgres, Redis, arq, Terraform, AWS, OpenTelemetry, Grafana, Langfuse, k6 official docs
- OWASP Top 10 for LLM Applications

## 10. Progress tracker

Current phase: **Phase 1** (Phase 0 Prove still open)
Start date: 2026-12-23

| Phase | Read | Plan | Build | Ship | Prove | ADR |
|---|---|---|---|---|---|---|
| 0 Setup | [x] | [x] | [x] | [x] | [ ] | [x] |
| 1 Backend core | [ ] | [ ] | [ ] | [ ] | [ ] | [ ] |
| 2 Agent core | [ ] | [ ] | [ ] | [ ] | [ ] | [ ] |
| 3 Async + reliability | [ ] | [ ] | [ ] | [ ] | [ ] | [ ] |
| 4 Deploy to AWS | [ ] | [ ] | [ ] | [ ] | [ ] | [ ] |
| 5 Logging + monitoring | [ ] | [ ] | [ ] | [ ] | [ ] | [ ] |
| 6 Scaling | [ ] | [ ] | [ ] | [ ] | [ ] | [ ] |
| 7 Agent quality + safety | [ ] | [ ] | [ ] | [ ] | [ ] | [ ] |
| 8 Job-ready package | [ ] | [ ] | [ ] | [ ] | [ ] | [ ] |

Notes / blockers:
- Phase 0: I wrote `/health` + test; the AI wrote `ci.yml` and ADR 0001 at my request. Prove still open: re-answer the CI questions (lockfile, job rename, post-merge run) and explain 4+ factors without AI.

## 11. Session-start prompt (copy this into any AI)

```
Read the attached "Agent Backend Learning Plan" fully. Follow its "Rules for the AI".
I am currently in Phase <N>, step <Read | Plan | Build | Ship | Prove>.
Last session I finished: <what I did>.
Today I have <time> available. Today's goal: <goal>.
Start by asking me 2 quick questions to check what I remember from last session,
then guide me through today's step.
```
