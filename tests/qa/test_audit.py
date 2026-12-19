"""Cross-check source structure and alternative safety on the real catalog."""
from src.core.alternatives import find_alternatives
from src.core.catalog import load_catalog
from src.core.checker import check_eligibility
from tests.qa.catalog_audit import audit


def test_catalog_structure():
    result = audit()
    assert result['course_count'] > 0
    assert not result['issues'], result['issues']


def test_alternatives_are_safe_and_repeatable():
    courses, prerequisites = load_catalog()
    completed, desired = ['0125130'], ['0112120']
    first = find_alternatives(completed, desired, courses, prerequisites)
    assert first == find_alternatives(completed, desired, courses, prerequisites)
    assert len(first) <= 3
    ids = [item['course_id'] for item in first]
    assert not set(ids) & set(completed + desired)
    for cid in ids:
        result = check_eligibility(completed, [*desired, cid], courses, prerequisites)[-1]
        assert result['status'] == 'eligible'
        assert result['source_refs']
