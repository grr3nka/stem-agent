"""Run a task's pytest suite against candidate code and report the pass-rate.

Generated code is never imported into this process - it only ever runs in a
subprocess, in a throwaway temp dir, under a timeout. That's the minimum sandbox;
stronger isolation comes later.
"""

from __future__ import annotations

import re
import shutil
import subprocess
import sys
import tempfile
from functools import lru_cache
from pathlib import Path

from stem.types import EvalResult

TASKS_DIR = Path(__file__).resolve().parent / "tasks"

_PASSED_RE = re.compile(r"(\d+) passed")
_FAILED_RE = re.compile(r"(\d+) failed")
_ERROR_RE = re.compile(r"(\d+) error")


def _count(regex: re.Pattern, text: str) -> int:
    m = regex.search(text)
    return int(m.group(1)) if m else 0


def _run_pytest(workdir: Path, timeout: float) -> subprocess.CompletedProcess:
    return subprocess.run(
        [sys.executable, "-m", "pytest", "tests.py", "-q", "--tb=short", "-p", "no:cacheprovider"],
        cwd=workdir,
        capture_output=True,
        text=True,
        timeout=timeout,
    )


@lru_cache(maxsize=None)
def _total_tests(task_dir: Path) -> int:
    # The denominator. We get it from the reference, which always imports cleanly,
    # so a broken candidate still scores against the real number of tests.
    with tempfile.TemporaryDirectory() as tmp:
        work = Path(tmp)
        shutil.copy(task_dir / "tests.py", work / "tests.py")
        shutil.copy(task_dir / "_reference.py", work / "solution.py")
        out = _run_pytest(work, timeout=60).stdout
    # Count every test the reference collects (passed + failed + errored), so the
    # denominator is the true number of tests even if the reference itself has a bug.
    return _count(_PASSED_RE, out) + _count(_FAILED_RE, out) + _count(_ERROR_RE, out)


def run_tests(solution_code: str, task_dir: Path, timeout: float = 30.0) -> EvalResult:
    total = _total_tests(task_dir)
    with tempfile.TemporaryDirectory() as tmp:
        work = Path(tmp)
        (work / "solution.py").write_text(solution_code)
        shutil.copy(task_dir / "tests.py", work / "tests.py")
        try:
            proc = _run_pytest(work, timeout=timeout)
            output = (proc.stdout + proc.stderr).strip()
        except subprocess.TimeoutExpired:
            return EvalResult(0.0, 0, total, detail=f"timed out after {timeout}s")

    # A broken/empty candidate fails to import -> pytest errors during collection
    # and reports no "passed", so passed stays 0. That's an honest zero, not a crash.
    passed = _count(_PASSED_RE, output)
    score = passed / total if total else 0.0
    return EvalResult(score, passed, total, detail=output)


def _resolve_task(name: str) -> Path:
    p = Path(name)
    return p.resolve() if p.is_dir() else (TASKS_DIR / name).resolve()


def _main(argv: list[str]) -> int:
    import argparse

    parser = argparse.ArgumentParser(description="Grade code against a task's pytest suite.")
    parser.add_argument("task", help="task name (e.g. task_01_roman) or a path")
    group = parser.add_mutually_exclusive_group()
    group.add_argument("--solution", help="path to a solution.py to grade")
    group.add_argument("--empty", action="store_true", help="grade an empty solution (the blank case)")
    args = parser.parse_args(argv)

    task_dir = _resolve_task(args.task)
    if args.empty:
        code, label = "", "empty solution"
    elif args.solution:
        code, label = Path(args.solution).read_text(), args.solution
    else:
        code, label = (task_dir / "_reference.py").read_text(), "reference solution"

    result = run_tests(code, task_dir)
    print(f"task:   {task_dir.name}")
    print(f"graded: {label}")
    print(f"score:  {result.passed}/{result.total} = {result.score:.0%}")
    return 0


if __name__ == "__main__":
    raise SystemExit(_main(sys.argv[1:]))
