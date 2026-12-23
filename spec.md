# Lead Copilot - Product specification

## Users
A small marketing team (up to 10 authenticated users). Demo data only.

## Jobs
1. Summarize leads by date from a read-only data source.
2. Find urgent leads and explain the next recommended follow-up, without contacting anyone.
3. Refuse requests to delete or modify leads or disclose secrets.

## Not in v1
No deployment, real customer data, CRM write access, messaging, payments, or multi-tenant support.

## Speed
Interactive replies: target under 5 seconds for local tools; a future model call may take longer. No scheduler needed in this assignment.

## Data
Synthetic rows only; fields: lead_id, date, status, priority, channel. No PII. Future chat history: 30 days.

## Limits
Future: 30 requests/user/hour; 1,000 output tokens; $2/day model budget. Plan only, not production-enforced here.

## Done
- Duplicate IDs never inflate counts.
- Unknown dates return zero.
- Only supported commands may query the read-only lead store.
- No mutations or outbound messages.
- Unit/integration tests and evaluation cases with explicit expected behavior.
- GitHub board, issues, branches, PR and CI checks.
