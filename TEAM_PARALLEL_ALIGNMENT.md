# RegisterGuard team alignment

**Last verified:** 2026-12-14 (AM-51 Catalog provenance and PR #25 review)
**Working branch:** `integration/Ammar`
**Integration implementation commit:** `d6972e0` (`origin/integration/Ammar`)
**Main base:** `origin/main` at `209a86f`

This current snapshot supersedes older entries below. Re-run the baseline
commands before relying on its state.

## Current branch and PR state

| Owner | Ref | Verified state |
| --- | --- | --- |
| Ammar | `origin/integration/Ammar` contains implementation commit `d6972e0` | AM-51 Catalog provenance code and contract review are pushed here; `main` was not changed. |
| Ammar | `origin/main` -> `209a86f` | Release branch remains unchanged. |
| Khaled | `origin/feat/khaled-mvp-knowledge-integration` -> `1df6d2f` | After `d6972e0`, PR #25 was open Draft, 7 commits ahead/1 behind, and GitHub reported `mergeable: false`. Its body still reports the old zero-behind state at `0760c61`. Refresh the compare after later target changes. |
| Abdullah | `origin/feat/abdullah-am51-agent-integration` -> `148d373` | PR #26 is closed and merged into integration at `9cd6991`; its eight-file Agent preparation is present in the target. |

PR #25 changes 24 files across Khaled's plan/Knowledge/evaluation/source
review, ApprovedSources, and documentation, plus shared `src/contracts.py`,
`src/core/catalog.py`, and `tests/test_web_api.py`. The current integration
commit overlaps those three shared files; Khaled must sync before PR #25 can
be reviewed again. The PR has no GitHub Actions runs or commit status checks.
Its description reports 601 Python tests and 69 frontend tests passed; those
PR-head checks were not rerun on integration.

## Current contract and compatibility findings

- Core remains the only eligibility authority. English title and classification
  are optional paired display metadata; a bad or incomplete sidecar yields
  Arabic-only output and does not make the Catalog or eligibility rules fail.
- The PR #25 title sidecar and review matrix each have 61 rows/unique IDs, all
  four classifications, and zero title/classification tuple differences.
- AM-51 tests: focused Catalog/API suite 14 passed; full Python suite 532 passed
  and 15 skipped. All skips are PR #25-dependent Agent tests missing
  `src.knowledge.rg08_evidence_validation` on integration. Compileall and diff
  checks passed. Frontend tests were not rerun because AM-51 changed no frontend
  files; the 69-test result belongs to PR #25's author report.
- Ammar approved the target Advisor request shape with per-invocation optional
  Catalog course context and the response shape with optional, allowlisted
  `approved_sources` only after three server-side approval gates. Public
  course-context/citation transport is not implemented or enabled yet; S08
  keeps its fixed review/unavailable output.
- PR #25 remains **DO NOT MERGE YET**: source-use rights, independent academic
  review, held-out evaluation, six hash conflicts, four incomplete legacy
  records, and stale `0420134` metadata fingerprint remain unresolved. UI
  provenance display agreement and final joint API/Agent/UI checks remain open.
- AM-51 used `registerguard-engineering` and `registerguard-alignment`; no skill
  files changed. GitHub connector verified PR metadata, review history, compare
  state, workflow runs, and statuses. No branch, worktree, or extra Desktop
  folder was created.

## Historical branch and PR state (verified 2026-12-04; superseded)

| Owner | Ref | Verified state |
| --- | --- | --- |
| Ammar | `origin/integration/Ammar` -> `cab75e0` | PR #14 and the AM-28 coordination update are merged; the branch is the verified backend source for main. |
| Ammar | `origin/main` -> `f3ca81e5` | PR #15 is merged; exact main-tree regression and compilation pass. Do not edit main directly. |
| Khaled | `origin/feat/khaled-data-rag` -> `bc497e3` | Historical data delivery; PR #5 merged. |
| Khaled | `origin/feat/khaled-course-matcher-rag` -> `bf3c1a1` | RG-07 source branch; PR #6 is merged into integration. |
| Khaled | `origin/fix/khaled-pre-rag-integration` -> `a954339` | PR #8 merged into integration at `c648db7`; pre-RAG coverage/grounding work is integrated. RG-08 syllabus retrieval is not included. |
| Khaled | `origin/feat/khaled-syllabus-rag` -> `7a0a4bc` | PR #9 merged into integration as `7c34e7d`. |
| Khaled | `origin/feat/khaled-rag-full-corpus` -> `53de8e1` | PR #10 merged into integration as `fe83818`; this branch includes PR #9. |
| Khaled | `origin/feat/khaled-final-rg08` -> `009ac0e` | PR #14 reviewed and merged into `integration/Ammar` as `8a80d1b`; student-facing evidence remains disabled. |
| Abdullah | `origin/feat/abdullah-agent-integration` -> `46fe613` | PR #7 merged into integration at `3b0e372`; current Agent boundary is covered by synthetic tests. |
| Abdullah | `origin/feat/abdullah-rg08-integration` -> `b55ce97` | PR #12 was reviewed and merged into integration as `d2fa01e`; Abdullah should sync before further Agent work. |
| Abdullah | `origin/feat/abdullah-rg08-runtime-validation` -> `12ff15a` | PR #13 is open/draft, targets `integration/Ammar`, and changes only `src/agent/FRONTEND_OUTPUT_HANDOFF.md`; the commit is locally cherry-picked as `1a874a1`. |
| Abdullah | `origin/feat/abdullah-agent` -> `c3e111a` | Older WIP branch with unreviewed/divergent Agent and demo/data changes; do not integrate silently. |
| Abdullah | `origin/feat/abdullah-agent-pr` -> `2cf3267` | Historical branch; no current integration action. |

GitHub status: PR #12 is closed and merged into `integration/Ammar` as
`d2fa01e`; PR #13 remains open/draft; PR #14 is closed and merged into
`integration/Ammar` as `8a80d1b`; PR #15 is closed and merged into `main` as
`f3ca81e5`. PR #14 had Devin Review success, no GitHub Actions run, and no
completed independent human evidence review.

## Historical verified interfaces and ownership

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

## Historical compatibility findings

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
  Its merged adapter preserves Core authority and blocks raw RG08 evidence
  from Agent state. The comparison and checkpoint regressions pass at the
  merged head. AM-22 now adds a stable `academic_context` condition code and
  prevents unreviewed completed prerequisite records from satisfying a rule.
- PR #13 changes only Abdullah-owned documentation. Its handoff matches the
  current `AuditRequest`/`AuditReport` and `AdvisorState` boundaries, documents
  fresh-Core requirements and safe RG08 projection, and adds no runtime
  behavior or dependency. Exact PR diff check passed; local full regression
  after cherry-pick is 499 passed.
- Live RG08 boundary smoke after PR #14 passed for `0114150`, `0142492`, and
  `0142490`; the Agent adapter returned `review_required`, `delegate_core`, and
  `limited_profile`, with empty public answers and no evidence exposure. Full
  DeepSeek graph routing is NOT RUN because `DEEPSEEK_API_KEY` is absent.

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

## Historical blockers and next action (2026-12-04)

- Khaled: source authorization/redistribution rights, independent semantic
  review, independently authored held-out evaluation, and complete artifact
  reproducibility remain unresolved after PR #14. The technical handoff records
  these limitations honestly; no student-facing release is approved.
- Abdullah: PR #12 and PR #13 are integrated. The direct live KnowledgeAPI and
  adapter smoke passes; sync the feature branch and run the full DeepSeek graph
  smoke only when a controlled credential is available.
- RG-08 remains an internal engineering integration. Source permissions,
  independent human evidence review and a blind benchmark remain release gates.
- UI technology and ownership are undecided; no UI implementation is authorized.
- A final release audit and release PR to `main` are still pending.

Next integration task: keep the backend internal-only and begin frontend work
when Ammar chooses the technology, owner, and transport. Do not expose RG08
candidate evidence or treat this merge as official registration approval.
Do not expose candidate evidence to students.

## Historical verification and workflow assets (through 2026-12-04)

- Baseline checks: `git status --short --branch`, `git branch -vv`,
  `git fetch origin --prune`, `git log --oneline --decorate --graph --all -15`,
  `git diff --name-status origin/main...HEAD`.
- Current merged integration full suite: `rtk python -m pytest -q` -> 507 passed
  on exact remote tree `8a80d1b`; interface 3, special rules 32, matcher 30,
  Agent integration 5, RG08 focused 55, compileall PASS.
- Direct live KnowledgeAPI/Agent-adapter smoke after PR #14: PASS for 3 cases;
  full DeepSeek graph smoke: NOT RUN (`DEEPSEEK_API_KEY` absent).
- AM-23 focused Core/special/interface/Agent suite: 122 passed; malformed and
  unknown input, academic-context, and placement boundary regressions are
  included.
- Focused API/pipeline suite: 47 passed. The current PR #12 adapter first failed
  closed on `generation_unavailable`; after local Ollama startup, the same real
  evaluated-index case returned the fixed safe `review_required` projection
  without exposing evidence. Live DeepSeek was not run.
- Project-local skills used: `registerguard-alignment` and
  `registerguard-regression`; no skill files changed.
- GitHub connector was used for PR metadata, reviews and merges. No new MCP
  configuration was made.

**Historical integration status (through 2026-12-04):** PRs #9, #10, #11, #12, and #14 are MERGED into
`integration/Ammar`; PR #13 remains open/draft on GitHub but its documentation
is present in the baseline; PR #15 is MERGED into `main` as `f3ca81e5`. The
backend is **INTERNAL ENGINEERING READY**. Independent human evidence review,
independent held-out evidence, source-rights verification, and full DeepSeek
smoke remain limitations for any future student-facing release.
