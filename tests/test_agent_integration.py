"""Synthetic end-to-end checks for the merged Agent/Core boundary."""

from __future__ import annotations

import unittest
from unittest.mock import patch

from langchain_core.messages import AIMessage, HumanMessage

from src.agent.advisor_models import AdvisorDraft, EligibilityClaim
from src.agent.advisor_rendering import (
    render_advisor_fallback,
    render_validated_advisor_answer,
)
from src.agent.advisor_validation import (
    validate_captured_advisor_draft,
    validate_eligibility_draft,
)
from src.agent.core_adapter import run_core_for_ready_intake
from src.agent.graph import build_advisor_graph
from src.agent.request_understanding import (
    RequestUnderstanding,
    RequestedCourseOperation,
    resolve_understood_request,
)
from src.agent.core_adapter import run_advisor


def _candidate(
    course_reference: str,
    *,
    completed_course_references: list[str] | None = None,
    completed_courses_explicitly_empty: bool = False,
) -> RequestUnderstanding:
    return RequestUnderstanding(
        relation_suggestion="new_request",
        scope="in_scope",
        requested_operations=[
            RequestedCourseOperation(
                operation="eligibility",
                course_reference=course_reference,
            )
        ],
        completed_course_references=completed_course_references or [],
        completed_courses_explicitly_empty=completed_courses_explicitly_empty,
    )


def _resolve(candidate: RequestUnderstanding, message: str) -> dict:
    return resolve_understood_request(
        {
            "request_understanding_candidate": candidate.model_dump(mode="json"),
            "requested_course_operations": [
                operation.model_dump(mode="json")
                for operation in candidate.requested_operations
            ],
            "active_request_messages": [message],
        }
    )


def _core_state(candidate: RequestUnderstanding, message: str) -> dict:
    resolution = _resolve(candidate, message)
    state = {
        "active_request_messages": [message],
        "warnings": [],
        **resolution,
    }
    return {**state, **run_core_for_ready_intake(state)}


def _validated_answer_state(state: dict) -> tuple[dict, dict]:
    check = state["checks"][0]
    draft = AdvisorDraft(
        intent="eligibility",
        eligibility_claims=[
            EligibilityClaim(
                course_id=check["course_id"],
                status=check["status"],
                missing_prerequisites=check["missing_prerequisites"],
                source_refs=check["source_refs"],
                explanation="Synthetic claim for integration testing.",
            )
        ],
        proposed_answer="Synthetic explanation based on the Core result.",
    )
    state_with_draft = {
        **state,
        "advisor_intent": "eligibility",
        "advisor_status": "running",
        "advisor_draft": draft.model_dump(mode="json"),
    }
    validation = validate_captured_advisor_draft(state_with_draft)
    rendered = render_validated_advisor_answer(
        {**state_with_draft, **validation}
    )
    return validation, rendered


class AgentIntegrationTests(unittest.TestCase):
    def test_full_graph_with_fake_models_reaches_report(self) -> None:
        message = (
            "I completed Fundamentals of Artificial Intelligence and want it again."
        )
        candidate = _candidate(
            "Fundamentals of Artificial Intelligence",
            completed_course_references=[
                "Fundamentals of Artificial Intelligence"
            ],
        )
        expected_report = run_advisor(
            {
                "completed_course_ids": ["0142231"],
                "desired_course_ids": ["0142231"],
                "message": message,
            }
        )
        expected_check = expected_report["checks"][0]
        draft = AdvisorDraft(
            intent="eligibility",
            eligibility_claims=[
                EligibilityClaim(
                    course_id=expected_check["course_id"],
                    status=expected_check["status"],
                    missing_prerequisites=expected_check["missing_prerequisites"],
                    source_refs=expected_check["source_refs"],
                )
            ],
            proposed_answer="Synthetic graph explanation based on Core.",
        )

        class FakeStructuredModel:
            def bind(self, **_: object) -> "FakeStructuredModel":
                return self

            def invoke(self, _messages: object) -> RequestUnderstanding:
                return candidate

        class FakeUnderstandingModel:
            def with_structured_output(
                self,
                _schema: object,
                *,
                method: str,
                include_raw: bool = False,
            ) -> FakeStructuredModel:
                self.method = method
                self.include_raw = include_raw
                return FakeStructuredModel()

        class FakeAdvisorModel:
            def bind_tools(self, _tools: object, **_kwargs: object) -> "FakeAdvisorModel":
                return self

            def bind(self, **_: object) -> "FakeAdvisorModel":
                return self

            def invoke(self, _messages: object) -> AIMessage:
                return AIMessage(
                    content="",
                    tool_calls=[
                        {
                            "name": "submit_advisor_answer_tool",
                            "args": draft.model_dump(mode="json"),
                            "id": "synthetic-submit-1",
                            "type": "tool_call",
                        }
                    ],
                )

        graph = build_advisor_graph()
        with (
            patch(
                "src.agent.intake.get_llm",
                return_value=FakeUnderstandingModel(),
            ),
            patch(
                "src.agent.advisor_nodes.get_llm",
                return_value=FakeAdvisorModel(),
            ),
        ):
            result = graph.invoke(
                {"messages": [HumanMessage(content=message)]},
                {"configurable": {"thread_id": "synthetic-am08"}},
            )

        self.assertEqual(result["core_status"], "ready")
        self.assertEqual(result["advisor_status"], "ready")
        self.assertEqual(result["checks"][0]["status"], "already_completed")
        self.assertTrue(result["answer"])

    def test_valid_name_match_reaches_core_and_rendering(self) -> None:
        candidate = _candidate(
            "Fundamentals of Artificial Intelligence",
            completed_course_references=[
                "Fundamentals of Artificial Intelligence"
            ],
        )
        state = _core_state(
            candidate,
            "I completed Fundamentals of Artificial Intelligence and want it again.",
        )

        self.assertEqual(state["intake_status"], "ready")
        self.assertEqual(state["resolved_request"]["desired_course_ids"], ["0142231"])
        self.assertEqual(state["core_status"], "ready")
        self.assertEqual(state["checks"][0]["status"], "already_completed")

        validation, rendered = _validated_answer_state(state)
        self.assertEqual(validation["advisor_status"], "ready")
        self.assertEqual(rendered["advisor_status"], "ready")
        self.assertTrue(rendered["answer"])

    def test_missing_special_facts_stays_needs_review(self) -> None:
        candidate = _candidate(
            "Field Training",
            completed_course_references=["0142231"],
        )
        state = _core_state(
            candidate,
            "I completed 0142231 and want Field Training.",
        )

        self.assertEqual(state["resolved_request"]["desired_course_ids"], ["0142490"])
        self.assertEqual(state["checks"][0]["status"], "needs_review")

        validation, rendered = _validated_answer_state(state)
        self.assertEqual(validation["advisor_status"], "ready")
        self.assertEqual(rendered["advisor_status"], "ready")
        self.assertTrue(rendered["answer"])

    def test_unknown_course_stops_before_core_and_asks_for_clarification(self) -> None:
        candidate = _candidate(
            "Not a real course",
            completed_courses_explicitly_empty=True,
        )
        resolution = _resolve(
            candidate,
            "I completed no courses and want Not a real course.",
        )

        self.assertEqual(resolution["intake_status"], "needs_clarification")
        self.assertIsNone(resolution["resolved_request"])
        fallback = render_advisor_fallback(
            {"advisor_intent": "eligibility", **resolution}
        )
        self.assertEqual(fallback["advisor_status"], "not_run")
        self.assertTrue(fallback["answer"])

    def test_advisor_cannot_change_core_status(self) -> None:
        candidate = _candidate(
            "Field Training",
            completed_course_references=["0142231"],
        )
        state = _core_state(
            candidate,
            "I completed 0142231 and want Field Training.",
        )
        check = state["checks"][0]
        tampered_draft = AdvisorDraft(
            intent="eligibility",
            eligibility_claims=[
                EligibilityClaim(
                    course_id=check["course_id"],
                    status="eligible",
                    missing_prerequisites=check["missing_prerequisites"],
                    source_refs=check["source_refs"],
                )
            ],
            proposed_answer="The course is eligible.",
        )

        errors = validate_eligibility_draft(
            tampered_draft,
            {
                "checks": state["checks"],
                "alternatives": state["alternatives"],
                "retrieved_evidence": state["retrieved_evidence"],
                "answer": state["answer"],
                "warnings": state["warnings"],
            },
        )
        self.assertTrue(any("status" in error.lower() for error in errors))


if __name__ == "__main__":
    unittest.main()
