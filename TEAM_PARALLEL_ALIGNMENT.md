# RegisterGuard team alignment

**Last verified:** 2026-12-16 (AM-74 Knowledge readiness update)
**Working branch:** `integration/Ammar` at `d380ef8` (synced with origin)
**Release branch:** `origin/main` at `209a86f` (Integration is not promoted)
**Open pull requests:** none in `loplop05/Register-Guard`

This is the current team snapshot. Older checkpoints below are historical and
must not be used as the present state without a fresh GitHub/Git check.

## Current branch and PR state

| Owner / work | Verified state |
| --- | --- |
| Ammar / Integration | `integration/Ammar` and `origin/integration/Ammar` are synced at `d380ef8`; the working tree was clean before this task. |
| `main` | `origin/main` remains `209a86f`; no release promotion has occurred. |
| PR #32 | Abdullah's Agent routing remediation is merged at `c18d373`; Khaled's AM-74 Knowledge readiness report is documented in [the PR comment](https://github.com/loplop05/Register-Guard/pull/32#issuecomment-7750503890). |
| PR #33 | Khaled's J02 selector remediation is merged at `0f59cfa`; the production KnowledgeAPI uses the reviewed active selector, with the original index retained. |
| PR #34 | CourseTree interaction fix is merged at `b0b2bae`; Khaled reports Edge interaction success, while keyboard automation still has a checkbox-focus limitation. |
| PR #35 | K1-K4 documentation and source-register updates are merged at `ed306da`; no runtime code changed in this PR. |

## Current runtime and acceptance state

- Khaled reports the authorized Knowledge environment ready on `d380ef8`:
  Python 3.11.15, `sentence-transformers` 5.7.0, local E5 with 486 x 384
  embeddings, Ollama 0.40.22 serving `qwen3:4b`, and `pip check` passing.
  Catalog API returned 61/61 courses. Index pin
  `5112242e7dc452d3239be330b273cc9d1fb3d9266a71c6e7c19a877c9c8628bf` and
  selector pin `cbda0a83dad6fe8eb0c2bba3f60f0164c3ddc268890d2700e8f0282f94b62c7f`
  matched. Focused Knowledge/API/Agent/held-out tests: 159 passed.
- Local J02 passed through direct KnowledgeAPI and local LangGraph with three
  private excerpts and verified locators. Local Knowledge J18 returned
  `no_supported_evidence` with zero candidates. Local J12-J14 context checks
  passed. These are local checks, not the coordinated HTTP acceptance.
- DeepSeek is missing in the shared API runtime. Eleven targeted HTTP requests
  returned 503 `detail`; readiness reported `knowledge=verified`,
  `deepseek=missing`, and `content_release=review_pending`. J23's local safe
  projection check passed, but its full HTTP-to-Knowledge trace is not verified.
- The latest full 24-scenario disposition remains the previous **5 PASS / 0
  FAIL / 19 BLOCKED** until the team reruns it. The earlier nine-case report
  (3 PASS / 0 FAIL / 6 BLOCKED) came from a separate environment and run.
- J02's wider evaluation reported 3/3 PASS and improved the overall benchmark
  from 56/76 to 59/76. This does not replace the live 24-case acceptance.
- K2/K3 procedures are integrated from PR #35. Independent reviewer inputs and
  judgments, plus source-specific display/redistribution rights, remain open.
  Keep `content_release` at `review_pending` and student answers/citations gated.

## Owner actions to close the project

- **Ammar:** start the shared session by configuring the already-authorized
  DeepSeek credentials in the approved runtime; do not expose secrets in chat or
  logs. Then coordinate Abdullah's HTTP run and the full 24-case matrix, record
  evidence, finish Planner-to-Results-to-Advisor and desktop/tablet accessibility,
  and run AM-10 only after evidence, rights, and UI gates close.
- **Abdullah:** once DeepSeek readiness is confirmed, rerun J01, J12-J14, J18,
  and J23 over HTTP with real Knowledge traces; then lead the full 24-case run.
  Record case ID, route, course/language, Knowledge status, counts, HTTP status,
  and allowlisted response fields. Fix any Agent-owned regressions. Recheck the
  CourseTree keyboard path or the checkbox-focus test harness issue.
- **Khaled:** verify the runtime observations and J02/J18 evidence locators in
  the shared session. No Knowledge environment setup remains from his report.
  Coordinate the independent K2/K3 inputs and source-rights follow-up; preserve
  index and selector pins.
- **Mohammad:** S06/S07 are present after Ammar's takeover. No blocking code task
  is assigned; design and route review is optional if he is available.
- **Independent academic reviewer:** provide K2 bilingual judgments and author
  and freeze the K3 held-out inputs/key before execution. Stay independent of
  question generation and model evaluation.

## Integration and safety rules

Core remains the only eligibility authority; Agent and RAG may explain but may
not set eligibility. Keep tests synthetic, preserve the original index, and do
not change `content_release` to `approved` until evidence, source, academic, and
release gates are documented. Team PRs target `integration/Ammar`; any release
to `main` requires a separate review and Ammar's explicit approval.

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
