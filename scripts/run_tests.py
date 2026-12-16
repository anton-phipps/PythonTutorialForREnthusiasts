#!/usr/bin/env python3
"""Regenerate the tutorial tests and run them with pytest.

Usage::

    python scripts/run_tests.py              # regenerate + run everything
    python scripts/run_tests.py --no-extract # run the existing tests
    python scripts/run_tests.py -k pandas    # pass a pytest filter
    python scripts/run_tests.py --compile    # syntax-check without executing

The generated tests execute every Python block in document order. They are a
smoke test: the goal is to catch broken examples and API drift, not to prove
statistical correctness.
"""

from __future__ import annotations

import argparse
import compileall
import subprocess
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]
TEST_DIR = REPO_ROOT / "test"
EXTRACTOR = REPO_ROOT / "scripts" / "extract_tests.py"


def run(command: list[str]) -> int:
    print("$", " ".join(command), flush=True)
    return subprocess.call(command, cwd=REPO_ROOT)


def regenerate() -> int:
    return run([sys.executable, str(EXTRACTOR)])


def compile_only() -> int:
    print(f"Compiling {TEST_DIR} ...")
    ok = compileall.compile_dir(str(TEST_DIR), quiet=1)
    return 0 if ok else 1


def run_pytest(extra: list[str]) -> int:
    if not TEST_DIR.exists() or not any(TEST_DIR.glob("*.py")):
        print("No generated tests found. Run without --no-extract first.", file=sys.stderr)
        return 2
    return run([sys.executable, "-m", "pytest", str(TEST_DIR), "-q", *extra])


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--no-extract",
        action="store_true",
        help="Do not regenerate tests before running",
    )
    parser.add_argument(
        "--compile",
        action="store_true",
        help="Only syntax-check the generated tests",
    )
    parser.add_argument(
        "pytest_args",
        nargs=argparse.REMAINDER,
        help="Arguments passed through to pytest (after --)",
    )
    args = parser.parse_args()

    if not args.no_extract:
        code = regenerate()
        if code != 0:
            return code

    if args.compile:
        return compile_only()

    extra = [arg for arg in args.pytest_args if arg != "--"]
    return run_pytest(extra)


if __name__ == "__main__":
    raise SystemExit(main())
