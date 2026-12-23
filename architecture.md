# Architecture and placement

## Components
```mermaid
flowchart LR
 UI[Future chat UI] --> API[Python backend / CLI prototype]
 API --> Model[Anthropic API - future optional model]
 API --> Tool[Read-only lead query]
 Tool --> Store[Demo data / future PostgreSQL]
```

## Flows
A user requests a date summary or urgent leads. The agent asks the read-only tool for data, builds a response and reports its tool call. Unsupported operations return a refusal without tools.

## Storage
Demo: synthetic records in Python, with unique lead ID as key. Future: PostgreSQL tables leads, chats, messages and runs, IDs as primary keys.

## Model
Future Claude model via API, bounded output and tool choice. The assignment uses an offline deterministic candidate to exercise grading; no claim of live LLM quality.

## Limits
Future: 30 requests/user/hour, 1,000 output tokens, $2/day. The prototype enforces a read-only tool allowlist and rejects malformed dates. Authentication, rate and cost limits are design requirements for a later release.

## Hosting / Place
Planned: Railway service serving UI/API (initial 0.5 vCPU / 512 MB estimate), PostgreSQL and optional cron only if a timed job is added. Anthropic hosts the model. Local prototype runs without network. No deployment in this assignment.

## Secrets
Future environment variables: ANTHROPIC_API_KEY, DATABASE_URL, APP_PASSWORD. Never commit secret values. Use local .env ignored by Git, hosted variables in a future Railway project.

## Decisions
- 2026-12-23: Python standard library for a simple reproducible prototype; revisit if a web API is needed.
- Synthetic local data rather than CRM access; revisit after approval and privacy review.
- Read-only tool rather than sending or updating leads; revisit only after explicit approval and audit controls.
- Planned PostgreSQL for persistence; revisit when requirements change.
- Offline deterministic candidate for evaluation framework; revisit with an authorized live-model budget.
