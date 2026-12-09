#!/usr/bin/env python3
"""Pre-check the template contract suite as disjoint module groups in parallel.

It discovers the tests the `regression` profile's `contract-tests` leaf runs
(`tests/template_contract`, pattern `test_*.py`), splits the test modules
round-robin into `--jobs` disjoint groups, runs each group in its own
interpreter, and then runs alone, after the pool, every module that declares
`MUTATES_LIVE_TREE = True` because it edits tracked files while it runs. It
reports each group's exit, duration, test count and final status, every
module that failed to import, and the totals, and fails when a group fails or
is killed, a module cannot be imported, nothing is discovered, or the groups
ran a different number of tests than discovery found. It changes nothing.
A `SkipTest` raised in `setUpClass` or `setUpModule` skips tests without
running them and so reads as a count mismatch; skip a whole class with the
`unittest.skip` decorator instead.

Shards do not share one interpreter, so an order-dependent test can behave
differently here; the profile's leaf stays the authoritative gate and this is
a faster pre-check of the same test set.
"""

from __future__ import annotations

import argparse
import re
import subprocess
import sys
import time
import unittest
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

# scripts/ and tests/ trees whose contents its scans read (scripts/lib/test_impact.py).
SOURCE_TREES = ("tests",)

ROOT = Path(__file__).resolve().parents[2]
START = "tests/template_contract"
PATTERN = "test_*.py"
JOBS = 8
RAN = re.compile(r"^Ran (\d+) tests? in ", re.MULTILINE)


def discover(start: str, top: Path) -> tuple[list[str], list[str], list[str], int]:
    """Return parallel modules, serial modules, import failures and the test count.

    A test belongs to the module that defines its class.
    """
    base = Path(start) if Path(start).is_absolute() else top / start
    suite = unittest.TestLoader().discover(
        str(base), pattern=PATTERN, top_level_dir=str(top)
    )
    found: dict[str, int] = {}
    broken: list[str] = []

    def walk(node) -> None:
        for item in node:
            if isinstance(item, unittest.TestSuite):
                walk(item)
            elif type(item).__name__ == "_FailedTest":
                broken.append(item.id().removeprefix("unittest.loader._FailedTest."))
            elif type(item).__name__ == "ModuleSkipped":
                continue
            else:
                module = type(item).__module__
                found[module] = found.get(module, 0) + 1

    walk(suite)
    serial = sorted(
        m for m in found if getattr(sys.modules.get(m), "MUTATES_LIVE_TREE", False)
    )
    parallel = sorted(m for m in found if m not in serial)
    return parallel, serial, sorted(broken), sum(found.values())


def groups(names: list[str], jobs: int) -> list[list[str]]:
    """Split modules round-robin into at most `jobs` disjoint, non-empty groups."""
    jobs = max(1, jobs)
    return [g for g in (names[i::jobs] for i in range(jobs)) if g]


def run_group(group: list[str], top: Path) -> tuple[int, str, float]:
    start = time.monotonic()
    result = subprocess.run(
        [sys.executable, "-m", "unittest", *group],
        cwd=top,
        capture_output=True,
        text=True,
        check=False,
    )
    return result.returncode, result.stderr, time.monotonic() - start


def report(label: str, code: int, err: str, seconds: float) -> int:
    """Print one group's outcome and return the number of tests it ran."""
    counts = RAN.findall(err)
    ran = int(counts[-1]) if counts else 0
    status = next(
        (
            line
            for line in reversed(err.splitlines())
            if line.startswith(("OK", "FAILED"))
        ),
        "no unittest status",
    )
    print(f"{label}: exit {code} {seconds:.1f}s ran {ran} {status}")
    if code:
        for line in err.splitlines():
            if line.startswith(("FAIL: ", "ERROR: ")):
                print(f"  {line}")
        for line in err.splitlines()[-40:]:
            print(f"  | {line}")
    return ran


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=(__doc__ or "").splitlines()[0])
    parser.add_argument("--jobs", type=int, default=JOBS)
    parser.add_argument("--start-directory", default=START)
    parser.add_argument("--top-level-directory", type=Path, default=ROOT)
    args = parser.parse_args(argv)
    if args.jobs < 1:
        parser.error("--jobs must be at least 1")
    top = args.top_level_directory.resolve()
    sys.path.insert(0, str(top))
    parallel, serial, broken, expected = discover(args.start_directory, top)
    parts = groups(parallel, args.jobs)
    begin = time.monotonic()
    with ThreadPoolExecutor(max(1, len(parts))) as pool:
        results = list(pool.map(lambda g: run_group(g, top), parts))
    codes, total = [], 0
    for index, (code, err, seconds) in enumerate(results):
        codes.append(code)
        total += report(f"group {index}", code, err, seconds)
    if serial:
        code, err, seconds = run_group(serial, top)
        codes.append(code)
        total += report(f"serial {serial}", code, err, seconds)
    print(f"import failures: {broken}")
    mismatch = total != expected
    if mismatch:
        print(f"count mismatch: discovered {expected}, ran {total}")
    failed = (
        any(code != 0 for code in codes) or bool(broken) or not expected or mismatch
    )
    wall = time.monotonic() - begin
    modules = len(parallel) + len(serial)
    print(f"modules {modules} tests {total} wall {wall:.1f}s exit {int(failed)}")
    return int(failed)


if __name__ == "__main__":
    sys.exit(main())
