# Lessons learned

## Assignment 8 engineering record

These task records were added retrospectively when the original work was already complete. The new documentation work is tracked separately in #6.

| Parent | Completed work | Evidence |
| --- | --- | --- |
| #1 Design | Requirements and acceptance criteria | [#8](https://github.com/taliasnir-prog/aido-lead-copilot/issues/8), spec.md |
| #1 Design | Deterministic local prototype | [#13](https://github.com/taliasnir-prog/aido-lead-copilot/issues/13), lead_copilot.py |
| #2 Place | Architecture and planned hosting | [#12](https://github.com/taliasnir-prog/aido-lead-copilot/issues/12), architecture.md |
| #3 Manage | Branch, PR and main protection | [#9](https://github.com/taliasnir-prog/aido-lead-copilot/issues/9), PR #5 |
| #3 Manage | Resolve connector write access | [#10](https://github.com/taliasnir-prog/aido-lead-copilot/issues/10), KNOWN_ISSUES.md |
| #4 Test/Eval | Unit and integration checks | [#11](https://github.com/taliasnir-prog/aido-lead-copilot/issues/11), 9/9 passing |
| #4 Test/Eval | Offline evaluation baseline | [#7](https://github.com/taliasnir-prog/aido-lead-copilot/issues/7), 30/30 passing |

## Reusable lessons
- Verify repository-specific access early. Never broaden privileges just to unblock a workflow.
- Keep task acceptance evidence with the issue, not only in chat. Search history before repeating work.
- Preserve the baseline and rerun checks after changes. A past pass is not proof that current code works.
- Distinguish a deterministic offline evaluation from live-model quality. The latter remains outside this assignment.
- Use a feature branch and PR, even for documentation. CI passed on the initial PR and main; main protection was added after that initial merge.
- Record only verified observations. Label retrospective history as such, and leave unverified work open.

## Local chat upgrade - 2026-12-25
See docs/local-chat-upgrade.md for evidence and issue IDs. Verify actual live-model behavior separately from deterministic and mocked tests; a working API adapter is not itself evidence of real model quality. No deployment. On Windows, close SQLite connections explicitly. Do not bypass network restrictions to install an optional dependency.
