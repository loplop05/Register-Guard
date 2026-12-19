"""Run resumable QA checks without changing product files."""
import argparse
import hashlib
import importlib.metadata
import importlib.util
import json
import os
import platform
import re
import shutil
import subprocess
import sys
import time
from pathlib import Path
from xml.etree import ElementTree

from tests.qa.catalog_audit import audit
from tests.qa.browser import run_browser

ROOT = Path(__file__).resolve().parents[2]
DEFAULT = ROOT / '.pytest_cache/registerguard-qa'
STAGES = ('qa', 'core', 'integration', 'python-full', 'frontend-unit',
          'frontend-lint', 'frontend-types', 'frontend-build')


def npm_command(*args, windows=None):
    """Resolve npm on Windows where the Node installer supplies npm.cmd."""
    if windows is None:
        windows = os.name == 'nt'
    executable = shutil.which('npm.cmd') if windows else 'npm'
    if not executable:
        raise FileNotFoundError('npm.cmd was not found on PATH')
    return [executable, *args]


def fingerprint():
    files = subprocess.check_output(['git', 'ls-files', '-z', '--cached', '--others',
                                     '--exclude-standard'], cwd=ROOT).decode().split('\0')
    digest = hashlib.sha256()
    digest.update(subprocess.check_output(['git', 'rev-parse', 'HEAD'], cwd=ROOT))
    for name in sorted(set(files)):
        if not name.startswith(('src/', 'tests/', 'data/plan/', 'data/demo/',
                                'data/knowledge/', 'frontend/src/', 'scripts/')):
            continue
        path = ROOT / name
        if path.is_file() and path.suffix in {'.py', '.csv', '.json', '.tsx', '.ts', '.css', '.mjs', '.pdf'}:
            digest.update(name.encode() + b'\0' + hashlib.sha256(path.read_bytes()).digest())
    for name in ('pytest.ini', 'requirements.txt', 'requirements-rg08.txt', 'frontend/package-lock.json'):
        digest.update((ROOT / name).read_bytes())
    packages = sorted(f'{d.metadata["Name"]}={d.version}' for d in importlib.metadata.distributions())
    digest.update(json.dumps([platform.platform(), sys.version, packages]).encode())
    digest.update(json.dumps({key: os.environ.get(key) for key in
                              ('PYTHONPATH', 'PYTEST_ADDOPTS', 'PYTHONHASHSEED', 'LANG', 'LC_ALL', 'TZ')},
                             sort_keys=True).encode())
    return digest.hexdigest()


def write_json(path, value):
    temporary = path.with_suffix('.tmp')
    temporary.write_text(json.dumps(value, indent=2, ensure_ascii=False) + '\n')
    temporary.replace(path)


def write_report(out, state, catalog):
    lines = ['# RegisterGuard QA report', '', f"Commit `{state['commit']}`",
             f"Input fingerprint `{state['fingerprint']}`", '',
             '| Check | Result | Counts |', '|---|---|---|']
    for name in STAGES:
        result = state['results'].get(name, {'status': 'NOT_RUN'})
        lines.append(f"| {name} | {result['status']} | {result.get('counts', '—')} |")
    lines += ['', f"Catalog: {catalog['course_count']} courses, {catalog['relationship_count']} relationships.",
              f"Structural issues: {len(catalog['issues'])}.",
              'Core and integration suites overlap with python-full. Do not add their counts.',
              'See `catalog.json` for the 20-course source review queue and structural findings.', '',
              '## Open gates', '',
              '- Academic source support and independent reviewer sign-off remain BLOCKED.',
              f"- Browser acceptance: {state['manual_gates']['browser']}. Live provider and pinned Knowledge runtime remain NOT_RUN.",
              '- Automated source references establish linkage only. Academic approval remains with the owners.',
              '- No release approval is implied. Review failed test node IDs in the local JUnit files.', '']
    (out / 'QA_REPORT.md').write_text('\n'.join(lines))
    defects = [{'area': name, 'status': result['status'], 'tests': result.get('failed_tests', []),
                'owner': 'Triage required', 'severity': 'Unassessed',
                'reproduction': f'Rerun the {name} stage using python -m tests.qa --fresh'}
               for name in STAGES for result in [state['results'].get(name, {'status': 'NOT_RUN'})]
               if result['status'] != 'PASS']
    write_json(out / 'defects.json', {'defects': defects, 'open_gates': state['manual_gates'],
                                     'note': 'Failures require triage before being classified as product defects.'})


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path, default=DEFAULT)
    parser.add_argument('--fresh', action='store_true', help='rerun all checks')
    parser.add_argument('--browser', action='store_true', help='also run the real local CourseTree browser regression')
    args = parser.parse_args()
    out = args.output.resolve()
    out.mkdir(parents=True, exist_ok=True)
    checkpoint = out / 'checkpoint.json'
    previous = json.loads(checkpoint.read_text()) if checkpoint.exists() else {}
    stamp = fingerprint()
    results = previous.get('results', {}) if previous.get('fingerprint') == stamp and not args.fresh else {}
    commit = subprocess.check_output(['git', 'rev-parse', 'HEAD'], cwd=ROOT, text=True).strip()
    state = {'commit': commit, 'fingerprint': stamp, 'results': results,
             'manual_gates': {'academic_source_review': 'BLOCKED', 'browser': {'status': 'NOT_RUN'}}}
    catalog = audit()
    write_json(out / 'catalog.json', catalog)
    py = sys.executable
    stages = {
        'qa': [py, '-m', 'pytest', '-q', 'tests/qa'],
        'core': [py, '-m', 'pytest', '-q', 'tests/test_core_safety_review.py', 'tests/test_special_rules.py', 'tests/test_academic_coverage.py', 'tests/test_interface_contract.py'],
        'integration': [py, '-m', 'pytest', '-q', 'tests/test_agent_integration.py', 'tests/test_advisor_product.py', 'tests/test_rg08_api.py', 'tests/test_web_api.py'],
        'python-full': [py, '-m', 'pytest', '-q'],
        'frontend-unit': ['npm', '--prefix', 'frontend', 'run', 'test:unit', '--', '--maxWorkers=2'],
        'frontend-lint': ['npm', '--prefix', 'frontend', 'run', 'lint'],
        'frontend-types': ['npm', '--prefix', 'frontend', 'run', 'typecheck'],
        'frontend-build': ['npm', '--prefix', 'frontend', 'run', 'build'],
    }
    env = os.environ.copy()
    # Test runs must not accidentally make paid provider calls.
    for key in ('DEEPSEEK_API_KEY', 'OPENAI_API_KEY', 'RG08_INDEX'):
        env.pop(key, None)
    env['PYTHONDONTWRITEBYTECODE'] = '1'
    for name, command in stages.items():
        # Frontend dependencies can change independently of the lockfile.
        if name in results and results[name]['status'] == 'PASS' and not name.startswith('frontend'):
            continue
        start = time.monotonic()
        if command[0] == py and importlib.util.find_spec('pytest') is None:
            result = {'status': 'BLOCKED', 'reason': f'pytest unavailable in {py}'}
        elif command[0] == 'npm' and not (ROOT / 'frontend/node_modules').exists():
            result = {'status': 'BLOCKED', 'reason': 'frontend/node_modules unavailable'}
        else:
            if command[0] == py:
                (out / (name + '.xml')).unlink(missing_ok=True)
                command = [*command, f'--junitxml={out / (name + ".xml")}']
            try:
                if command[0] == 'npm':
                    command = npm_command(*command[1:])
                proc = subprocess.run(command, cwd=ROOT, env=env, capture_output=True, text=True, timeout=1800)
                (out / (name + '.log')).write_text(proc.stdout + '\n' + proc.stderr)
                result = {'status': 'PASS' if proc.returncode == 0 else 'FAIL', 'exit_code': proc.returncode}
                if name == 'frontend-unit':
                    match = re.search(r'Tests\s+(\d+) passed', proc.stdout)
                    if match:
                        result['counts'] = {'passed': int(match.group(1))}
                    if proc.returncode:
                        result['failed_files'] = sorted(set(re.findall(r'src/[\w/.-]+\.test\.tsx?', proc.stdout + proc.stderr)))
                if command[0] == py and (out / (name + '.xml')).exists():
                    result['counts'] = {key: sum(int(s.get(key, 0)) for s in ElementTree.parse(out / (name + '.xml')).getroot().iter('testsuite')) for key in ('tests', 'failures', 'errors', 'skipped')}
                    result['failed_tests'] = [f"{t.get('classname')}::{t.get('name')}" for t in
                                              ElementTree.parse(out / (name + '.xml')).getroot().iter('testcase')
                                              if t.find('failure') is not None or t.find('error') is not None]
                if proc.returncode and not result.get('counts'):
                    result['reason'] = 'Process failed before test results were produced. See stage log.'
            except (OSError, subprocess.TimeoutExpired, ElementTree.ParseError) as exc:
                result = {'status': 'BLOCKED', 'reason': type(exc).__name__}
        result['seconds'] = round(time.monotonic() - start, 2)
        results[name] = result
        write_json(checkpoint, state)
        write_report(out, state, catalog)
        print(name, result, flush=True)
    browser = run_browser(env, out) if args.browser else {'status': 'NOT_RUN'}
    state['manual_gates'] = {'academic_source_review': 'BLOCKED', 'browser': browser, 'live_runtime': 'NOT_RUN'}
    write_json(checkpoint, state)
    write_report(out, state, catalog)
    print('browser', browser, flush=True)
    print(f'QA evidence: {out}')
    return 1 if (any(results.get(name, {}).get('status') != 'PASS' for name in STAGES) or catalog['issues']
                 or (args.browser and browser['status'] != 'PASS')) else 0


if __name__ == '__main__':
    raise SystemExit(main())
