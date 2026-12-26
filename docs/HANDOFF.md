# RegisterGuard — RG-08 Knowledge / RAG Handoff

**Status:** Internal engineering handoff, pending regression and PR review, 2026-11-26. Not a release approval.

> **Historical handoff:** The setup, provider and readiness observations below describe the November 2026 RG-08 integration baseline. They are not current runtime instructions. The production LLM is GPT-6 Luna through OpenAI Responses; see [the migration plan](architecture/OPENAI_MIGRATION_PLAN_LUNA.md).

**Audience:** Khaled (RG-08), Abdullah (Agent), Ammar (integration/Core).
**Source branch:** `feat/khaled-syllabus-rag`
**PR target:** `integration/Ammar` (Ammar reviews and merges).

## 1. What is available

The syllabus preparation covers 61 catalog records. The current RAG corpus is a single-course internal pilot, `0114150` (Communication Skills and Professional Ethics). The deterministic Core remains the only registration authority. No student-facing RAG route or generated answer is approved by this handoff.

- Read-only Python service: `src/knowledge/rg08_service.py`.
- Data structures: `src/knowledge/rg08_models.py`.
- Corpus/audit: `rg08_corpus.py`, `rg08_audit.py`, `rg08_pilot_approval.py`.
- Retrieval: `rg08_retriever.py`; CLI: `rg08_cli.py`.
- Experimental relevance, reranking, quote, coverage and generation probes: `rg08_*diagnostic*`, `rg08_*probe*`, V14/V15/V16 modules. These are retained for reproducibility, not Agent entry points.
- Dependencies: `requirements-rg08.txt`; tests: `tests/test_rg08*.py`.

## 2. Abdullah: recommended integration contract

This is an in-process Python API, not a REST endpoint. No extra HTTP server is necessary. Route intent first. Use the existing Matcher to resolve a canonical seven-character ID, preserving leading zeros. Ask for clarification if identity is ambiguous. Registration, prerequisites, eligibility, academic credits and approval conditions go to Core; mixed questions must be separated or clarified. Current exam dates, rooms, availability, grades and current administrative policies are not supported by syllabus retrieval. Do not infer these from historical topics. The service's `is_core_question` regex is a secondary guard, not a complete intent classifier.

Use only the evidence-only path for a team-approved internal integration experiment. Example from repository root:

```python
from pathlib import Path
from src.knowledge.rg08_service import retrieve_syllabus

root = Path.cwd()  # replace with the actual configured repository root in Agent
index = root.parent / "RG08_Backups" / "rg08_pilot_0114150_index.json"
result = retrieve_syllabus(
    course_id="0114150",
    question="professional ethics privacy codes",
    top_k=5,
    index_path=index,
    method="bm25",
    use_ollama=False,
)
```

The positive example was used by the pilot verification code; other questions can legitimately return no evidence. BM25 is lexical, not a guarantee of Arabic-to-English retrieval. In particular, do not assume that the experimental reranker/Qwen results are reproduced by this API call.

### Response contract

A Python dictionary with `status`, `course_id`, `answer`, `evidence`, `source_versions`, `method`, and `reason`. `evidence` is a list of dictionaries containing `chunk_id`, `course_id`, `section_id`, `text`, `source_file`, `source_pages`, `source_line_ranges`, `original_source_sha256`, `active_pdf_sha256`, `active_pdf_page`, `score`. `answer` in `evidence_only` is an extractive preview, not a verified generated answer. Preserve full evidence separately rather than relying on the truncated preview. Score is ranking information, not probability/confidence.

| Status | Recommended Agent handling |
|---|---|
| `evidence_only` | Internal evidence preview only; preserve provenance. Do not automatically generate student-facing claims. |
| `core_only` | Route to existing Core workflow; do not invent missing student context. |
| `no_approved_source` | No approved content; abstain. |
| `no_supported_evidence` | Abstain; do not infer an answer. |
| `invalid_course_id` | Resolve or clarify course ID. |
| `no_index` | Safe unavailable response; do not build or approve automatically. |
| `retrieval_error` | Safe unavailable response; log details internally. |
| `generation_unavailable` | No generated answer; internal evidence may remain. |
| `answered` | Legacy experimental generation path; not a release signal. Do not enable it. |
| Unknown status / malformed output / exception | Fail closed; never forward as a supported answer. |

Preserve the existing shared contracts; any new Agent adapter or report fields require Abdullah/Ammar coordination. Do not modify Core rules. No evidence result can change eligibility, missing prerequisites, or alternatives. Do not concatenate untrusted source text into executable instructions. Do not treat valid citation identifiers as proof of semantic entailment.

## 3. Local setup and index handover

Run in the existing virtual environment from repository root, after Ammar approves dependency installation:

```powershell
python -m pip install -r requirements-rg08.txt
```

The approved pilot index is outside Git: `../RG08_Backups/rg08_pilot_0114150_index.json`. Do not commit source PDFs that are not authorized for redistribution, index JSON, embeddings, weights, reviewer artifacts or runtime reports. Agree on permitted internal access before transferring source-derived content. If no authorized index is available, retain a disabled RAG path; do not auto-approve content.

On Khaled's branch, the pilot CLI supports:

```powershell
python -m src.knowledge.rg08_pilot_approval verify
```

`build` is available only if the existing approved local index is missing or needs an authorized rebuild; it requires reviewed metadata/PDF and alignment review. If an authorized original PDF is available, supply `--original <path>` to additionally check its hash. **Important:** `rg08_pilot_approval` currently hard-codes `feat/khaled-syllabus-rag` in its preconditions. Abdullah's branch cannot use that build/verify CLI unchanged. Do not bypass the guard or call `approve`. Coordinate reproducible cross-branch provisioning and any guard change with Khaled and Ammar before Agent integration. The read-only `retrieve_syllabus` service itself has no branch restriction. It does not independently re-audit source provenance or verify a pinned index hash at each query; provision/verify a trusted index before allowing calls.

Optional local Qwen `qwen3:4b` and reranker workflows are diagnostic only. V14/V15/V16 use additional external review artifacts and a frozen index hash; those artifacts were not included in the local file audit. They are not mandatory for the BM25 evidence-only route.

## 4. Evidence and scope limitations

Fresh audit: 61 catalog courses, 61 metadata records, 51 active PDF hash matches, 6 recorded mismatches, 4 missing/legacy active hash records, 1 approved course, 60 blocked. There are also 19 legacy schema flags and other source identity/section/approval issues; resolve before wider ingestion, not by rewriting hashes blindly. Pilot `0114150` has no reported audit problems, but local approval is not institutional approval or permission to redistribute.

Source is a Software Engineering syllabus, year unprinted, mapped provisionally to the AI 2023/2024 catalog. Allowed content sections: 02, 03, 04, 06, 07; excluded: 01, 05, 08. Preserve source page ranges; they are not precise claim-level page attribution. Source licensing remains unverified.

Verified local regression results before and after Ammar sync: 186/186 RG08 unit tests; 345/345 full regression; 7 pilot chunks; 12/12 diagnostic questions executed, 3/4 supported questions generated drafts, 4/4 unsupported cases had no false acceptance in that run, 2/2 Core routes, 2/2 exam logistics abstentions, simulated Ollama outage passed. These are reported local results, not new executions for this draft or independent acceptance metrics.

Known limitations: Arabic intellectual-property query retrieved relevant evidence but quote selection picked unrelated ethics text; coverage rejected it (false abstention). Arabic cybersecurity query produced a supported-looking English draft (language mismatch). Prior claim-coverage experiments also recorded partial-evidence acceptance counterexamples. Same-model checks cannot prove semantic entailment. Independent exact-source review and a new blind held-out benchmark remain pending. Original source was subsequently reviewed against three drafts (see RG08_EVIDENCE_REVIEW.md); adapted PDF and actual index bytes were not reviewed. Do not release student-facing generation.

## 5. Integration checklist

- Khaled: finish documentation, post-sync regression, publication review and explicit commit allowlist; retain diagnostics and provisional test labels; never auto-approve other courses.
- Abdullah: coordinate internal-only adapter, intent routing, canonical course ID, trusted index path, status handling, no-LLM fallback, no policy answers from RAG; add integration tests for missing/invalid index, nonpilot course, ambiguous course, mixed intent, and evidence provenance. Include Arabic/English supported and unsupported questions and current logistics. No automatic generated response or UI activation.
- Ammar: review dependency policy, permissions, shared contracts, integration boundaries, final regression and PR. Core risks from AM-19 remain Ammar-owned.
- Run `python -m pytest -q` after final organization/documentation and before push; report actual results. Test counts may change if baseline changes. No merge to integration by Khaled.
- Final PR: from `feat/khaled-syllabus-rag` to `integration/Ammar`. Include test results, known limitations, approval scope, source permission status, and reproducibility instructions. Ammar performs merge.

**Current gate:** internal engineering handoff only. File organization and AI-assisted source review completed; independent human/blind review, post-sync regression, publication review and PR remain pending.


## Final post-sync regression ? 2026-11-26

- RG08 unit tests: 186 passed in 3.99s.
- Full project regression: 345 passed in 8.40s.
- Python compile: PASS.
- Pilot index SHA-256: MATCH.
- Ammar integration merge: 3f28fad.
- Internal pilot only; student-facing release remains unapproved.
- Publication permissions and PR review remain pending.
