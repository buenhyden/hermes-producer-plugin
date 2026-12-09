"""Contracts for the parallel contract-suite runner.

On a synthetic suite it splits the modules into disjoint groups that cover
every module once, runs live-tree mutators alone, adds up every test, names
every FAIL and ERROR, and fails the run for a failing test, a killed group, a
module that cannot be imported, an empty discovery or a count mismatch.
"""

from __future__ import annotations

import contextlib
import importlib.util
import io
import subprocess
import sys
import tempfile
import unittest
import unittest.mock
from pathlib import Path

# scripts/ and tests/ trees whose contents its scans read (scripts/lib/test_impact.py).
SOURCE_TREES = ()

ROOT = Path(__file__).resolve().parents[3]
SCRIPT = ROOT / "scripts/qa/contract-shards.py"
_SPEC = importlib.util.spec_from_file_location("contract_shards", SCRIPT)
assert _SPEC is not None and _SPEC.loader is not None
cs = importlib.util.module_from_spec(_SPEC)
_SPEC.loader.exec_module(cs)

PASSING = (
    "import unittest\n\nclass T(unittest.TestCase):\n"
    "    def test_a(self):\n        pass\n\n    def test_b(self):\n        pass\n"
)
FAILING = (
    "import unittest\n\nclass T(unittest.TestCase):\n"
    "    def test_bad(self):\n        self.fail('synthetic')\n"
)
BROKEN = "import module_that_does_not_exist\n"
SKIPPED = "import unittest\n\nraise unittest.SkipTest('module skip')\n"
MUTATING = "MUTATES_LIVE_TREE = True\n" + PASSING


class ShardTests(unittest.TestCase):
    def setUp(self) -> None:
        self._temp = tempfile.TemporaryDirectory()
        self.top = Path(self._temp.name)
        self.suite = self.top / "suite"
        self.suite.mkdir()
        (self.suite / "__init__.py").write_text("", encoding="utf-8")

    def tearDown(self) -> None:
        # In-process runs import the synthetic `suite` package and add its top
        # level to sys.path; drop both so the next temporary suite is fresh.
        for name in [m for m in sys.modules if m == "suite" or m.startswith("suite.")]:
            del sys.modules[name]
        while str(self.top) in sys.path:
            sys.path.remove(str(self.top))
        self._temp.cleanup()

    def write(self, name: str, body: str) -> None:
        (self.suite / f"{name}.py").write_text(body, encoding="utf-8")

    def run_cli(self, *extra: str) -> subprocess.CompletedProcess:
        argv = [sys.executable, str(SCRIPT), "--start-directory", "suite"]
        argv += ["--top-level-directory", str(self.top), *extra]
        return subprocess.run(
            argv, capture_output=True, text=True, check=False, cwd=ROOT, timeout=120
        )

    def test_groups_are_disjoint_and_cover_every_module(self) -> None:
        names = [f"m{i}" for i in range(11)]
        parts = cs.groups(names, 4)
        self.assertEqual(len(parts), 4)
        flat = [n for part in parts for n in part]
        self.assertEqual(sorted(flat), sorted(names))
        self.assertEqual(len(flat), len(set(flat)))
        self.assertEqual(cs.groups(["only"], 8), [["only"]])

    def test_a_passing_suite_counts_every_test(self) -> None:
        for n in range(5):
            self.write(f"test_ok{n}", PASSING)
        result = self.run_cli("--jobs", "3")
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertIn("modules 5 tests 10", result.stdout)
        self.assertEqual(result.stdout.count("group "), 3)

    def test_a_failing_test_fails_the_run_and_is_named(self) -> None:
        self.write("test_ok", PASSING)
        self.write("test_bad", FAILING)
        result = self.run_cli("--jobs", "2")
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("FAIL: test_bad", result.stdout)

    def test_every_failing_test_is_named_beyond_the_tail(self) -> None:
        body = "import unittest\n\nclass T(unittest.TestCase):\n" + "".join(
            f"    def test_bad{i}(self):\n        self.fail('synthetic')\n"
            for i in range(12)
        )
        self.write("test_many", body)
        result = self.run_cli()
        self.assertNotEqual(result.returncode, 0)
        for i in range(12):
            self.assertIn(f"FAIL: test_bad{i} ", result.stdout)

    def test_an_unimportable_module_fails_the_run(self) -> None:
        self.write("test_ok", PASSING)
        self.write("test_broken", BROKEN)
        result = self.run_cli()
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("test_broken", result.stdout.split("import failures:")[1])

    def test_a_module_level_skip_is_not_an_import_failure(self) -> None:
        self.write("test_ok", PASSING)
        self.write("test_skipped", SKIPPED)
        result = self.run_cli()
        self.assertEqual(result.returncode, 0, result.stdout)
        self.assertIn("import failures: []", result.stdout)

    def test_only_the_leaf_pattern_is_discovered(self) -> None:
        self.write("test_ok", PASSING)
        self.write("testing_helpers", FAILING)
        result = self.run_cli()
        self.assertEqual(result.returncode, 0, result.stdout)
        self.assertIn("modules 1 tests 2", result.stdout)

    def test_a_live_tree_mutator_runs_alone_after_the_pool(self) -> None:
        self.write("test_ok", PASSING)
        self.write("test_mutating", MUTATING)
        result = self.run_cli("--jobs", "4")
        self.assertEqual(result.returncode, 0, result.stdout)
        self.assertIn("serial ['suite.test_mutating']", result.stdout)
        self.assertIn("modules 2 tests 4", result.stdout)

    def test_a_killed_group_fails_the_run(self) -> None:
        self.write("test_ok", PASSING)
        self.write("test_ok2", PASSING)
        ok = "Ran 2 tests in 0.1s\n\nOK\n"
        # The killed group reports a full count, so only its exit code fails it.
        outcomes = iter([(0, ok, 0.1), (-9, ok, 0.1)])
        with (
            unittest.mock.patch.object(cs, "run_group", lambda g, t: next(outcomes)),
            contextlib.redirect_stdout(io.StringIO()),
        ):
            code = cs.main(["--jobs", "2", "--start-directory", "suite",
                            "--top-level-directory", str(self.top)])  # fmt: skip
        self.assertEqual(code, 1)

    def test_fewer_tests_than_discovered_fails_the_run(self) -> None:
        self.write("test_ok", PASSING)
        short = (0, "Ran 1 test in 0.1s\n\nOK\n", 0.1)
        with (
            unittest.mock.patch.object(cs, "run_group", lambda g, t: short),
            contextlib.redirect_stdout(io.StringIO()),
        ):
            code = cs.main(["--start-directory", "suite", "--top-level-directory",
                            str(self.top)])  # fmt: skip
        self.assertEqual(code, 1)

    def test_jobs_below_one_are_refused(self) -> None:
        self.write("test_ok", PASSING)
        for jobs in ("0", "-1"):
            result = self.run_cli("--jobs", jobs)
            self.assertEqual(result.returncode, 2, result.stderr)

    def test_an_empty_discovery_fails_the_run(self) -> None:
        result = self.run_cli()
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("modules 0 tests 0", result.stdout)


if __name__ == "__main__":
    unittest.main()
