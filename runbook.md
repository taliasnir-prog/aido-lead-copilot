# Local runbook (no deployment)
- Test fails: inspect the named test, fix the related issue in a branch, rerun.
- Eval regression: inspect failing case, check tool and expected facts; revert if needed.
- Invalid input: use YYYY-MM-DD and supported commands.
- Potential credential exposure: stop, rotate immediately, remove from history, open an issue.
- CI failure: review workflow logs; do not merge while red.
Deployment/production operations are excluded.
