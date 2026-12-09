#!/usr/bin/env python3
"""Own the `affected-contract-tests` validation member.

The changed author route selects this member in place of the whole contract
regression when `scripts/lib/test_impact.py` bounds the changed Python
closure. It recomputes that same plan for `--base` and runs exactly its test
modules; a plan without them is an error, never an empty pass.
"""

from __future__ import annotations

import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import profiles  # noqa: E402
from validation_impact import ImpactError, select_impact  # noqa: E402


def main(argv: list[str] | None = None) -> int:
    values = list(sys.argv[1:] if argv is None else argv)
    if len(values) != 2 or values[0] != "--base" or not values[1]:
        print("ERROR: affected_tests.py requires --base <commit>", file=sys.stderr)
        return 2
    try:
        plan = select_impact(values[1], stage="author")
    except ImpactError as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1
    if not plan.affected_tests:
        print(
            "ERROR: the current plan selects no affected test modules; run "
            "the regression profile instead.",
            file=sys.stderr,
        )
        return 1
    print(f"affected test modules: {len(plan.affected_tests)}")
    for module in plan.affected_tests:
        print(f"  {module}")
    sys.stdout.flush()
    return subprocess.run(
        (sys.executable, "-m", "unittest", *plan.affected_tests),
        cwd=profiles.ROOT,
        check=False,
    ).returncode


if __name__ == "__main__":
    raise SystemExit(main())
