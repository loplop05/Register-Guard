
"""Regression test for legacy Intake completed-course safety."""

from unittest.mock import patch

from langchain_core.messages import HumanMessage

from src.agent.intake import IntakeExtraction, extract_intake_data


def test_legacy_intake_rejects_currently_enrolled_as_completed():
    message = (
        "I am currently enrolled in 0142232 "
        "and want to register 0142442."
    )

    extraction = IntakeExtraction(
        completed_course_ids=["0142232"],
        completed_courses_explicitly_empty=False,
        desired_course_ids=["0142442"],
        needs_clarification=False,
        clarification_question=None,
    )

    class FakeLLM:
        def with_structured_output(self, *args, **kwargs):
            return self

        def bind(self, **kwargs):
            return self

        def invoke(self, *args, **kwargs):
            return extraction

    with patch("src.agent.intake.get_llm", return_value=FakeLLM()):
        result = extract_intake_data({
            "messages": [HumanMessage(content=message)]
        })

    assert result["intake_status"] == "needs_clarification"
    assert result["resolved_request"] is None

import pytest


@pytest.mark.parametrize(
    "message, completed_ids, references",
    [
        (
            "I passed 0142232 and want to register 0142442.",
            ["0142232"],
            [],
        ),
        (
            "\u0623\u0646\u0627 \u0646\u062c\u062d\u062a \u0641\u064a 0142232 \u0648\u0628\u062f\u064a \u0623\u0633\u062c\u0644 0142442",
            ["0142232"],
            [],
        ),
        (
            "I passed ML 1 and want to register 0142442.",
            [],
            ["ML 1"],
        ),
    ],
)
def test_legacy_intake_accepts_grounded_completion(
    message, completed_ids, references
):
    extraction = IntakeExtraction(
        completed_course_ids=completed_ids,
        completed_course_references=references,
        completed_courses_explicitly_empty=False,
        desired_course_ids=["0142442"],
        needs_clarification=False,
        clarification_question=None,
    )

    class FakeLLM:
        def with_structured_output(self, *args, **kwargs):
            return self

        def bind(self, **kwargs):
            return self

        def invoke(self, *args, **kwargs):
            return extraction

    with patch("src.agent.intake.get_llm", return_value=FakeLLM()):
        result = extract_intake_data({
            "messages": [HumanMessage(content=message)]
        })

    assert result["intake_status"] == "ready"
    assert result["resolved_request"]["completed_course_ids"] == ["0142232"]
    assert result["resolved_request"]["desired_course_ids"] == ["0142442"]
