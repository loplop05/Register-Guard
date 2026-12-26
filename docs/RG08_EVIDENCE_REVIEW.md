# RG08 — Evidence review and held-out evaluation

The merged AM60 selector remains an internally pinned artifact. The 76-case AM60 comparison and results below are historical development observations. Current provider, evaluated-artifact, LA/LR matrix, and release status are recorded in the [Luna migration plan](architecture/OPENAI_MIGRATION_PLAN_LUNA.md) and [current evaluation handoff](../LUNA_RAG_EVALUATION.md). As of 2026-12-20, PRs #57 and #58 have no submitted review records; independent K-2/K-3 judgments and claim-level grounding remain pending.

## Historical development results

2026-11-27 | Full corpus | Internal only.

- 61 profiles, 56 educational, 5 limited, 486 chunks on owner machine. Local reconstruction produced 487 with another PyMuPDF version.
- Retrieval development benchmark: hybrid hit@5 108/112; hit@10 112/112; anchor matches, not answer accuracy.
- Extractive smoke: 19 completed, 16 expected behavior, 14 exact status, 7/10 educational candidates, 9/9 boundaries.
- Full batch: 146 completed; 117 expected behavior; retrieval anchors 111/112; selected anchor hits 80/112; 84/112 educational candidates (75%, below proposed 80%); Arabic 35/56, English 49/56. Core 2/2, logistics 2/2, mixed 6/6, profile 10/10, unknown 2/2, negative 11/12. Zero reported integrity/transport/invalid failures; median LLM case 7.258 s. B133 accepted unrelated algorithms evidence for sourdough baking. Selected anchor hit measures chunk membership, not necessarily quote relevance. No independent human review; these are development metrics, not validated accuracy.
- Final API installation 47 tests passed. Full regression 478 passed in 17.59 s; pip check passed. Live API 8/8 contract and evidence checks, 7/8 expected status; B133 reproduced. First educational request 76.43 s, subsequent English 5.815 s (cold start likely contributes).
- Cleanup: 10 experimental modules and 10 test files archived externally; 16 protected modules unchanged; 332 remaining tests passed in 16.68 s. Reduced count reflects archived tests, not new failures.

Historical reports and archived code remain with Khaled outside Git. No original-source independent verification or student-facing approval. See the current handoff for post-merge verification.

## Final owner update

2026-12-03 update: historical results above retained. See [final delivery](RG08_FINAL_DELIVERY.md) for AI triage, initial 160, post-tuning 160, fresh 44, failures and limitations. No independent human or complete semantic review.

Use the existing restricted AM51 acceptance inventory and historical K2 review archive. They link each result to the exact course, source version, section, page and excerpt. Keep the questions, keys, private evidence, rights references and judgments in authorized custody outside Git.

## K-2 independent evidence review

Use the unchanged inputs and existing evidence records. Select additional Arabic and English positives and negatives independently from the approved review inventory. The historical cases below are challenge cases for K-2 only.

| Sample | Reviewer checks |
| --- | --- |
| Exact J02 and J01/J03/J04 | Compare Arabic course-topic coverage and the English/Arabic positives using the original joint manifest. Judge all excerpts against the whole question. |
| B133 and exact J18 | Inspect the historical irrelevant B133 selection and later abstentions for both unsupported requests. Check that unrelated course content cannot support a claim. |
| Arabic extraction and RTL | Review the F040 Arabic availability failure and select a case with ordering or extraction artifacts from the K2 review items. Compare the rendered active PDF with the extracted span. Check text order, mixed digits, punctuation and meaning. |
| F033 and locators | Inspect the English Secant Method challenge and one technically verified positive in each language. Check the exact active file version, page, section and quote. Require evidence for any original-page mapping. |
| Shared source 0125220 | Inspect the mapped overview and recorded identity 0133232. Reject transferred course-specific claims and verify any project-adaptation scope. |
| All five limited profiles | Review 0142451, 0142453, 0142490, 0142491 and 0142492 in both languages. Confirm availability-only output with no syllabus evidence. Preserve the exclusion on 0142492. |
| Mixed and cross-course | Use original J17 and archived mixed and cross-course controls, plus another language example. Check scope isolation, Core delegation and safe clarification or abstention. |
| Excluded and invalid | Review J19 for 0112110, a missing-hash case and the 0420134 scope exclusion. Check the existing wrong-hash and wrong-locator fixtures separately. |

Record case ID, reviewer identity and role, decision reference and date, language, whole-question support, per-excerpt support and locator verdict, technical/scope disposition, observed and expected behavior, reason and correction. Grade semantic support as supported, partial, unsupported, uncertain or no candidate. Grade locator as correct, incorrect or no candidate. Approve only complete support with exact locators, valid source version and authorized scope. Record safe abstentions separately from availability failures. Completion requires genuine independent judgments for the selected sample and explicit dispositions for failures. Keep excluded, unsupported, partial and uncertain cases out of release.

## K-3 reviewer-controlled held-out evaluation

Independently author new questions and rubrics before generation. Exclude the historical K2 and AM60 questions and any other tuning cases. Supply exactly one primary Arabic and one primary English case per pinned profile, 122 total with all five limited profiles included. Add bilingual supported and unsupported cases, separate limited, cross-course and mixed-intent controls, and the other categories from the existing runner. Classify separate mixed cases as core or partial. Freeze question and key bytes before generation. Record authorship, custody and the coverage sheet digest.

| Blank private template | Required fields |
| --- | --- |
| Cases JSON list | id, category, course_id, language, question. IDs are seven digits for courses. |
| Key JSON list | id, status, support_rubric, locator_rubric. Status is evidence_review_pending, no_supported_evidence, profile_only or core_only. |
| Freeze JSON object | review_record, cases_sha256, key_sha256. |
| Coverage JSON object | profile_case_ids and mixed_intent_case_ids, both lists of case IDs. |
| Judgments JSON list | id, support, locator. Support is supported, partial, unsupported, uncertain or no_candidate. Locator is correct, incorrect or no_candidate. |
| Separate fault-control record | id, language, condition, expected/observed status, evidence count, empty answer, private boundary and outcome. |

### Reviewer-only preflight

From the repository root set RG08_REVIEW_FREEZE, RG08_REVIEW_CASES, RG08_REVIEW_KEY, RG08_REVIEW_COVERAGE and RG08_INDEX to authorized files outside Git. Run this block in the reviewer process. The generation process receives the cases and freeze only, along with the authorized index and fresh output path. Keep the raw key outside the generation process.

```python
import hashlib
import json
import os
from collections import Counter
from itertools import product
from pathlib import Path

from src.knowledge.rg08_heldout import STATUSES, frozen_cases
from src.knowledge.rg08_source_verification import load_pinned_index

def read(name):
    return Path(os.environ[name]).read_bytes()

manifest = json.loads(read("RG08_REVIEW_FREEZE"))
cases = frozen_cases(manifest, Path(os.environ["RG08_REVIEW_CASES"]))
key_bytes = read("RG08_REVIEW_KEY")
if hashlib.sha256(key_bytes).hexdigest() != manifest["key_sha256"]:
    raise ValueError("Frozen key digest mismatch")
key = json.loads(key_bytes)
if not isinstance(key, list) or len(key) != len(cases):
    raise ValueError("Frozen key must contain one row per case")
seen = set()
for row in key:
    if (not isinstance(row, dict) or set(row) != {"id", "status", "support_rubric", "locator_rubric"}
            or not all(isinstance(value, str) and value.strip() for value in row.values())
            or row["id"] not in cases or row["id"] in seen or row["status"] not in STATUSES):
        raise ValueError("Invalid, missing or duplicate-key case")
    seen.add(row["id"])

index, _ = load_pinned_index(Path(os.environ["RG08_INDEX"]))
if len(index["course_profiles"]) != 61:
    raise ValueError("Expected the 61 pinned canonical profiles")
expected_pairs = Counter(product(index["course_profiles"], ("ar", "en")))
coverage = json.loads(read("RG08_REVIEW_COVERAGE"))
if not isinstance(coverage, dict) or set(coverage) != {"profile_case_ids", "mixed_intent_case_ids"}:
    raise ValueError("Invalid reviewer coverage sheet")
primary, mixed = coverage["profile_case_ids"], coverage["mixed_intent_case_ids"]
for ids in (primary, mixed):
    if not isinstance(ids, list) or any(not isinstance(i, str) or i not in cases for i in ids):
        raise ValueError("Coverage sheet contains unknown IDs")
    if len(set(ids)) != len(ids):
        raise ValueError("Duplicate coverage IDs")
if set(primary) & set(mixed):
    raise ValueError("Mixed-intent controls must be additional")
if Counter((cases[i]["course_id"], cases[i]["language"]) for i in primary) != expected_pairs:
    raise ValueError("Expected exactly one primary case per course and language")
key_by_id = {row["id"]: row for row in key}
limited = {cid for cid, profile in index["course_profiles"].items() if profile["status"] == "profile_only"}
if len(limited) != 5 or any(
        cases[i]["category"] != "limited" or key_by_id[i]["status"] != "profile_only"
        for i in primary if cases[i]["course_id"] in limited):
    raise ValueError("Expected availability-only primary cases for each limited profile")
if {row["language"] for row in cases.values() if row["category"] == "unsupported"} != {"ar", "en"}:
    raise ValueError("Expected unsupported controls in both languages")
if {cases[i]["language"] for i in mixed} != {"ar", "en"} or any(
        cases[i]["category"] not in {"core", "partial"} for i in mixed):
    raise ValueError("Expected separate Arabic and English mixed-intent controls")
print("Frozen files verified, 122 profile-language cases,", len(cases) - len(primary), "additional controls")
```

### Execution and scoring

```powershell
python -m src.knowledge.rg08_heldout run --freeze $freeze --cases $cases --index $env:RG08_INDEX --out $privateRun
python -m src.knowledge.rg08_heldout score --freeze $freeze --cases $cases --key $key --results $privateRun --judgments $judgments --out $privateScore
```

Verify a missing index returns no_index and a process-local closed Ollama port returns generation_unavailable. Use previously supported controls and verify empty answers, zero evidence and the private boundary. Record these faults separately from the 122-case matrix. Keep the shared service running. Cover all categories enumerated by CATEGORIES in src/knowledge/rg08_heldout.py.

Score the complete set first so the CLI verifies the frozen key, run and evaluated pins. Reuse rg08_heldout.score with matching Arabic and English subsets of cases, key, observations and judgments. For each language report expected-positive evidence availability, human support and exact locator accuracy among candidates, unsupported acceptances, safe abstentions among expected no-evidence cases, and failure IDs. Use expected-positive cases as the availability denominator and evidence-bearing cases as the locator denominator. Report the share of expected abstentions that returned evidence, and the share of all candidates judged unsupported, partial or uncertain. Count leakage as a boundary failure. Preserve the independent reviewer’s disposition for every failure and keep the affected evidence out of release.
