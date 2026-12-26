# RegisterGuard QA report

Commit `de1343cffc4fe9f65a2e2d5f9ba894f9a03fd640`
Input fingerprint `3dd49b225f622c195409a3e38255895c81fb6fd14140489931ba95ee109d5f7c`

| Check | Result | Counts |
|---|---|---|
| qa | PASS | {'tests': 36, 'failures': 0, 'errors': 0, 'skipped': 0} |
| core | PASS | {'tests': 134, 'failures': 0, 'errors': 0, 'skipped': 0} |
| integration | PASS | {'tests': 90, 'failures': 0, 'errors': 0, 'skipped': 0} |
| python-full | PASS | {'tests': 1237, 'failures': 0, 'errors': 0, 'skipped': 0} |
| frontend-unit | PASS | {'passed': 97} |
| frontend-lint | PASS | — |
| frontend-types | PASS | — |
| frontend-build | PASS | — |

Catalog: 61 courses, 37 relationships.
Structural issues: 0.
Core and integration suites overlap with python-full. Do not add their counts.
See [SOURCE_REVIEW.md](SOURCE_REVIEW.md) for the academic review queue. Local raw evidence and logs are in `.pytest_cache/registerguard-qa/`.

## Open gates

- Academic source support and independent reviewer sign-off remain BLOCKED.
- Browser acceptance: {'status': 'PASS', 'exit_code': 0}. Live provider and pinned Knowledge runtime remain NOT_RUN.
- Automated source references establish linkage only. Academic approval remains with the owners.
- No release approval is implied. Review failed test node IDs in the local JUnit files.

## Self-audit findings

The 36 QA tests include the original 31 distinct synthetic scenarios, three
inventory/structure/alternative checks and two runner regression tests. All
Python and frontend test counts are from this run. Core and integration are
subsets of the 1237-test full Python suite.

System `python3` lacks pytest. Its Python stages are classified BLOCKED with
no test counts. A dedicated `.venv` was installed from the declared requirements
and passed all 36 QA tests. The user subsequently ran the complete workflow
from that environment with all nine checks passing and zero exit codes.

The frontend failures reproduced as four test timeouts in Landing and Planner
under the default 15 workers. The same 97 tests passed with two workers, which
the runner now uses. No frontend test or product file was changed.

The earlier browser result was absent from stdout because the runner did not
print it. It is now printed, and local server and browser logs are retained.
This run passed the actual Chrome browser regression.
