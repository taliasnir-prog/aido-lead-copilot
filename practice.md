# Working practice
For every ticket:
1. Read the issue and confirm it fits spec.md.
2. Plan changes and files; obtain approval.
3. Create a branch named for the issue (e.g. 1-lead-summary).
4. Make the smallest change that meets the acceptance criteria.
5. Run unit/integration tests; run evals when prompt, model, or tools change. Record pass rate and, for a live model, token usage.
6. Update documentation and architecture decisions when needed.
7. Commit with issue number.
8. Open a PR with evidence; review and merge only when checks pass.

Never commit credentials, real lead data, or push feature changes directly to main. No deployment.
