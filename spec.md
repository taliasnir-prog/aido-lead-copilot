# Lead Copilot - Product specification

## Users and scope
One local user, Hebrew or English, synthetic leads only. The UI runs on localhost, not the internet. No CRM access, production deployment, messaging, payments, or real customer data.

## Jobs
1. Ask natural-language questions about lead counts, status and channels using the Claude API in live mode.
2. Find urgent leads and recommend human review, without contacting anyone.
3. Show the read-only tool calls used and preserve recent conversation history.
4. Refuse writes and unapproved operations. If the model is unavailable, show an error; never silently impersonate a live model.
5. Explicit demo mode runs the limited examples without a model or network.

## Data
Four synthetic lead records in data/leads.csv (2026-12-22 through 2026-12-23), seeded idempotently into SQLite. Conversation messages and successful-run token counts are local. UUID conversation identifiers are not authentication; no public or multi-user access. Do not enter personal data. No automated retention purge yet.

## Limits
Local-only HTTP server on 127.0.0.1; max 1,000 chars per question, 12 history messages, 4 model rounds, 6 tool calls, 768 output tokens per request, 35s network timeout and no auto-retries. Live mode requires explicitly configured key and model. Default 5 paid chat attempts/day (UTC, adjustable 1-20); not a monetary cap. Live eval is separately explicit and makes at most 20 model calls. Set provider budget before enabling either. No UI authentication, hosted database or deployment until next lesson.

## Done
- Browser opens locally in RTL, status accurately indicates demo or live.
- Synthetic summary counts 3 leads on 2026-12-22; urgent lead L001; unsupported writes cannot execute.
- Conversation history is separated by UUID (not security isolation).
- Mocked Claude tool loop, local HTTP API, DB tests and deterministic eval pass.
- Live model and live eval require separate credential/budget authorization and successful API calls; the user-authorized live run passed 5/5 on 2026-12-25.
- Architecture diagram, flowchart, Issues, branches, PR, CI, runbook and documented results.
