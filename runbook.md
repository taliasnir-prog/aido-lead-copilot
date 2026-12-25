# Local runbook (no deployment)

Before troubleshooting, search GitHub Issues (including closed), KNOWN_ISSUES.md and LESSONS_LEARNED.md. Match the symptom and confirm the cause before applying a previous fix.

| Symptom | Action | Verification |
| --- | --- | --- |
| Connector cannot write to the new repository | Follow the scoped access procedure in KNOWN_ISSUES.md; ask owner before changing access. | Read repository and complete approved write on a feature branch. |
| Test fails | Inspect the named test, reproduce, fix in a branch, add a regression case where possible. | Run relevant tests and full suite. |
| Eval regression | Inspect failing case, check tool and expected facts; revert if needed. | Rerun offline evals and compare baseline. |
| Invalid input | Use YYYY-MM-DD and supported commands. | Run invalid-input test. |
| Potential credential exposure | Stop and notify owner; rotate exposed credential with approval, investigate and plan history cleanup. Never copy the secret into an issue. | Verify revoke/rotation and absence of secret in shared content. |
| CI failure | Review workflow logs; do not merge while red. | Required checks pass on PR. |

Record the issue, cause, fix and evidence. If a prior fix no longer works, escalate and document the difference rather than repeatedly applying it. Deployment/production operations are excluded.

## Local chat troubleshooting (2026-12-25)
- Demo badge is expected until live mode, key and model are configured. A provider error is not replaced with a fabricated answer.
- If the live API fails, check account billing, correct model ID, network access, and key locally; never print credentials.
- If port 8000 is occupied, choose another local PORT; do not bind publicly.
- SQLite cleanup on Windows: close all connections explicitly; rerun tests.
- Provider spend: local attempt cap is not a dollar cap. Review provider limits before paid runs. Failed turns can incur unknown partial usage.
