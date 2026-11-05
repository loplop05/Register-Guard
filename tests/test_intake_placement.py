"""Placement-score Intake grounding regression tests."""

import pytest

from src.agent.intake import (
    AcademicContextExtraction,
    AcademicContextGroundingError,
    _ground_academic_context,
)


def test_explicit_computer_placement_score_is_accepted():
    extraction = AcademicContextExtraction(
        placement_exam_scores={"computer": 85}
    )

    context = _ground_academic_context(
        extraction,
        "جبت 85 في امتحان مستوى الحاسوب وبدي أسجل 0142231",
        ["0142231"],
    )

    assert context is not None
    assert context["placement_exam_scores"] == {"computer": 85}


def test_unstated_placement_score_is_rejected():
    extraction = AcademicContextExtraction(
        placement_exam_scores={"computer": 85}
    )

    with pytest.raises(AcademicContextGroundingError):
        _ground_academic_context(
            extraction,
            "قدمت امتحان مستوى الحاسوب وبدي أسجل 0142231",
            ["0142231"],
        )


def test_ambiguous_placement_exam_is_rejected():
    extraction = AcademicContextExtraction(
        placement_exam_scores={"computer": 85}
    )

    with pytest.raises(AcademicContextGroundingError):
        _ground_academic_context(
            extraction,
            "جبت 85 في امتحان المستوى وبدي أسجل 0142231",
            ["0142231"],
        )


@pytest.mark.parametrize(
    "message",
    [
        "I scored 85 in computer placement exam and want 0142231",
        "\u062c\u0628\u062a \u0668\u0665 \u0641\u064a \u0627\u0645\u062a\u062d\u0627\u0646 \u0645\u0633\u062a\u0648\u0649 \u0627\u0644\u062d\u0627\u0633\u0648\u0628",
    ],
)
def test_english_and_arabic_digit_scores_are_accepted(message):
    extraction = AcademicContextExtraction(
        placement_exam_scores={"computer": 85}
    )
    context = _ground_academic_context(
        extraction, message, ["0142231"]
    )
    assert context["placement_exam_scores"] == {"computer": 85}


def test_conflicting_scores_are_rejected():
    extraction = AcademicContextExtraction(
        placement_exam_scores={"computer": 85}
    )
    with pytest.raises(AcademicContextGroundingError):
        _ground_academic_context(
            extraction,
            "85 in computer placement exam and 90 in computer placement exam",
            ["0142231"],
        )


def test_score_for_different_exam_is_rejected():
    extraction = AcademicContextExtraction(
        placement_exam_scores={"computer": 85}
    )
    with pytest.raises(AcademicContextGroundingError):
        _ground_academic_context(
            extraction,
            "85 in english placement exam",
            ["0142231"],
        )


def test_out_of_range_score_is_rejected():
    from src.core.academic_rules import load_academic_rules

    invalid_score = load_academic_rules().placement_score_max + 1
    extraction = AcademicContextExtraction(
        placement_exam_scores={"computer": invalid_score}
    )
    with pytest.raises(AcademicContextGroundingError):
        _ground_academic_context(
            extraction,
            f"{invalid_score} in computer placement exam",
            ["0142231"],
        )


def test_multiple_distinct_exams_are_supported():
    extraction = AcademicContextExtraction(
        placement_exam_scores={"computer": 85, "english": 90}
    )
    context = _ground_academic_context(
        extraction,
        "85 in computer placement exam and 90 in english placement exam",
        ["0142231"],
    )
    assert context["placement_exam_scores"] == {
        "computer": 85,
        "english": 90,
    }
