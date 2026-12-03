# Frontend-safe Student Advisor output

This handoff documents the Python boundaries available to a future frontend. The team still needs to choose a frontend owner, technology, and transport. The display rules below are integration guidance.

## Python entry points and inputs

- [`build_advisor_graph(checkpointer=None, knowledge=None)`](graph.py) is the conversational entry point. Invoke the compiled graph with a new student message, for example `{"messages": [{"role": "user", "content": "شو مواضيع مادة أخلاقيات المهنة؟"}]}`. For follow-up turns, the host should reuse the conversation's `thread_id`. Allocate a separate, host-controlled thread for each conversation and isolate threads across users. The graph uses an in-memory checkpointer by default.
- [`run_advisor(request)`](core_adapter.py) is the deterministic path for a resolved registration request. It accepts [`AuditRequest`](../contracts.py) and returns `AuditReport`. The required inputs are `completed_course_ids`, `desired_course_ids`, and `message`. `academic_context` is optional.
- `AcademicContext` can include `completed_passed_credit_hours`, `department_approvals`, `is_final_semester`, `placement_exam_scores`, `exempted_course_ids`, `target_credit_hours`, and `study_level`. Preserve unknowns and omitted values. An explicitly empty completed-course list means the student confirmed completion of zero courses. An unknown completed-course history should go through clarification. Exemptions and completed courses have different meanings.
- The host should build graph input from student text and host-managed configuration. Keep checkpointers, `knowledge`, the state dictionary, fingerprints, and route fields under host control.

## Eligibility results

The shared [`AuditReport` contract](../contracts.py) has `checks`, `alternatives`, `retrieved_evidence`, `answer`, and `warnings`. The conversation graph returns [`AdvisorState`](state.py), which contains report fields alongside state used for orchestration.

Use current-turn Core `checks` for structured decisions. When using graph output, require a ready, [fresh result](freshness.py) from the Core path. Each `CourseCheck` has `course_id`, `status`, `missing_prerequisites`, `source_refs`, and `reason`, plus optional `unmet_conditions`. A `ConditionIssue` has a `code`, a `status` of `failed` or `unknown`, a `source_ref`, and a `reason`. Display reviewed reason text or map known codes to an appropriate student-facing label. Resolve any displayed source identifier against a team-approved reference list.

| Core status | Suggested display |
| --- | --- |
| `eligible` | مؤهلة حسب نتيجة Core الحالية. Explain that this is advisory. |
| `ineligible` | غير مؤهلة حالياً. Show any missing prerequisites or failed conditions returned by Core. |
| `already_completed` | المادة موجودة ضمن المواد المكتملة. |
| `needs_review` | تحتاج مراجعة. Explain the missing fact, incomplete coverage, or other uncertainty returned by Core. |

An alternative has `course_id`, `reason`, and `source_refs`. Present it as a suggestion. A blank `checks` or `missing_prerequisites` list does not establish eligibility or complete prerequisite coverage. The LLM, Catalog, and RG08 do not produce Core eligibility decisions.

## Turn outcomes and rendering

- Display the graph's `answer` as plain text. Catalog and syllabus responses currently use that field rather than a dedicated shared result object. A clarification may contain a model-suggested question. Treat it as text for obtaining input.
- When `needs_clarification` is true, show `clarification_question` or the safe `answer` and wait for a new student message. Ask for missing student facts the student can supply. Incomplete or unverified academic rules remain a Core review issue.
- Use `course_operation_outcomes` on the host to interpret partial results in mixed turns. Each operation has `operation`, `status`, and may include `canonical_course_id`, `original_reference`, and `reason_code`. `ready` means the operation completed. An eligibility decision, when available, comes from the corresponding Core check. `needs_clarification`, `blocked`, and `error` can coexist with a completed operation.
- A valid syllabus turn can leave `advisor_status` and `core_status` at `not_run`. The Knowledge node supplies the safe `answer` and operation outcome directly. Use the safe message for unavailable, limited-profile, or review-pending content. If Core returned a fresh result and the Advisor failed, [the fallback renderer](advisor_rendering.py) can still explain that result.
- If the host cannot obtain a usable result, display a generic retry message. Keep technical diagnostics and raw errors on the host. Never infer a decision from an empty result.

## Student-facing boundary

Build an allowlist at the host boundary. It can include the plain-text `answer`, a clarification prompt when needed, current Core display fields for checks and alternatives, and user-safe warnings or operation labels selected by the host. Review warnings before display because the graph can include technical diagnostics in `warnings`.

Keep the full `AdvisorState`, message and tool history, the request-understanding candidate, resolved request and academic inputs, fingerprints, draft, error fields, raw operation reasons, and checkpointer private to the host. Do not forward `retrieved_evidence` or `evidence_summary` to the frontend. The internal [RG08 KnowledgeAPI contract](../../data/knowledge/RG08_API_HANDOFF.md) keeps `answer` empty and `student_facing` false. The [Agent adapter](knowledge_adapter.py) reduces that response to an action and a fixed message. Evidence, profile context, and internal reasons from that API must stay out of UI responses and the Advisor LLM's context.

Use RTL layout for Arabic text and LTR isolation for course IDs inside it. Transport IDs as strings of seven ASCII digits, including leading zeroes such as `0114150`. Keep the course's verified display name separate from the canonical ID. Preserve plain-text escaping for Arabic, English, punctuation, and source labels.
