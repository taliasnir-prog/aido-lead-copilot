# Lead Copilot | AIDO Assignment 8

Local lead analysis chat in Hebrew. A real Claude Messages API integration is implemented, but **demo is the default** and the live model passed the five-case evaluation on 2026-12-25. Four synthetic leads only. No deployment.

## Run locally (Windows / PowerShell)

```powershell
python -m app.main
```

Open http://127.0.0.1:8000. Example: "כמה לידים התקבלו ב-2026-12-22?" The demo mode shows deterministic answers, not AI. Chat history is stored in ignored local-data/. For a new conversation click "שיחה חדשה". Stop with Ctrl+C.

## Enable Claude (only after API access and spend approval)

Set the provider model ID from your Anthropic account and enter the key only in your own PowerShell session (never in chat, Git or frontend):
```powershell
$env:LEAD_COPILOT_MODE = "live"
$env:ANTHROPIC_MODEL = "<approved model ID>"
$env:ANTHROPIC_API_KEY = Read-Host "Anthropic API key" -MaskInput
$env:LIVE_MAX_TURNS_PER_DAY = "5"
python -m app.main
```
PowerShell 7 supports MaskInput. Stop the server and clear the variables after testing. Use provider-level spend controls; the local turn cap is not a dollar ceiling. Do not expose this server publicly.

## Tests / evaluation
```powershell
python -m unittest discover -s tests -v
python -m evals.grader
python -m evals.chat_eval
```
No key needed. Original CLI still works: python lead_copilot.py summary 2026-12-22.
A separate real-model evaluation, only with authorized key and budget:
```powershell
python -m evals.chat_eval --live
```
This evaluates five cases, up to 20 provider calls, separately from the daily chat turn cap. It reports pass/fail plus tokens. Live results: 5/5 on Claude Haiku 5.5; see [record](evals/live-2026-12-25.json). Limited synthetic cases, not a production quality guarantee.

## Design and management
- [spec](spec.md), [architecture and flowcharts](architecture.md), [working practice](practice.md), [runbook](runbook.md).
- [Issues](https://github.com/taliasnir-prog/aido-lead-copilot/issues) and [Project board](https://github.com/users/taliasnir-prog/projects/3/views/1).
- [Known issues](KNOWN_ISSUES.md) and [lessons learned](LESSONS_LEARNED.md).
- [Local chat upgrade](docs/local-chat-upgrade.md) records verification, limitations and remaining work.
- [Final local acceptance](docs/final-local-qa.md) records browser checks, live evaluation and the responsive design update.

No real data or deployment. Local server is intentionally not production-ready.
