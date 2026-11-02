# Contributing

Work on one approved task in a feature branch. Do not edit `main`, another
contributor's branch, or files owned by another contributor without explicit
coordination.

## Pull request targets

- Team feature PR: target `integration/Ammar`.
- Reviewed integration/release PR: target `main` only after the merge gate is
  complete and Ammar approves it.

Before opening or updating a PR:

```powershell
git fetch origin --prune
git status --short --branch
git diff --name-status origin/main...HEAD
python -m pytest -q
```

Describe the input, processing, output, ownership, contract changes, exact test
results, and any remaining blocker. Shared contracts in `src/contracts.py` are
an integration boundary. Contract or dependency changes require coordination
with the affected owners.

Keep all course IDs as seven-character strings. Only the deterministic Core
may set eligibility. Unknown, ambiguous, incomplete, or unreviewed information
must remain `needs_review`; the Agent and RAG may coordinate or explain but
must not replace a Core decision.
