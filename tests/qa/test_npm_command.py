"""Check npm command selection without requiring Windows on Linux."""
import os
import subprocess

import pytest

from tests.qa.__main__ import npm_command


def test_windows_resolves_npm_cmd(monkeypatch):
    path = r'C:\\Program Files\\nodejs\\npm.cmd'
    monkeypatch.setattr('tests.qa.__main__.shutil.which', lambda name: path if name == 'npm.cmd' else None)
    assert npm_command('--prefix', 'frontend', 'run', 'build', windows=True) == [
        path, '--prefix', 'frontend', 'run', 'build'
    ]


def test_windows_missing_npm_is_reported(monkeypatch):
    monkeypatch.setattr('tests.qa.__main__.shutil.which', lambda name: None)
    with pytest.raises(FileNotFoundError):
        npm_command('--version', windows=True)


@pytest.mark.skipif(os.name == 'nt', reason='Linux executable invocation')
def test_linux_keeps_argument_list_and_exit_code():
    command = npm_command('--version', windows=False)
    assert command == ['npm', '--version']
    result = subprocess.run(command, capture_output=True, text=True, timeout=30)
    assert result.returncode == 0
