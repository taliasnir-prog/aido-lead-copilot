# Lead Copilot | AIDO Assignment 8

A small educational project for a read-only marketing lead assistant, using synthetic data. The offline candidate is a deterministic prototype, not a live AI integration.

## Assignment scope
- Design: [spec](spec.md) and [architecture](architecture.md).
- Place: planned Railway service and PostgreSQL; no deployment or provisioning.
- Manage: [practice](practice.md), agent instructions, Issues, branch/PR process and Project board.
- Test/Eval: unit/integration tests in tests/, ten scenarios and a grader in evals/, CI workflow.

## Run locally
Python 3.12; standard library only.
```sh
python lead_copilot.py summary 2026-12-22
python -m unittest discover -s tests -v
python -m evals.grader
```

The eval gate uses an offline candidate. It checks tool choice, facts and refusal behavior; it cannot prove live-model quality. No real lead data, network requests, API keys or deployment.

## Work history and recurring issues
Search closed and open [Issues](https://github.com/taliasnir-prog/aido-lead-copilot/issues), the [Project board](https://github.com/users/taliasnir-prog/projects/3/views/1), [known issues](KNOWN_ISSUES.md), [lessons learned](LESSONS_LEARNED.md) and [runbook](runbook.md) before starting a change. Follow [working practice](practice.md). Retrospective tasks explicitly identify completed work; new tasks require verification before closure.
