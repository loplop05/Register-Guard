
"""Regression tests for LLM completed-course grounding."""

import pytest

from src.agent.request_understanding import (
    RequestUnderstanding,
    RequestedCourseOperation,
    resolve_understood_request,
)


def resolve_with_candidate(message):
    operation = RequestedCourseOperation(
        operation="eligibility",
        course_reference="0142442",
    )

    candidate = RequestUnderstanding(
        relation_suggestion="new_request",
        scope="in_scope",
        requested_operations=[operation],
        completed_course_references=["0142232"],
        completed_courses_explicitly_empty=False,
    )

    return resolve_understood_request({
        "request_understanding_candidate": candidate.model_dump(mode="json"),
        "requested_course_operations": [
            operation.model_dump(mode="json")
        ],
        "active_request_messages": [message],
    })


@pytest.mark.parametrize("message", [
    "I am currently enrolled in 0142232 and want to register 0142442.",
    "\u0623\u0646\u0627 \u0645\u0633\u062c\u0644 \u062d\u0627\u0644\u064a\u0627 0142232 \u0648\u0628\u062f\u064a \u0623\u0633\u062c\u0644 0142442",
])
def test_currently_enrolled_is_not_completed(message):
    result = resolve_with_candidate(message)

    assert result["intake_status"] == "needs_clarification"
    assert result["resolved_request"] is None


def test_explicitly_completed_course_is_accepted():
    result = resolve_with_candidate(
        "I completed 0142232 and want to register 0142442."
    )

    assert result["intake_status"] == "ready"
    assert result["resolved_request"]["completed_course_ids"] == ["0142232"]

from src.agent.completed_course_grounding import completed_references_grounded


@pytest.mark.parametrize("message", [
    "I have not passed 0142232",
    "I completed enrollment for 0142232",
    "\u0645\u0627 \u0646\u062c\u062d\u062a \u0641\u064a 0142232",
])
def test_negated_or_administrative_completion_is_rejected(message):
    assert completed_references_grounded(
        ["0142232"], message
    ) is False

@pytest.mark.parametrize(
    "label,references,message,expected",
    [
        (
            "two_completed",
            ["0142231", "0142232"],
            "I passed 0142231 and 0142232.",
            True,
        ),
        (
            "contradictory",
            ["0142232"],
            "I passed 0142232, but I did not pass 0142232.",
            False,
        ),
        (
            "correction",
            ["0142232"],
            "I completed 0142232? No, I failed it.",
            False,
        ),
        (
            "application",
            ["0142232"],
            "I completed my application for 0142232.",
            False,
        ),
        (
            "reviewed_alias",
            ["Machine Learning"],
            "I passed ML 1.",
            True,
        ),
    ],
)
def test_advanced_completed_course_grounding(
    label, references, message, expected
):
    assert completed_references_grounded(
        references, message
    ) is expected, label

def test_arabic_indic_and_persian_digits_grounding():
    from src.agent.completed_course_grounding import (
        _DIGITS,
        completed_references_grounded,
    )

    cid = "0142232"

    variants = [
        "".join(chr(0x0660 + int(d)) for d in cid),
        "".join(chr(0x06F0 + int(d)) for d in cid),
    ]

    assert len(_DIGITS) == 20

    for written in variants:
        assert written.translate(_DIGITS) == cid
        assert completed_references_grounded(
            [cid], f"I passed {written}."
        )
        assert completed_references_grounded(
            [cid],
            "\u0646\u062c\u062d\u062a \u0641\u064a " + written,
        )


def test_unicode_digits_cannot_bypass_completion_safety():
    from src.agent.completed_course_grounding import (
        completed_references_grounded,
    )

    cid = "0142232"

    variants = [
        "".join(chr(0x0660 + int(d)) for d in cid),
        "".join(chr(0x06F0 + int(d)) for d in cid),
    ]

    for written in variants:
        assert not completed_references_grounded(
            [cid], f"I am currently enrolled in {written}."
        )
        assert not completed_references_grounded(
            [cid], f"I did not pass {written}."
        )

def test_completed_course_clarification_encoding():
    import ast
    from pathlib import Path

    path = Path("src/agent/request_understanding.py")
    tree = ast.parse(path.read_text(encoding="utf-8-sig"))

    resolver = next(
        node for node in tree.body
        if isinstance(node, ast.FunctionDef)
        and node.name == "resolve_understood_request"
    )

    guards = [
        node for node in ast.walk(resolver)
        if isinstance(node, ast.If)
        and isinstance(node.test, ast.UnaryOp)
        and isinstance(node.test.op, ast.Not)
        and isinstance(node.test.operand, ast.Call)
        and isinstance(node.test.operand.func, ast.Name)
        and node.test.operand.func.id == "completed_references_grounded"
    ]

    assert len(guards) == 1

    returned = guards[0].body[0]
    assert isinstance(returned, ast.Return)
    assert isinstance(returned.value, ast.Dict)

    fields = {
        key.value: value
        for key, value in zip(
            returned.value.keys,
            returned.value.values,
        )
        if isinstance(key, ast.Constant)
        and isinstance(key.value, str)
    }

    message = ast.literal_eval(fields["clarification_question"])

    assert "\u0646\u062c\u062d\u062a" in message
    assert "\u0627\u0644\u0645\u0633\u062c\u0644\u0629" in message
    assert "?" not in message
    assert any("\u0600" <= c <= "\u06ff" for c in message)
