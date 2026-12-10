# RegisterGuard team alignment

**Last verified:** 2026-12-04 (AM-30 documentation cleanup)
**Working branch:** `feat/ammar-doc-cleanup`
**Runtime verification baseline:** `209a86f` (`origin/main` backend baseline)
**Main base:** `origin/main` at `209a86f`; backend integration is merged for internal engineering

The branch/PR entries below are historical coordination records. The current
remote refs and the roadmap are authoritative for present work.

This is a compact resume reference, not proof that a feature works. Re-run the
baseline commands and inspect code before relying on any entry.

## Branch and PR state

| Owner | Ref | Verified state |
| --- | --- | --- |
| Ammar | `origin/integration/Ammar` -> `cab75e0` | PR #14 and the AM-28 coordination update are merged; the branch is the verified backend source for main. |
| Ammar | `origin/main` -> `209a86f` | Backend release PR #15 and later documentation/settings updates are merged; exact main-tree regression and compilation pass. Do not edit main directly. |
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

GitHub status at the last integration review: PR #12 was closed and merged
into `integration/Ammar` as `d2fa01e`; PR #13 was a documentation-only
frontend handoff; PR #14 was closed and merged into `integration/Ammar` as
`8a80d1b`; PR #15 was closed and merged into `main` as `f3ca81e5`. Later
main commits brought the current remote baseline to `209a86f`. PR #14 had
Devin Review success, no GitHub Actions run, and no completed independent
human evidence review.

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

## Frontend direction (verified 2026-12-11)

- React + TypeScript + Vite and React Router are the approved foundation direction. Styling is still open for the FE-AM-02 comparison of CSS Modules with Tailwind and shadcn/ui.
- Frontend ownership is Ammar shared architecture/design system/router/mock client/S03/S10/integration/approved adapter; Khaled S01/S02/S08; Abdullah S04/S05/S09; Mohammad S06/S07. This does not change Python ownership.
- All four owners can begin independent design planning from `docs/frontend/`. Mock development uses synthetic DEMO data and in-memory student state without backend calls. It is not blocked on RG08 evidence gates.
- Live backend integration and student-facing release remain separate gates. The Core alone decides eligibility; raw RG08 evidence and internal Agent state stay host-side.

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

## Current blockers and next action

- Khaled: source authorization/redistribution rights, independent semantic
  review, independently authored held-out evaluation, and complete artifact
  reproducibility remain unresolved after PR #14. The technical handoff records
  these limitations honestly; no student-facing release is approved.
- Abdullah: PR #12 and the frontend-safe output handoff are integrated. The
  direct live KnowledgeAPI and adapter smoke passes; a controlled synthetic
  DeepSeek graph smoke also ran after the local key was configured.
- RG-08 remains an internal engineering integration. Source permissions,
  independent human evidence review and a blind benchmark remain release gates.
- No frontend code exists. FE-AM-01 is complete; FE-AM-02 design and styling comparison is next. Live transport and adapter decisions remain for FE-AM-08/09.
- A final release audit and release PR to `main` are still pending.

Next integration task: keep the backend internal-only and proceed with the
approved FE-AM mock/design sequence. Defer live transport until FE-AM-08/09.
Do not expose RG08 candidate evidence or treat this merge as official
registration approval.
Do not expose candidate evidence to students.

## Verification and workflow assets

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

**Integration status:** PRs #9, #10, #11, #12, and #14 are MERGED into
`integration/Ammar`; PR #13 remains open/draft on GitHub but its documentation
is present in the baseline; PR #15 is MERGED into `main` as `f3ca81e5`. The
backend is **INTERNAL ENGINEERING READY**. Independent human evidence review,
independent held-out evidence, source-rights verification, and full DeepSeek
smoke remain limitations for any future student-facing release.
