"""Synthetic regressions for the November Core safety review."""

import json
from itertools import permutations
from pathlib import Path

import pytest

from src.core.academic_rules import AcademicRulesValidationError, load_academic_rules
from src.core.alternatives import find_alternatives
from src.core.catalog import validate_catalog
from src.core.checker import check_eligibility
from src.core.context_rules import resolve_placement_exemptions
from tests.test_special_rules import make_course, make_prerequisite


@pytest.fixture
def rules():
    return load_academic_rules()


def write_rules(tmp_path, mutate):
    data = json.loads(Path('data/plan/academic_rules.json').read_text(encoding='utf-8-sig'))
    mutate(data)
    path = tmp_path / 'academic_rules.json'
    path.write_text(json.dumps(data), encoding='utf-8')
    return path


@pytest.mark.parametrize('order', [p for p in permutations(range(3)) if p != (0, 1, 2)])
def test_placement_actions_must_follow_score_order(tmp_path, order):
    def mutate(data):
        results = data['placement_exams']['results']
        actions = [result['action'] for result in results]
        for result, index in zip(results, order):
            result['action'] = actions[index]

    path = write_rules(tmp_path, mutate)
    with pytest.raises(AcademicRulesValidationError, match='placement.*order'):
        load_academic_rules(path)


def test_shuffled_rows_preserve_valid_placement_outcomes(tmp_path):
    path = write_rules(tmp_path, lambda data: data['placement_exams']['results'].reverse())
    rules = load_academic_rules(path)
    for score in (0, 49, 50, 79, 80, 100):
        for exam, rule in rules.placement_exams.items():
            exemptions = resolve_placement_exemptions(
                {'placement_exam_scores': {exam: score}}, rules
            )
            expected = set()
            if score >= 50:
                expected.add(rule.remedial_course_id)
            if score >= 80:
                expected.add(rule.following_course_id)
            assert exemptions == expected


@pytest.mark.parametrize('section', ['root', 'credit', 'final_semester'])
def test_rule_sources_cannot_be_missing(tmp_path, section):
    def mutate(data):
        target = data
        if section == 'credit':
            target = data['credit_and_approval_conditions']
        elif section == 'final_semester':
            target = next(iter(data['course_specific_registration_conditions'].values()))
        del target['source_ref']

    path = write_rules(tmp_path, mutate)
    with pytest.raises(AcademicRulesValidationError, match='source_ref'):
        load_academic_rules(path)


@pytest.mark.parametrize('coverage', ['false', 'true', 0, 1, None, [], {}])
def test_checker_rejects_non_boolean_coverage(coverage, rules):
    courses = {'1000001': make_course('1000001')}
    courses['1000001']['prerequisite_coverage_complete'] = coverage
    check = check_eligibility([], ['1000001'], courses, [], academic_rules=rules)[0]
    assert check['status'] == 'needs_review'
    assert check['unmet_conditions']
    assert find_alternatives([], [], courses, [], academic_rules=rules) == []


@pytest.mark.parametrize('field,value', [
    ('course_id', '1000002'), ('name_ar', 3), ('name_ar', '  '),
    ('credits', True), ('credits', -1), ('category', None),
    ('source_ref', ''), ('source_ref', '  '), ('source_ref', 7),
    ('review_status', []), ('prerequisite_review_status', {}),
])
def test_checker_rejects_malformed_course_records(field, value, rules):
    courses = {'1000001': make_course('1000001')}
    courses['1000001'][field] = value
    check = check_eligibility([], ['1000001'], courses, [], academic_rules=rules)[0]
    assert check['status'] == 'needs_review'
    assert check['unmet_conditions']


@pytest.mark.parametrize('field', ['source_ref', 'name_ar', 'credits', 'category'])
def test_checker_rejects_missing_course_fields(field, rules):
    course = make_course('1000001')
    del course[field]
    assert check_eligibility([], ['1000001'], {'1000001': course}, [],
                             academic_rules=rules)[0]['status'] == 'needs_review'


def test_unknown_credits_and_missing_legacy_coverage_remain_supported(rules):
    course = make_course('1000001')
    course['credits'] = None
    assert check_eligibility([], ['1000001'], {'1000001': course}, [],
                             academic_rules=rules)[0]['status'] == 'eligible'
    del course['prerequisite_coverage_complete']
    check = check_eligibility([], ['1000001'], {'1000001': course}, [],
                              academic_rules=rules)[0]
    assert check['status'] == 'needs_review'
    assert check['unmet_conditions'][0]['code'] == 'prerequisite_coverage'


def test_malformed_unrequested_record_blocks_decisions(rules):
    courses = {cid: make_course(cid) for cid in ('1000001', '1000002')}
    courses['1000001']['category'] = None
    check = check_eligibility(['1000001'], ['1000002'], courses, [],
                              academic_rules=rules)[0]
    assert check['status'] == 'needs_review'
    assert check['source_refs'] == []


@pytest.mark.parametrize('field,value', [
    ('source_ref', ''), ('source_ref', '  '), ('source_ref', 7),
    ('required_course_id', 1000001), ('required_course_id', []),
    ('course_id', None), ('review_status', {}),
])
def test_checker_rejects_malformed_prerequisite_records(field, value, rules):
    courses = {cid: make_course(cid) for cid in ('1000001', '1000002')}
    prerequisite = make_prerequisite('1000002', '1000001')
    prerequisite[field] = value
    check = check_eligibility(['1000001'], ['1000002'], courses, [prerequisite],
                              academic_rules=rules)[0]
    assert check['status'] == 'needs_review'


@pytest.mark.parametrize('courses,prerequisites', [
    (None, []), ([], []), ({'1000001': None}, []),
    ({1000001: make_course('1000001')}, []),
    ({'1000001': make_course('1000001')}, None),
    ({'1000001': make_course('1000001')}, [None]),
    ({'1000001': make_course('1000001')}, [{}]),
])
def test_boundary_rejects_invalid_containers_without_crashing(courses, prerequisites, rules):
    assert validate_catalog(courses, prerequisites)
    check = check_eligibility([], ['1000001'], courses, prerequisites,
                              academic_rules=rules)[0]
    assert check['status'] == 'needs_review'


@pytest.mark.parametrize('kind', ['duplicate', 'cycle', 'self_reference', 'missing_source'])
def test_checker_validates_prerequisite_graph(kind, rules):
    courses = {cid: make_course(cid) for cid in ('1000001', '1000002')}
    edge = make_prerequisite('1000002', '1000001')
    prerequisites = [edge]
    if kind == 'duplicate':
        prerequisites.append(dict(edge))
    elif kind == 'cycle':
        prerequisites.append(make_prerequisite('1000001', '1000002'))
    elif kind == 'self_reference':
        edge['required_course_id'] = '1000002'
    else:
        del edge['source_ref']
    checks = check_eligibility(['1000001'], ['1000002'], courses, prerequisites,
                               academic_rules=rules)
    assert checks[0]['status'] == 'needs_review'


def test_external_completed_prerequisite_stays_unresolved(rules):
    courses = {'1000002': make_course('1000002')}
    check = check_eligibility(['1000001'], ['1000002'], courses,
                              [make_prerequisite('1000002', '1000001')],
                              academic_rules=rules)[0]
    assert check['status'] == 'needs_review'
    assert check['missing_prerequisites'] == ['1000001']


@pytest.mark.parametrize('completed_ids', [
    '1000001', None, ['bad'], [123], {'course': '1000001'},
])
def test_malformed_completed_input_stays_needs_review(completed_ids, rules):
    courses = {'1000001': make_course('1000001')}

    check = check_eligibility(completed_ids, ['1000001'], courses, [],
                              academic_rules=rules)[0]

    assert check['status'] == 'needs_review'
    assert check['unmet_conditions'][0]['code'] == 'invalid_course_id'
    assert find_alternatives(completed_ids, [], courses, [],
                             academic_rules=rules) == []


def test_unknown_completed_course_stays_needs_review(rules):
    courses = {'1000001': make_course('1000001')}

    check = check_eligibility(['9999999'], ['1000001'], courses, [],
                              academic_rules=rules)[0]

    assert check['status'] == 'needs_review'
    assert check['unmet_conditions'][0]['code'] == 'unknown_course'
    assert find_alternatives(['9999999'], [], courses, [],
                             academic_rules=rules) == []


@pytest.mark.parametrize('desired_ids', [
    '1000001', None, {'course': '1000001'}, ['bad'],
])
def test_malformed_desired_container_stays_needs_review(desired_ids, rules):
    courses = {'1000001': make_course('1000001')}

    checks = check_eligibility([], desired_ids, courses, [],
                               academic_rules=rules)

    assert len(checks) == 1
    assert checks[0]['status'] == 'needs_review'
    assert checks[0]['unmet_conditions'][0]['code'] == 'invalid_course_id'
    assert find_alternatives([], desired_ids, courses, [],
                             academic_rules=rules) == []


@pytest.mark.parametrize('academic_context', [
    'bad',
    [],
    {'completed_passed_credit_hours': '90'},
    {'department_approvals': []},
    {'department_approvals': {'1000001': 'maybe'}},
    {'is_final_semester': 'maybe'},
    {'placement_exam_scores': {'computer': 'bad'}},
    {'exempted_course_ids': ['bad']},
    {'target_credit_hours': -1},
    {'study_level': ''},
])
def test_malformed_academic_context_fails_closed(rules, academic_context):
    check = check_eligibility(
        [],
        ['1000001'],
        {'1000001': make_course('1000001')},
        [],
        academic_context=academic_context,
        academic_rules=rules,
    )[0]
    assert check['status'] == 'needs_review'
    assert check['unmet_conditions'][0]['code'] == 'academic_context'


@pytest.mark.parametrize('academic_context', [
    {'department_approvals': {'1000001': []}},
    {'is_final_semester': []},
])
def test_unhashable_academic_context_fails_closed(rules, academic_context):
    check = check_eligibility(
        [],
        ['1000001'],
        {'1000001': make_course('1000001')},
        [],
        academic_context=academic_context,
        academic_rules=rules,
    )[0]
    assert check['status'] == 'needs_review'
    assert check['unmet_conditions'][0]['code'] == 'academic_context'


@pytest.mark.parametrize('score', [-1, 101])
def test_out_of_range_placement_score_fails_closed_for_ordinary_course(rules, score):
    check = check_eligibility(
        [],
        ['1000001'],
        {'1000001': make_course('1000001')},
        [],
        academic_context={'placement_exam_scores': {'computer': score}},
        academic_rules=rules,
    )[0]
    assert check['status'] == 'needs_review'
    assert check['unmet_conditions'][0]['code'] == 'academic_context'


def test_unreviewed_completed_prerequisite_stays_needs_review(rules):
    courses = {
        '1000001': make_course('1000001'),
        '1000002': make_course('1000002'),
    }
    courses['1000001']['review_status'] = 'needs_review'
    check = check_eligibility(
        ['1000001'],
        ['1000002'],
        courses,
        [make_prerequisite('1000002', '1000001')],
        academic_rules=rules,
    )[0]
    assert check['status'] == 'needs_review'
    assert check['missing_prerequisites'] == ['1000001']
    assert check['unmet_conditions'][0]['code'] == 'course_review'


@pytest.mark.parametrize('with_prerequisite', [False, True])
def test_successful_restricted_course_explains_and_cites_passed_conditions(rules, with_prerequisite):
    courses = {cid: make_course(cid) for cid in ('0142490', '1000001')}
    prerequisites = [make_prerequisite('0142490', '1000001')] if with_prerequisite else []
    check = check_eligibility(['1000001'], ['0142490'], courses, prerequisites,
                              academic_context={'completed_passed_credit_hours': 90,
                                                'department_approvals': {'0142490': 'yes'}},
                              academic_rules=rules)[0]
    assert check['status'] == 'eligible'
    assert check['unmet_conditions'] == []
    assert '90' in check['reason']
    assert 'department approval' in check['reason'].lower()
    assert rules.credit_approval_source_ref in check['source_refs']
    assert courses['0142490']['source_ref'] in check['source_refs']
    if with_prerequisite:
        assert prerequisites[0]['source_ref'] in check['source_refs']


@pytest.mark.parametrize('course_id,category,context,source_field,reason_text', [
    ('0420101', 'university_required', {'is_final_semester': 'yes'},
     'final_semester_source_refs', 'final semester'),
    ('1000001', 'major_elective', {}, 'elective_source_ref', 'major elective'),
    ('0120001', 'remedial', {'placement_exam_scores': {'computer': 0}},
     'placement_source_ref', 'placement'),
])
def test_other_successful_conditions_are_explained_and_cited(
    rules, course_id, category, context, source_field, reason_text
):
    check = check_eligibility([], [course_id],
                              {course_id: make_course(course_id, category=category)}, [],
                              academic_context=context, academic_rules=rules)[0]
    source = getattr(rules, source_field)
    if isinstance(source, dict):
        source = source[course_id]
    assert check['status'] == 'eligible'
    assert check['unmet_conditions'] == []
    assert source in check['source_refs']
    assert reason_text in check['reason'].lower()
