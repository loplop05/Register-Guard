> Final owner authorization, 2026-12-26: Ammar approved final Integration/main merge and the temporary review-only exception for #62/#63, with immediate restoration and CI still mandatory. This is an audit snapshot; final merge SHAs and verified closure are recorded in GitHub tracker #61 and the v1.0 release record. No deployment or new academic publication permission.

# RegisterGuard team alignment

## Verified integration update — 26 December 2026

PR #60 is merged into `integration/Ammar` at `89ca509ac814de8ac4144970525006f078324fb8` from approved `5b1928ab28d49a821306e9e5cd4155e2016191f2`. Its tree is identical to the candidate and Integration CI 51986887629 passed. Main remains `db11eafd30acf285f469426eefadfc954a6a0dbb`. Both branches now enforce reviews and strict Actions checks for administrators too. Pages deployment is disabled/manual, repository hooks are empty and the signed-in Railway workspace has zero projects.

All six remaining historical tips are reconciled on `codex/am83-integration-closeout` without changing current runtime, data, dependencies or contracts. Original teammate branches are untouched. Its protected PR needs independent approval/CI before Integration; the final main PR remains a separate decision. Local tests: Python 1007 passed/1 platform skip/355 subtests; frontend 118 passed; both audits clean. Actual loopback Core/catalog/frontend smoke passed with messaging disabled. [Detailed per-branch decisions](docs/review/AM10_INTEGRATION_CLOSEOUT_20261226.md).

The dated entries below are historical and do not override this update.

> **Historical team snapshot:** The branch and runtime observations below were last reconciled on their stated dates. DeepSeek/Ollama configuration entries describe pre-AM-81 work and are not current setup or fallback instructions. See [the current Luna migration status](docs/architecture/OPENAI_MIGRATION_PLAN_LUNA.md) and [roadmap](AMMAR_CODEX_ROADMAP.md).

**Last verified:** 2026-12-16 (AM-78 Pages deployment)
**Working branch:** `docs/ammar-am78-pages-deployment-record`
**Remote Integration:** `origin/integration/Ammar` at `5d2c72b`
**Release branch:** `origin/main` at `2d578e7`; scoped static course demo deployed

Older checkpoints below are history. Use this snapshot for current coordination.

## Current branch and PR state

| Work | Verified state |
| --- | --- |
| Integration | PR #38 is merged as `c3c78e7`, adding Ammar's AM-76 documentation, AM-77 test-only closeout, and one narrow mobile style fix. |
| `main` | Scoped static course presentation is deployed at `2d578e7`; this is not a full Integration/student-facing release. |
| PR #32 | Abdullah's Agent remediation is merged at `c18d373`; Khaled's Knowledge report is in [the PR comment](https://github.com/loplop05/Register-Guard/pull/32#issuecomment-7750503890). |
| PR #33 | J02 selector remediation merged at `0f59cfa`; production KnowledgeAPI uses the reviewed selector and preserves the original index. |
| PR #34 | CourseTree fix merged at `b0b2bae`; Khaled reported Edge interaction checks passing. |
| PR #35 | K1-K4 documentation and source-register update merged at `ed306da`; no runtime code changed in that PR. |
| PR #36 | CourseTree checkbox focus fix merged at `f3df7dc`; exact-head Chrome/Edge browser probe passed. |
| PR #37 | AM-76 result reconciliation merged at `8fc2c8c`; official 5 PASS / 0 FAIL / 19 BLOCKED retained until adoption. |
| PR #38 | AM-76/AM-77 closeout merged as `c3c78e7`; it was not itself the later scoped `main` release. |
| PR #40/#41 | Scoped static GitHub Pages course demo and its whitespace fix merged into Integration. |
| PR #42 | Scoped course demo released from Integration to `main`; Pages workflow configured. |
| PR #43 | Added root PyMuPDF 1.28.2 required by the full test suite; merged at `2d578e7`. Pages Actions run `49683410256` passed. |

## AM-78 deployed course presentation

- Live site: https://loplop05.github.io/Register-Guard/ . The page, JS/CSS, catalog, and eligibility snapshot returned HTTP 200; the two public JSON files matched local Core-generated exports of 61 single-course results.
- Local checks: Python 654 passed; frontend 86 passed; Pages build, lint, typecheck, compileall, and English/Arabic 320px QA passed.
- Scope: static presentation only. There is no live Python API, AI Advisor, RG08 evidence, or student-facing decision. K2/K3, team adoption, source-specific publication approval, native zoom/screen reader review, and broader release approval remain open.

## AM-77 technical closeout (Integration baseline)

- The configured, sanitized HTTP observer recorded all 23 J01-J18 request slots, 10 KnowledgeAPI calls, 10 retrievals, 12 selector calls, 12 reviewer calls, and 4 recovery model calls. J23 correlated J01-J04/J18, with three private verified candidates for each supported route and zero for J18. The earlier AM-76 J12 transient error remains recorded separately from a successful new run.
- J19/J20 safe controls and J21/J22 focused checks passed. The synthetic Planner-to-Results-to-gated-Advisor journey passed in English and Arabic over the running backend. Headless Edge measured 144 viewport cases after the 320px CourseTree header fix: zero document overflow and zero interaction failures.
- Full Python: 654 passed. Frontend: 84 passed, plus lint/typecheck/build. This closes the technical browser focus issue and live gated journey, while native browser zoom, screen-reader review, and independent K2/K3 results remain open. `content_release=review_pending`.

## AM-76 configured local acceptance

- Started the local FastAPI and Vite processes on loopback after finding them stopped. The pre-existing ignored `.env` loaded successfully; no credential value was printed. Readiness is `configured`, `deepseek=configured`, `knowledge=verified`, `content_release=review_pending`; Catalog returned 61 courses. Local Ollama is 0.40.3, versus Khaled?s reported 0.40.22; `qwen3:4b` worked, but align versions on the shared rerun.
- Exercised all J01-J18 HTTP request bodies through the observed local API. Expected safe public fields, clarifications, conversation behavior, and Knowledge call counts were observed. J01-J04 and J13/J14 supported turns returned three technically verified internal candidates; J18 returned zero candidates. J05-J08 and J10/J11 clarified without Knowledge; malformed numeric J08 returned 422 with only `detail`. J09 and J12-J14 conversation relationships matched the manifest. One earlier J12 attempt returned `retrieval_error`; a repeated observed attempt passed with three verified candidates.
- J15-J17 returned safe clarification with no Knowledge call. Direct KnowledgeAPI checks returned `core_only` with no evidence; a synthetic Core adapter result matched the direct eligibility HTTP endpoint on course status and unmet conditions.
- J19 reached Knowledge over HTTP and returned three internal candidates with zero technical passes and a safe public reply. J20 returned `no_index`, `invalid_index`, and `generation_unavailable`, each with empty evidence and `student_facing=false`. J21-J22 fixture checks passed in the focused suite. J23 correlated the observed J01-J04/J18 calls with the allowlisted public response shape.
- J24 passed in headless Chrome in English and Arabic: Enter selected `0114150`, the Advisor route carried that course context, RTL was set in Arabic, composer and Send were disabled, no transcript/citation cards appeared, and no `/advisor/message` POST occurred.
- The AM-76 CourseTree checkbox-focus failure is historical; Abdullah's PR #36 resolved it and its exact-head browser probe passed in Chrome and Edge.
- Tests run here: focused Python 207 passed; RG08 API 18 passed; frontend 84 passed. No source, test, index, selector, config, or release-gate file was changed.

All 24 case IDs have local checks at their documented layers. Khaled recorded AM-76 in PR #37; team adoption is still pending, so the official 24-case total remains 5 PASS / 0 FAIL / 19 BLOCKED. Keep `content_release=review_pending`.

## Owner actions to close the project

- **Ammar:** review the local evidence and coordinate final sign-off; keep the public release gate closed until K2/K3, source rights, and UI acceptance are documented.
- **Abdullah:** reconcile the AM-76 J12 attempt history and J23 logs against the AM-77 trace, then co-sign the joint disposition.
- **Khaled:** review the AM-77 counters and adopt the new J01-J24 disposition with the team; continue the K2/K3 handoff.
- **Mohammad / UI owner:** ownership is still pending confirmation. Complete manual accessibility and native zoom review with Ammar.
- **Independent reviewer and source owners:** provide K2 bilingual judgments, freeze and run K3 with reviewer-authored cases/key, and resolve source-specific display or redistribution rights.

Core alone decides eligibility. Agent and RAG may explain only. Use synthetic student data, preserve the original index, and keep public answers/citations gated until review and release approval. Any `main` promotion needs a separate review and Ammar's explicit approval.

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
