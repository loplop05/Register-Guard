"""Print a compact, read-only Git baseline for RegisterGuard alignment work."""

from __future__ import annotations

import argparse
import json
import subprocess
from pathlib import Path


def run_git(repo: Path, *args: str) -> dict[str, object]:
    result = subprocess.run(
        ["git", *args],
        cwd=repo,
        capture_output=True,
        text=True,
        check=False,
    )
    return {
        "command": "git " + " ".join(args),
        "returncode": result.returncode,
        "output": result.stdout.strip(),
        "error": result.stderr.strip(),
    }


def collect(repo: Path) -> dict[str, object]:
    checks = {
        "status": run_git(repo, "status", "--short", "--branch"),
        "head": run_git(repo, "rev-parse", "HEAD"),
        "origin_main": run_git(repo, "rev-parse", "--verify", "origin/main"),
        "branches": run_git(
            repo,
            "for-each-ref",
            "--format=%(refname:short) %(objectname:short) %(subject)",
            "refs/heads",
            "refs/remotes/origin",
        ),
        "integration_diff": run_git(
            repo, "diff", "--name-status", "origin/main...HEAD"
        ),
    }
    return {"repo": str(repo), "checks": checks}


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--repo", default=".", help="Repository path")
    args = parser.parse_args()
    repo = Path(args.repo).resolve()
    print(json.dumps(collect(repo), indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
