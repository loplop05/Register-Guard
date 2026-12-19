"""Run the existing CourseTree browser regression against isolated local servers."""
import os
import shutil
import socket
import subprocess
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


def run_browser(env, out=None):
    chrome = env.get('CHROME_BIN') or shutil.which('google-chrome')
    if not chrome or not (ROOT / 'frontend/node_modules').exists():
        return {'status': 'BLOCKED', 'reason': 'Chrome or frontend dependencies unavailable'}
    for port in (8000, 5175):
        try:
            with socket.socket() as sock:
                sock.bind(('127.0.0.1', port))
        except OSError:
            return {'status': 'BLOCKED', 'reason': f'Port {port} already in use'}
    processes = []
    logs = []
    env = {**env, 'CHROME_BIN': chrome, 'S04_URL': 'http://127.0.0.1:5175/workspace/tree'}
    env.pop('S04_EVIDENCE_DIR', None)
    try:
        for command in ([sys.executable, '-m', 'uvicorn', 'src.api.app:app', '--host', '127.0.0.1', '--port', '8000'],
                        ['node', 'frontend/node_modules/vite/bin/vite.js', '--host', '127.0.0.1', '--port', '5175', '--strictPort', 'frontend']):
            stream = (out / ('browser-' + str(len(logs)) + '.log')).open('w') if out else subprocess.DEVNULL
            if out:
                logs.append(stream)
            processes.append(subprocess.Popen(command, cwd=ROOT, env=env, stdout=stream, stderr=subprocess.STDOUT))
        for url in ('http://127.0.0.1:8000/api/v1/catalog', 'http://127.0.0.1:5175/'):
            deadline = time.monotonic() + 30
            while True:
                if any(p.poll() is not None for p in processes):
                    return {'status': 'BLOCKED', 'reason': 'Local server exited during startup'}
                try:
                    with urllib.request.urlopen(url, timeout=2) as response:
                        if response.status == 200:
                            break
                except (OSError, urllib.error.URLError):
                    pass
                if time.monotonic() > deadline:
                    return {'status': 'BLOCKED', 'reason': 'Local server readiness timed out'}
                time.sleep(.2)
        result = subprocess.run(['node', 'frontend/src/features/course-tree/CourseTree.browser.mjs'],
                                cwd=ROOT, env=env, capture_output=True, text=True, timeout=300)
        if out:
            (out / 'browser-test.log').write_text(result.stdout + '\n' + result.stderr)
        return {'status': 'PASS' if result.returncode == 0 else 'FAIL', 'exit_code': result.returncode}
    except (OSError, subprocess.TimeoutExpired) as exc:
        return {'status': 'BLOCKED', 'reason': type(exc).__name__}
    finally:
        for process in reversed(processes):
            process.terminate()
            try:
                process.wait(timeout=5)
            except subprocess.TimeoutExpired:
                process.kill()
                process.wait()
        for stream in logs:
            stream.close()
