# RegisterGuard RG08 Integration Handoff

> **Historical implementation snapshot:** Provider and local model observations in this handoff predate the AM-81 OpenAI migration. They describe historical development only and are not current setup or fallback instructions. The production Advisor now uses GPT-6 Luna through OpenAI Responses; see [the migration plan](../../docs/architecture/OPENAI_MIGRATION_PLAN_LUNA.md).

This handoff describes the Agent implementation in commit **`0c96aa4`** on **`feat/abdullah-rg08-integration`**, based on **`integration/Ammar` at `6fe042c`**. It covers internal integration review. Khaled's [RG08 API contract](../../data/knowledge/RG08_API_HANDOFF.md) defines the KnowledgeAPI and its evidence policy.

## Overview

The Student Advisor previously handled registration questions through the deterministic Core and general course information through the Catalog. Although RG08 provided an internal KnowledgeAPI, the Agent had no dedicated route for syllabus questions and no boundary for translating its internal responses into safe Advisor output.

The Advisor can now route an explicit, standalone syllabus question about one matched course to an injected KnowledgeAPI. It can request clarification or return a fixed message about limited or unavailable content. Internal retrieval candidates remain subject to the RG08 review policy.

## Architecture and data flow

```text
Student HumanMessage → Current-turn guard → Request Understanding
                     → Resolve request with the RG07 Matcher
                       ├─ Ready registration request → Core → existing Advisor path
                       ├─ General course information → Catalog → existing Advisor path
                       └─ Valid standalone syllabus question → Knowledge Adapter
                                                              → internal KnowledgeAPI
                                                              → safe outcome → END
```

| Request | Handling |
| --- | --- |
| Eligibility or registration | The existing Intake path prepares validated student context and a resolved request. The deterministic Core determines course status. |
| General course details | The existing Catalog workflow supplies course facts, such as the course name or credits. |
| Eligibility plus Catalog details | The existing mixed workflow uses Core and Catalog in their respective roles. |
| Standalone syllabus content | The resolver verifies the current message and matches the course. The Knowledge node calls the Adapter and ends the turn with a safe message. |
| Syllabus content combined with other tasks or courses | The Advisor asks the student to separate the requests. It does not report those operations as complete. |

[Request Understanding](request_understanding.py#L632) treats the LLM result as a candidate. A syllabus candidate must identify one course-information operation and match the latest student message after trimming surrounding whitespace. The reference must appear in that message. The resolver uses the existing [RG07 Matcher](../knowledge/course_matcher.py) path to obtain a canonical course ID before the syllabus route is selected. It sends only the canonical ID, the validated question and its language to the Knowledge Adapter.

The [workflow facade](workflow.py#L24) forwards the optional `knowledge` and `checkpointer` arguments to `build_advisor_graph()`. The caller supplies a `KnowledgeAPI` instance or a compatible fake. The graph does not construct an index, load a runtime or register the raw API as an LLM tool. With no injected instance, the syllabus branch returns a safe unavailable result. The Knowledge node supports the existing `invoke()` and `ainvoke()` interfaces. The async test verifies that the synchronous API call runs on a worker while the event loop remains responsive.

## Implementation details

| File | Responsibility |
| --- | --- |
| [`graph.py`](graph.py) | Adds the current-turn guard and the terminal `knowledge_content` node. `_answer_knowledge_content()` renders the safe Adapter projection and updates the operation outcome. |
| [`request_understanding.py`](request_understanding.py) | Adds the `SyllabusRequest` candidate, validates the current question and course reference, checks for additional work, clears prior results and selects the route after resolution. |
| [`workflow.py`](workflow.py) | Preserves the graph-building facade and forwards the optional `knowledge` dependency. |
| [`knowledge_adapter.py`](knowledge_adapter.py) | `query_course_content()` validates inputs, calls `knowledge.query(course_id, question, language)` and returns a two-field result containing `action` and `message`. |
| [`test_agent_knowledge_adapter.py`](../../tests/test_agent_knowledge_adapter.py) | Exercises input validation, response-envelope rejection, action mapping, failure handling and non-disclosure with a fake API. |
| [`test_agent_knowledge_graph.py`](../../tests/test_agent_knowledge_graph.py) | Exercises the assembled graph with fake models and KnowledgeAPI, including routing, checkpoint behavior, non-disclosure and async execution. |

### Knowledge action mapping

| KnowledgeAPI status or condition | Adapter action | Graph outcome |
| --- | --- | --- |
| `core_only` | `delegate_core` | `needs_clarification`. Ask the student to send a separate registration request with completed-course information. The syllabus branch has no validated registration request to pass to Core. |
| `evidence_review_pending` | `review_required` | `blocked`. Return a fixed message explaining that an approved content answer is unavailable. |
| `profile_only` | `limited_profile` | `blocked`. Return a generic limited-content message. |
| `invalid_course_id`, `invalid_question` or `unknown_course` | `clarify_input` | `needs_clarification`. Ask the student to clarify the course or question. |
| Missing API, missing or invalid index, retrieval or generation failure, unsupported or unknown status, malformed response, or exception | `unavailable` | `error`. Return a fixed unavailable message. |

## Safety and security

- The Adapter requires a seven-digit ASCII course ID as a string, a nonblank question of up to 2,000 characters, and `ar` or `en`. The course ID retains its leading zeros.
- The response envelope must identify `rg08_internal_v1`, match the requested course ID exactly, set `student_facing` to the boolean `False` and contain an empty `answer`.
- Only fixed actions and messages reach the graph. Raw evidence, profile context, internal reasons and exception details stay outside Agent state, checkpoints, conversation messages, LLM context and student output. The syllabus route ends before the Advisor LLM.
- RG08 candidates have internal review status. Provenance checks support traceability, while independent review is still needed to determine whether evidence supports a student-facing answer.
- Eligibility remains owned by the deterministic Core. A RAG failure or routing hint cannot produce a `CourseCheck`, override a Core result or mark an unresolved content operation `ready`.

## Bugs fixed

| Issue and root cause | Fix | Regression test |
| --- | --- | --- |
| A two-course question could invoke RG08 for one course when the model omitted the second. The initial text check missed some attached Arabic conjunctions. | Check the text around the named course for further references, using the reviewed Matcher where applicable. Ask for clarification for a possible compound request. Exclude the selected course's full name from the generic conjunction check. | [Omitted second course](../../tests/test_agent_knowledge_graph.py#L341) and [single names containing conjunctions](../../tests/test_agent_knowledge_graph.py#L368) |
| An empty invocation could replay the last student message already held by the checkpointer. | Track the last processed student message ID in private graph state. An empty invocation does not repeat the API call. The same text in a new message remains valid. | [Checkpoint replay](../../tests/test_agent_knowledge_graph.py#L386) |
| An unclear follow-up could return the previous resolved syllabus operation, Catalog IDs and outcome. | Clear request-scoped results separately from the context needed for a pending clarification. | [Stale result cleanup](../../tests/test_agent_knowledge_graph.py#L407) and [eligibility clarification continuity](../../tests/test_agent_knowledge_graph.py#L432) |

## Testing

Recorded for implementation commit `0c96aa4` on Python 3.11.16. Student requests are synthetic. Agent and RAG calls in these tests use fake LLMs and Fake KnowledgeAPI, with real deterministic Matcher and Core paths where the integration scenarios require them.

| Suite | Passed | Failed | Errors | Skipped |
| --- | ---: | ---: | ---: | ---: |
| Knowledge Adapter | 41 | 0 | 0 | 0 |
| LangGraph Knowledge tests, including the bug regressions | 31 | 0 | 0 | 0 |
| Focused run, including the five existing Agent integration tests | 77 | 0 | 0 | 0 |
| Full regression | **404** | **0** | **0** | **0** |

The new graph tests cover all projected actions, missing KnowledgeAPI, Matcher grounding, ordinary Eligibility/Catalog/Mixed behavior, repeated turns and evidence non-disclosure. The async test checks that the event loop can run while a fake synchronous query waits on its worker thread.

From the repository root, use the project `.venv` with the dependencies in [`requirements.txt`](../../requirements.txt) and [`requirements-rg08.txt`](../../requirements-rg08.txt). The full suite includes PDF checks that require PyMuPDF.

```bash
export PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 LANGSMITH_TRACING=false
export HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1

.venv/bin/python -B -m pytest -q -p no:cacheprovider tests/test_agent_knowledge_adapter.py

.venv/bin/python -B -m pytest -q -p no:cacheprovider \
  tests/test_agent_knowledge_graph.py \
  tests/test_agent_knowledge_adapter.py \
  tests/test_agent_integration.py

.venv/bin/python -B -m pytest -q -p no:cacheprovider
```

## Known limitations

- The Agent integration has not been tested against the real evaluated RG08 index, Ollama or DeepSeek. The recorded tests verify the integration contract through controlled fakes. The upstream [index verification report](../../RG08_INDEX_VERIFICATION_REPORT.md) records separate Knowledge-layer evidence.
- Natural-language routing accuracy with a real model remains unverified. The conservative checks may ask for clarification on valid but complex questions. The route supports one standalone syllabus question about one course.
- RG08 integration is internal-only. Student-facing responses on this branch are fixed clarification or availability messages. Evidence display and generated academic answers remain subject to the [RG08 release restrictions](../../data/knowledge/RG08_API_HANDOFF.md#5-release-limitation).

## Git and team handoff

| Item | Value |
| --- | --- |
| Feature branch | `feat/abdullah-rg08-integration` |
| Intended PR base | `integration/Ammar` |
| Integration base commit | `6fe042c` |
| Implementation commit | `0c96aa4` |

The six implementation files are listed above. Core, the shared contracts, Catalog data and the Knowledge implementation remain in their existing ownership areas. Follow [`AGENTS.md`](../../AGENTS.md#how-to-work) and [Ammar's roadmap](../../AMMAR_CODEX_ROADMAP.md) for publication and review approvals.

- **Ammar** reviews the Agent boundary, Core and Catalog compatibility, and test results. Obtain his explicit approval for commit, push and Draft PR creation. Merge requires his separate review and approval.
- **Khaled** confirms the exact evaluated RG08 index and selector hashes, the approved transfer and source-sharing conditions, and the Knowledge runtime contract. Keep the index outside Git.
- **Abdullah** addresses Agent review findings and coordinates the real-runtime checks with Ammar and Khaled.

## Next steps

1. Review the code and this handoff with Ammar and Khaled. After publication approval, open a Draft PR against `integration/Ammar`.
2. Provision the authorized evaluated index outside Git and verify the index and selector SHA-256 values against the [RG08 handoff](../../data/knowledge/RG08_API_HANDOFF.md#1-ammar-provision-the-runtime). Keep the content path unavailable if verification fails.
3. Run separately approved internal end-to-end checks with the real runtime and synthetic requests. Cover syllabus routing, ordinary Core and Catalog paths, failure handling and evidence non-disclosure.
4. Keep student-facing academic answers disabled until source authorization, independent evidence review, blind evaluation and UI non-disclosure review are complete and the team explicitly approves release.
