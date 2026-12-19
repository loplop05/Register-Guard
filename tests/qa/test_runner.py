"""Guard QA evidence against partial runs and environment changes."""
import json

from tests.qa.__main__ import STAGES, fingerprint, write_report


def test_partial_run_marks_every_unfinished_stage(tmp_path):
    state = {'commit': 'test', 'fingerprint': 'test', 'results': {'qa': {'status': 'PASS'}},
             'manual_gates': {'browser': {'status': 'NOT_RUN'}}}
    write_report(tmp_path, state, {'course_count': 0, 'relationship_count': 0, 'issues': []})
    report = (tmp_path / 'QA_REPORT.md').read_text()
    defects = json.loads((tmp_path / 'defects.json').read_text())['defects']
    assert report.count('| NOT_RUN |') == len(STAGES) - 1
    assert {entry['area'] for entry in defects} == set(STAGES) - {'qa'}


def test_pytest_options_invalidate_checkpoint(monkeypatch):
    before = fingerprint()
    monkeypatch.setenv('PYTEST_ADDOPTS', '-k definitely_no_matching_tests')
    assert fingerprint() != before


