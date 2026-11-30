# RegisterGuard team alignment

**Last verified:** 2026-12-01 (PR #12 exact-head review and regression gate)
**Working branch:** `integration/Ammar`
**Integration HEAD:** `6fe042c` (`origin/integration/Ammar`)
**Main base:** `origin/main` at `e715275`; release integration remains pending

This is a compact resume reference, not proof that a feature works. Re-run the
baseline commands and inspect code before relying on any entry.

## Branch and PR state

| Owner | Ref | Verified state |
| --- | --- | --- |
| Ammar | `integration/Ammar` -> `6fe042c` | Local and remote integration match; PR #11 is merged. Current review/status documentation is local and uncommitted. |
| Ammar | `origin/main` -> `e715275` | Stable base; do not edit directly. |
| Khaled | `origin/feat/khaled-data-rag` -> `bc497e3` | Historical data delivery; PR #5 merged. |
| Khaled | `origin/feat/khaled-course-matcher-rag` -> `bf3c1a1` | RG-07 source branch; PR #6 is merged into integration. |
| Khaled | `origin/fix/khaled-pre-rag-integration` -> `a954339` | PR #8 merged into integration at `c648db7`; pre-RAG coverage/grounding work is integrated. RG-08 syllabus retrieval is not included. |
| Khaled | `origin/feat/khaled-syllabus-rag` -> `7a0a4bc` | PR #9 merged into integration as `7c34e7d`. |
| Khaled | `origin/feat/khaled-rag-full-corpus` -> `53de8e1` | PR #10 merged into integration as `fe83818`; this branch includes PR #9. |
| Abdullah | `origin/feat/abdullah-agent-integration` -> `46fe613` | PR #7 merged into integration at `3b0e372`; current Agent boundary is covered by synthetic tests. |
| Abdullah | `origin/feat/abdullah-rg08-integration` -> `96cb2ca` | PR #12 targets integration and remains open/draft. Ammar submitted `REQUEST_CHANGES`; do not integrate this head. |
| Abdullah | `origin/feat/abdullah-agent` -> `c3e111a` | Older WIP branch with unreviewed/divergent Agent and demo/data changes; do not integrate silently. |
| Abdullah | `origin/feat/abdullah-agent-pr` -> `2cf3267` | Historical branch; no current integration action. |

GitHub status: PRs #9, #10, and #11 are closed and merged into
`integration/Ammar`. PR #12 is the only open PR; it is a draft with requested
changes. No GitHub Actions run exists for its head; only Devin Review reports
success.

## Verified interfaces and ownership

- `src/contracts.py` and `src/core/**` are Ammar-owned. The deterministic Core
  alone decides `eligible`, `ineligible`, `already_completed`, and `needs_review`.
- `src/knowledge/**` and `data/plan/**` are Khaled-owned. RG-07 resolves a
  reviewed course reference to a canonical seven-digit string ID. PR #8 adds
  project-approved prerequisite coverage. PRs #9 and #10 add RG-08 internal
  retrieval and the full-corpus Knowledge API.
- `src/agent/**` is Abdullah-owned. PR #7 forwards `academic_context`, uses the
  Matcher, clarifies unknown references, preserves Core status, and falls back
  safely. The Agent may explain but cannot override Core results.
- `tests/**` and `data/demo/**` are shared and must remain synthetic.
- Team PRs target `integration/Ammar`; only a reviewed release PR may target
  `main`. Ammar approves every merge.

## Compatibility findings

- Current Core/Agent boundary tests cover matched, blocked, `needs_review`,
  unknown-course clarification, full-graph fake models, and rejection of an
  Advisor claim that changes the Core status.
- The current catalog has 61 courses and 37 prerequisite relations, and PR #8
  adds explicit complete prerequisite-coverage confirmation for all 61 rows
  under project-approved sources. This is not independent university
  certification; fail-closed behavior remains tested when coverage is incomplete.
- PR #8 changed Khaled-owned data/knowledge files, Abdullah-owned Agent files,
  shared tests, and integration documentation; no Ammar-owned Core or contract
  files were changed. Do not duplicate the Matcher, Agent, or future RAG in
  Ammar-owned modules.
- PR #12 does not change Core, contracts, Knowledge, plan data, or dependencies.
  Its adapter otherwise preserves Core authority and blocks raw RG08 evidence
  from Agent state, but three exact-head probes fail: comparison wording can
  omit a second course, a preceding second course can be ignored, and an older
  checkpoint without `last_student_message_id` can replay on an empty turn.

## PR #9 and #10 integration evidence

- PR #9 delivered the single-course pilot plus metadata and PDFs for all 61
  catalog records. Its head passed 186 RG-08 and 345 full tests. The read-only
  pilot audit approved only `0114150`; 60 remained blocked by that older path.
- PR #10 added the internal full-corpus `KnowledgeAPI`, index builder and
  Abdullah handoff. Its 70-file incremental diff passed `git diff --check`,
  72 focused tests and 332 full tests. Neither PR touched Core, contracts,
  Agent, academic-plan data or the root dependency file.
- After both merges, integration passed 72 focused RG-08 tests, 5 Agent tests,
  2 interface tests, 332 full tests, compilation and the local diff check.
- The combined historical PR diff retains ten trailing-space Markdown lines
  and PDF text-diff noise. Ammar explicitly requested integration after this
  issue was reported; the exception does not mean the combined gate passed.
- The supplied evaluated index matches the API pin exactly: 61 profiles, 56
  educational courses, five limited profiles and 486 chunks. The selector hash
  also matches. Live English/Arabic internal API smoke passed with empty answers,
  non-student-facing evidence, and complete provenance.
- The local rebuild also has 486 identical chunks. Its different artifact hash
  is fully explained by `core.autocrlf=true`: eight input provenance hashes and
  60 profile metadata hashes use CRLF bytes instead of the evaluated LF bytes.
  Replacing only those embedded hash values reproduces the evaluated bytes.

## Current blockers and next action

- Khaled: exact evaluated index is provisioned and its rebuild mismatch is
  explained. Source authorization and independent semantic review remain.
- Abdullah: fix PR #12 compound/comparison detection and legacy-checkpoint
  replay, add Arabic/English and pre-existing-checkpoint regressions, and keep
  the PR draft until Ammar re-reviews the new exact head.
- RG-08 remains an internal engineering integration. Source permissions,
  independent human evidence review and a blind benchmark remain release gates.
- UI technology and ownership are undecided; no UI implementation is authorized.
- A final release audit and release PR to `main` are still pending.

Next integration task: re-review Abdullah's corrected PR #12. Do not merge the
current `96cb2ca` head.

## Verification and workflow assets

- Baseline checks: `git status --short --branch`, `git branch -vv`,
  `git fetch origin --prune`, `git log --oneline --decorate --graph --all -15`,
  `git diff --name-status origin/main...HEAD`.
- Current integration full suite: `rtk pytest -q` -> 332 passed on `6fe042c`.
- PR #12 exact head: 215 focused and 404 full tests passed; compile, diff-check,
  isolated dependency check, and merge-tree simulation passed. These suites do
  not cover the three reproduced blockers.
- Focused API/pipeline suite: 47 passed. The current PR #12 adapter first failed
  closed on `generation_unavailable`; after local Ollama startup, the same real
  evaluated-index case returned the fixed safe `review_required` projection
  without exposing evidence. Live DeepSeek was not run.
- Project-local skills used: `registerguard-alignment` and
  `registerguard-regression`; no skill files changed.
- GitHub connector was used for PR metadata, reviews and merges. No new MCP
  configuration was made.

**Integration status:** PRs #9, #10, and #11 are MERGED into
`integration/Ammar`; PR #12 is **NOT MERGED**.
**DO NOT MERGE PR #12 OR MERGE TO `main` YET**: Agent routing blockers, Core
issues, source review, UI decisions, and release audit remain open.
