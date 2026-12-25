# Architecture and placement

## Components (implemented locally)
```mermaid
flowchart LR
  U[User] --> UI[RTL web chat]
  UI --> HTTP[Local HTTP API]
  HTTP --> S[Chat service]
  S --> D[Explicit demo mode]
  S --> A[Bounded agent loop]
  A <-->|Claude Messages API - live when configured| L[Anthropic LLM]
  A --> T[Validated read-only tools]
  D --> T
  T --> DB[(SQLite synthetic leads)]
  S --> H[(SQLite messages and runs)]
  HTTP --> UI
```

## Chat flow
```mermaid
flowchart TD
  Q[Question] --> V{Valid session and input?}
  V -- No --> E[Return error]
  V -- Yes --> M{Mode}
  M -- Demo --> D[Deterministic demo]
  M -- Live --> C{Daily attempt limit available?}
  C -- No --> E
  C -- Yes --> L[Send prompt and bounded history to Claude]
  L --> R{Tool requested?}
  R -- Yes --> B{Allowed tool and within limits?}
  B -- No --> E
  B -- Yes --> T[Run read-only query and return tool result]
  T --> L
  R -- No --> A[Response]
  D --> A
  A --> H[Save local conversation and run]
  H --> W[Render answer and tool names]
```

Unknown tools or invalid arguments receive a structured tool error; if the overall round/tool limit is exceeded, the turn fails closed.

## Code layout
- static/: Hebrew RTL chat UI, served from loopback.
- app/main.py: local Python HTTP server, input/host/origin checks, status, history and chat endpoints.
- app/agent.py: Anthropic Messages API integration, structured tool loop, demo runner, usage.
- app/tools.py: allowlist; validated date range and parameterized read-only SQL via app/db.py.
- app/prompts/system.md: business role, source-grounded answers, language and boundaries.
- data/leads.csv: four synthetic records; SQLite seeds idempotently.
- tests/ and evals/: automated gates.
- lead_copilot.py: original CLI preserved for backwards-compatible tests.

## Placement, storage and secrets
Local-only single-user server (Python 3.12 standard library; no third-party installation). SQLite stores leads, messages and runs in local-data/ (ignored). Live mode uses the external Anthropic service only with explicit environment configuration. Secrets never sent to the browser or committed. Planned next lesson: FastAPI or equivalent production backend, Railway hosting, PostgreSQL, authentication, retention, rate/cost controls and monitoring. Do not expose this local server publicly.

## Limits and observability
Max 4 provider calls per turn; max 6 tool calls; 768 output tokens per request; 35s timeout per provider request; no retries. Default live-turn cap 5/day UTC, not a money cap. Completed live turns record input/output usage; failed turns count against the attempt limit but partial-token spend may be unknown. History context limited to 12 messages. Live evaluation is separately explicit and bounded by five cases. Provider charges depend on configured model; verify account and budget first.

## Decisions
- 2026-12-23: deterministic CLI preserved as offline baseline.
- 2026-12-25: lecturer clarified real LLM and chat requirements. Implemented local chat, API adapter, tool loop, SQLite and dual-mode evals.
- 2026-12-25: PyPI DNS blocked in development environment; use Python standard library HTTP server and Messages API directly. No dependency installs required. Revisit production framework in deployment lesson.
- Synthetic data, no deployment, no real CRM writes. Live model smoke test and five-case evaluation passed on 2026-12-25; no deployment.
