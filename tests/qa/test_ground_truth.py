"""Expected outcomes transcribed from project rules and prerequisite rows.

These are project-level expectations, not independent university certification.
"""
import json
from pathlib import Path

import pytest

from src.core.catalog import load_catalog
from src.core.checker import check_eligibility

CASES = json.loads((Path(__file__).resolve().parents[2] / 'data/demo/qa/cases.json').read_text())


@pytest.fixture(scope='module')
def catalog():
    return load_catalog()


@pytest.mark.parametrize('case', CASES, ids=[case[0] for case in CASES])
def test_project_ground_truth(case, catalog):
    _, course, completed, context, expected, basis = case
    result, = check_eligibility(completed, [course], *catalog, academic_context=context)
    assert result['status'] == expected
    assert basis
    if expected == 'eligible':
        assert result['source_refs'], 'eligible decision must cite its rule'
        assert basis in result['source_refs'], 'decision must reference the expected project rule'
    if expected == 'needs_review':
        assert result.get('unmet_conditions') or result.get('missing_prerequisites')


def test_case_inventory():
    assert len(CASES) >= 30
    assert len({case[0] for case in CASES}) == len(CASES)
    assert len({json.dumps(case[1:5], sort_keys=True) for case in CASES}) == len(CASES)
    assert {case[4] for case in CASES} == {'eligible', 'ineligible', 'already_completed', 'needs_review'}
