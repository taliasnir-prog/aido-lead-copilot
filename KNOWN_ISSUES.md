# Known issues and verified solutions

Search closed Issues before opening a new incident. This is a record of actual observations, not a list of imagined failures.

## Resolved: connector could not write to new repository (#10)
- Symptom: the existing GitHub connector could read but not write to the new repository.
- Confirmed cause: the repository was not selected in the connector installation's repository-access list.
- Fix: after owner approval, added this repository only, retaining prior selections. No credentials, application code, or other repository permissions changed.
- Evidence: [issue #10](https://github.com/taliasnir-prog/aido-lead-copilot/issues/10), [merged PR #5](https://github.com/taliasnir-prog/aido-lead-copilot/pull/5), [CI run](https://github.com/taliasnir-prog/aido-lead-copilot/actions/runs/51350473568).
- If recurring: confirm the affected repository and exact authorization error. Check its selected access and owner approval; do not expand access to all repositories. Verify that an approved feature-branch write works. Do not treat a failed network connection as proof of a permissions issue.
- Prevention: check the scope of the connector before a new project's first write. This is an access/configuration issue, not a code bug; a software unit test cannot reproduce it. Verify the approved operation instead.

## Resolved during local chat upgrade - Windows SQLite cleanup lock
Symptom: test temporary DB cleanup failed with WinError 32. Cause: sqlite3 context manager commits/rolls back but does not close the connection. Fix: connection wrapper closes in finally. Verification: 22/22 unit and integration tests passed. Prevention: manage each DB connection explicitly; rerun cross-platform tests.

## Environment limitation - PyPI DNS
Dependency installation could not reach PyPI from the development environment. No system settings touched. Local server uses the standard library. Revisit FastAPI or another production framework at deployment.

## Issue #20 - literal bold markers in chat
Observed in the live user screenshot. Added a limited paired-bold renderer with text-only DOM nodes; raw HTML stays literal. Four Node assertions verify bold, unmatched markers and HTML safety. No paid calls required. Browser visual recheck remains separate.
