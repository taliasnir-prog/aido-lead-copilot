# Working practice

For every ticket:

1. Read the issue and confirm it fits spec.md. Search open and closed Issues, KNOWN_ISSUES.md, LESSONS_LEARNED.md and runbook.md to avoid duplicating work.
2. Classify the work (task, bug, feature, improvement, documentation, test, eval); link it to its parent and project board. Define acceptance criteria and move it to In Progress when work starts.
3. Plan changes and files; obtain approval. Create a branch named for the issue (e.g. 1-lead-summary).
4. Make the smallest change that meets the acceptance criteria. For a recurring issue, confirm the previous cause and try the documented solution only if applicable.
5. Run unit/integration tests and relevant regression checks; run evals when prompt, model, or tools change. Record pass rate and, for a live model, token usage. Add a regression test when a reproducible software bug permits it; document exceptions.
6. Update related documentation, architecture decisions and incident notes. For a resolved bug, capture symptom, cause, solution, files/config changed, verification, prevention and evidence. Put durable knowledge in KNOWN_ISSUES.md or LESSONS_LEARNED.md; link to the issue rather than duplicate details.
7. Commit with issue number. Open a PR with evidence; review and merge only when checks pass.
8. Close the issue and mark Done only after acceptance criteria are verified. If a problem recurs, reference the prior issue and open a new incident (or reopen the original when it was not actually resolved). Keep historical records.

Never commit credentials, real lead data, or push feature changes directly to main. No deployment. This workflow is a reusable default for future projects; adapt only with explicit approval.
