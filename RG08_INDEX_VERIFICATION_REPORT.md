# RG08 Index Verification Report

> **Historical verification record (2026-11-27):** Its environment, provider and model observations describe the pre-AM-81 setup. They are not current runtime instructions or fallbacks. For current provider and release status, see [the Luna migration plan](docs/architecture/OPENAI_MIGRATION_PLAN_LUNA.md).

**Date:** 2026-11-27 (Asia/Amman)

**Branch:** `integration/Ammar` at `fe83818`, matching `origin/integration/Ammar`

**Purpose:** Internal RG08 integration verification only. This is not student-facing approval.

## 1. Repository and branch status — PASS

- `git fetch origin --prune` succeeded.
- Local and remote `integration/Ammar` both point to `fe83818`.
- Khaled's PRs #9 and #10 are already integrated.
- Pre-existing uncommitted edits in `AMMAR_CODEX_ROADMAP.md` and
  `TEAM_PARALLEL_ALIGNMENT.md` were preserved.
- No Core, Agent, Knowledge, catalog, contract, dependency, commit, push, merge,
  rebase, or reset operation was performed by this task.

## 2. Handoff package inspection — PASS / BLOCKED

- **PASS:** `RG08_Team_Index.zip` contained `manifest.json`,
  `rg08_full_index.json`, and the three current RG08 handoff documents.
- **PASS:** The three supplied Markdown files are text-identical to the copies
  already integrated under `data/knowledge/` and `docs/`; only LF/CRLF bytes
  differ. Existing tracked files were not overwritten.
- **PASS:** The package and extracted files were moved outside Git and OneDrive
  to `C:\Users\ammar\RG08_Backups\RG08_Evaluated_Index_20261127`.
- **BLOCKED:** `RG08_Final_Handoff_20261127_163319.zip` was not found. The
  `files.zip` in Downloads contains only `Task1.py`, `Task2.py`, and `Task3.py`
  and is unrelated, so it was left untouched.

## 3. Exact index and pipeline verification — PASS

| Check | Verified result |
| --- | --- |
| Evaluated index SHA-256 | `5112242e7dc452d3239be330b273cc9d1fb3d9266a71c6e7c19a877c9c8628bf` |
| Retrieval selector SHA-256 | `57c5aed241d3daa77b44d0520521a69aa3e241d8255b7f0fc326b8eb1d400c7d` |
| `KnowledgeAPI` pins | Exact match for both hashes |
| Schema | `rg08_full_index_v1`; `student_facing=false` |
| Course profiles | 61 |
| Educational courses | 56 |
| Limited profiles | 5: `0142451`, `0142453`, `0142490`, `0142491`, `0142492` |
| Indexed chunks | 486, with no duplicate/orphan/cross-course chunk IDs |
| PyMuPDF recorded by index | 1.28.2 |

The repository's `check(index)` structural gate passed. The pinned hashes were
not changed.

## 4. Rebuild mismatch investigation — PASS

The supplied evaluated index and a new local rebuild were preserved separately:

- Evaluated: `C:\Users\ammar\RG08_Backups\RG08_Evaluated_Index_20261127\rg08_full_index.json`
- Rebuild: `C:\Users\ammar\RG08_Backups\RG08_Local_Rebuild_20261127.json`
- Rebuild SHA-256: `33a45ecde0c581ca687ea8d60561995cbaa78b4e7321f854d660bb5796f27c2c`

Confirmed root cause: line-ending conversion changes raw-byte hashes embedded in
the index. This checkout has `core.autocrlf=true`. Compared with the evaluated
artifact, the rebuild differs only in:

- eight of nine `provenance.input_sha256` values; and
- `course_profiles[*].metadata_sha256` for 60 profiles (all except `0420134`).

The evaluated build used LF bytes for those eight inputs and 60 metadata files;
the current Windows checkout uses CRLF. `data/plan/prerequisites.csv` and profile
`0420134` already match the evaluated raw bytes. All 486 chunks, chunk IDs,
extracted text, ordering, course coverage, and every other profile field are
identical. Replacing only the affected raw-byte hash fields makes the rebuilt
JSON byte-for-byte identical to the evaluated index and reproduces the pinned
SHA-256. The difference is therefore metadata/provenance-only and caused by
line endings, not PDF extraction or educational content.

## 5. Environment and dependency verification — PASS

- **PASS:** Python 3.11.8.
- **PASS:** An ignored project `.venv` was created with the existing
  `requirements.txt`, `requirements-rg08.txt`, and documented Sentence
  Transformers range.
- **PASS:** PyMuPDF 1.28.2, matching the evaluated environment.
- **PASS:** Sentence Transformers 5.7.0.
- **PASS:** `intfloat/multilingual-e5-small` downloaded and loaded locally;
  embedding dimension is 384.
- **PASS:** Ollama 0.40.3 is installed and `qwen3:4b` was pulled locally.
- **PASS:** `.venv\Scripts\python.exe -m pip check` reports no broken
  requirements.
- **INFORMATIONAL:** Global `python -m pip check` still reports unrelated
  protobuf, pytest, and Pillow conflicts from other installed applications;
  use the clean project `.venv` instead.

No repository dependency file was changed.

## 6. Verified local index path — PASS

`RG08_INDEX` was set as a user environment variable to:

```text
C:\Users\ammar\RG08_Backups\RG08_Evaluated_Index_20261127\rg08_full_index.json
```

Open a new terminal before relying on the persistent variable. A current shell
can set it explicitly with:

```powershell
$env:RG08_INDEX = 'C:\Users\ammar\RG08_Backups\RG08_Evaluated_Index_20261127\rg08_full_index.json'
```

## 7. KnowledgeAPI validation — PASS

Focused tests:

```text
python -m pytest -q tests/test_rg08_api.py tests/test_rg08_retrieval_first_probe.py
47 passed in 0.43s
```

Live checks using the exact index and local models:

| Case | Result |
| --- | --- |
| English educational question | `evidence_review_pending`, 3 internal evidence items |
| Arabic educational question | `evidence_review_pending`, 2 internal evidence items |
| Unsupported sourdough question | `no_supported_evidence` |
| Missing index | `no_index` |
| Rebuilt index with wrong hash | `invalid_index` |
| Invalid ID | `invalid_course_id` |
| Unknown course | `unknown_course` |
| Limited course `0142490` | `profile_only` |
| Prerequisite/registration question | `core_only` |
| Current logistics question | `unsupported_logistics` |
| Simulated Ollama outage | `generation_unavailable` (focused test) |

Every response kept `answer=""`, `student_facing=false`, and
`semantic_entailment_verified=false`. Returned evidence preserved the pinned
course/chunk/source/page/hash/scope fields, exact quote/source context, and
`score=null`. Evidence candidates were not treated as approved answers.

## 8. Regression results — PASS

- `.venv\Scripts\python.exe -m pytest -q` — **332 passed in 8.87s**.
- `python -m compileall -q src tests` — **PASS**.

## 9. Abdullah integration readiness — PASS for handoff / BLOCKED for completion

Use:

```python
import os
from src.knowledge.rg08_api import KnowledgeAPI

knowledge = KnowledgeAPI(os.environ["RG08_INDEX"])
```

Abdullah's adapter must resolve course references through RG07, send educational
content questions to `KnowledgeAPI`, and send eligibility, prerequisite,
registration, credit, and approval decisions to the deterministic Core. It must
never expose raw evidence when `student_facing` is false and must fail closed for
missing index, invalid index, retrieval/generation failure, unknown statuses, or
unsupported/mixed questions.

Required synthetic Agent tests remain: matched/ambiguous/not-found course,
Core delegation, limited profile, unsupported and mixed requests, missing and
invalid index, Ollama unavailable, unknown API status, and evidence
non-disclosure. No Agent-owned file was changed here.

## 10. Remaining blockers and release restrictions — BLOCKED

- The named final handoff ZIP is missing, although the exact evaluated index and
  current handoff documents were present in `RG08_Team_Index.zip`.
- Abdullah's Agent adapter and its synthetic non-disclosure tests are not yet
  implemented/reviewed.
- Source redistribution authorization, independent evidence review, blind
  semantic evaluation, UI non-disclosure review, and final release audit remain
  open.
- Model weights outside the index/selector pins may change over time.
- RG08 remains internal engineering integration only. It is not approved for
  student-facing answers or release to `main`.

**Decision: DO NOT MERGE TO `main` YET.**
