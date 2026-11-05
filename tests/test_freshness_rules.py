"""Regression tests for academic-rule freshness fingerprints."""

from dataclasses import replace

import pytest

from src.agent.freshness import build_catalog_fingerprint
from src.core.academic_rules import load_academic_rules


@pytest.mark.parametrize(
    "field",
    [
        "maximum_major_elective_courses",
        "remedial_waiver_min_score",
        "following_course_waiver_min_score",
    ],
)
def test_academic_rule_change_invalidates_fingerprint(field):
    rules = load_academic_rules()

    modified_rules = replace(
        rules,
        **{field: getattr(rules, field) + 1},
    )

    original = build_catalog_fingerprint(
        {}, [], academic_rules=rules
    )

    modified = build_catalog_fingerprint(
        {}, [], academic_rules=modified_rules
    )

    assert original != modified, (
        f"Changing {field} must invalidate cached Core results"
    )

def test_nested_placement_exam_change_invalidates_fingerprint():
    rules = load_academic_rules()
    exam_name, exam_rule = next(iter(rules.placement_exams.items()))

    new_id = (
        "9999999"
        if exam_rule.following_course_id != "9999999"
        else "8888888"
    )

    modified_exams = dict(rules.placement_exams)
    modified_exams[exam_name] = replace(
        exam_rule,
        following_course_id=new_id,
    )

    modified_rules = replace(
        rules,
        placement_exams=modified_exams,
    )

    assert build_catalog_fingerprint(
        {}, [], academic_rules=rules
    ) != build_catalog_fingerprint(
        {}, [], academic_rules=modified_rules
    )


def test_placement_exam_order_does_not_change_fingerprint():
    rules = load_academic_rules()

    reordered_rules = replace(
        rules,
        placement_exams=dict(
            reversed(list(rules.placement_exams.items()))
        ),
    )

    assert build_catalog_fingerprint(
        {}, [], academic_rules=rules
    ) == build_catalog_fingerprint(
        {}, [], academic_rules=reordered_rules
    )
