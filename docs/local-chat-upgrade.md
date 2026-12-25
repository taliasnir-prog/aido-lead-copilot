# Local chat upgrade - 2026-12-25

The original assignment baseline remains valid as an offline prototype. After the practice lesson, the lecturer clarified that the bonus should include a live LLM and chat. Added the original local chat implementation, modeled on the four-layer architecture taught in Bakery Copilot, without copying its application code.

## Tickets
- #17: Claude API adapter, tool loop and read-only allowlist.
- #18: RTL chat UI, local SQLite and API.
- #16: updated spec, architecture/flowcharts, operating instructions and history.
- #15: mocked model regression and eval harness; live verification passed (5/5).

## Verification
- 22/22 unit/integration tests, including HTTP, SQLite, fake Claude responses, limits, error sanitization, and read-only behavior.
- Original deterministic evaluation: 30/30.
- Chat demo evaluation: 5/5. These are deterministic checks, not AI quality measurements.
- Live LLM evaluation: 5/5 on Claude Haiku 5.5, user-run on 2026-12-25; manual chat also matched all four synthetic records. See evals/live-2026-12-25.json.

## Incidents
- Dependency installation failed with DNS resolution for PyPI. Resolution: no-dependency local backend using Python standard library and HTTPS Messages API. Production framework decision deferred. Do not alter network security settings.
- Windows temporary SQLite files remained locked during test cleanup. Cause: sqlite3 connection context commits but does not close. Fix: explicit close in finally. Full suite passed afterwards.

## Next step
Live setup and evaluation completed. Issue #20 records the UI emphasis-marker fix. Revisit production infrastructure and expanded evals at the next lesson. Never put API key in a repo, browser frontend or chat. No deployment until instructor's next lesson.
