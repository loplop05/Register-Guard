# RegisterGuard QA workflow

Run from the repository root with Python 3.11 and the dependencies in `requirements.txt`.
For a clean checkout, create an isolated environment and install the declared dependencies:

```sh
python3.11 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt -r requirements-rg08.txt
npm ci --prefix frontend
.venv/bin/python -m tests.qa --fresh --browser
```

This setup was verified in the QA worktree with its own `.venv`, Python 3.11.16,
pytest 9.2.0, and `npm ci` from the frontend lockfile. The 36 QA tests passed
in that environment. System `python3` without pytest reports Python stages as
BLOCKED. Run QA through `.venv/bin/python` to select the installed dependencies.

For later runs, use `.venv/bin/python -m tests.qa`. Add `--browser` when Chrome
and the local server ports are available. Use `--fresh` to rerun every stage.

Frontend checks need the dependencies from `frontend/package-lock.json`. The optional browser
run needs Chrome (`CHROME_BIN` can override its path), Node, and free ports 8000 and 5175.
It starts and stops local servers. No provider credentials are needed.

Results, JUnit XML, the source review queue, and the defect log are written under
`.pytest_cache/registerguard-qa/`. Use `--output PATH` for another location. A successful
Python stage is reused only when the commit, relevant input files and Python environment
fingerprint match. Frontend checks run again because installed packages can change.
Each executed stage writes a local `.log` file there. The frontend unit run uses
two Vitest workers to avoid observed five-second test timeouts under full worker load.
The command exits nonzero for failed or blocked automated checks. Academic review remains
open even when automated checks pass.

`cases.json` contains synthetic student inputs and expected project outcomes. Each row has
an ID, course ID, completed IDs, context, expected status and project rule reference.
The expectations use `data/plan/prerequisites.csv` and `data/plan/academic_rules.json`.
For example, 0142433 requires 0142334. Missing placement facts for 0125130 require review.
These references establish project provenance. Independent source verification and academic
approval require the responsible reviewers.

## Coverage map

| Requirement | Checks |
|---|---|
| RG-03 IDs, names, categories, duplicates, relationships | `tests.qa.catalog_audit`, `test_academic_coverage.py` |
| RG-03 academic source support | Generated `catalog.json` review queue, pending owner review |
| RG-13 status and special rules | `test_ground_truth.py`, `test_special_rules.py`, `test_core_safety_review.py` |
| RG-13 matching, alternatives, Agent and API | `test_course_matcher.py`, `test_advisor_product.py`, `test_agent_integration.py`, `test_rg08_api.py`, `test_web_api.py` |
| RG-14 source and output boundaries | `test_rg08_evidence_validation.py`, `test_rg08_source_verification.py`, `test_agent_am51_grounded_review.py` |
| RG-14 UI and navigation | Frontend unit tests and optional CourseTree browser regression |

The automated source checks validate references and response boundaries. The review queue
records which source claims still need independent comparison with the authorized documents.

Review defects with the owning team. Never include private evidence or real student records
in reports. Live provider and restricted Knowledge acceptance require their authorized runtime
and separate approval. No release flag is changed by this workflow.
