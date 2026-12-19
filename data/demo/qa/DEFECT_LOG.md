# QA defect log

No confirmed product defects in the final automated run.

| Finding | Status | Owner and next action |
|---|---|---|
| Independent academic source comparison | BLOCKED | Khaled and academic reviewer to verify the source queue. Ammar reviews any Core rule changes. |
| Live provider and pinned Knowledge acceptance | NOT_RUN | Agent and Knowledge owners to provide authorized runtime and run joint acceptance. |
| Frontend test timeouts under 15 workers | Resolved in QA runner | Landing and Planner timed out at five seconds. The same 97 tests passed with two workers. Existing tests were unchanged. |
| Missing pytest in system Python | BLOCKED environment | Use the isolated Python setup in README.md. The runner now suppresses stale counts. |
| Browser result absent from console | Resolved in QA runner | Browser status is printed and local logs are retained. |
| Shared dependency path was read-only | Resolved locally | QA copied existing dependencies into the isolated worktree and reran checks. |

Do not release based on automated checks alone. Record reproducible failures
with test IDs, sanitized evidence, severity and owner before assigning a product defect.
