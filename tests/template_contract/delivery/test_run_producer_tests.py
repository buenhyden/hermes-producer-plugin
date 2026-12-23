"""Contract tests for scripts/qa/run-producer-tests.py."""

from __future__ import annotations

import importlib.util
from pathlib import Path
import unittest

# scripts/ and tests/ trees whose contents its scans read (scripts/lib/test_impact.py).
SOURCE_TREES = ()

ROOT = Path(__file__).resolve().parents[3]
RUNNER_PATH = ROOT / "scripts/qa/run-producer-tests.py"


def _load_runner():
    spec = importlib.util.spec_from_file_location("run_producer_tests", RUNNER_PATH)
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


class RunProducerTestsContractTests(unittest.TestCase):
    def test_tiers_cover_all_root_producer_modules(self) -> None:
        runner = _load_runner()
        self.assertEqual(8, len(runner.ALL_ROOT_MODULES))
        self.assertIn("test_reuse_licensing", runner.ALL_ROOT_MODULES)
        self.assertIn("test_install_producer_windows", runner.ALL_ROOT_MODULES)
        self.assertEqual(5, len(runner.PURE_UNIT_TARGETS))
        self.assertEqual(3, len(runner.FAST_FS_TARGETS))
        self.assertEqual(
            (*runner.PURE_UNIT_TARGETS, *runner.FAST_FS_TARGETS),
            runner.UNIT_TARGETS,
        )
        self.assertEqual(8, len(runner.UNIT_TARGETS))
        self.assertEqual(runner.PURE_UNIT_TARGETS, runner.targets_for_tier("pure"))
        self.assertEqual(runner.FAST_FS_TARGETS, runner.targets_for_tier("fs"))
        self.assertIn(
            "test_install_producer_windows.SaclFixtureTests",
            runner.UNIT_TARGETS,
        )
        self.assertEqual(
            ("test_install_producer_windows.WindowsStagingTests",),
            runner.NTFS_TARGETS,
        )
        self.assertEqual(
            ("test_install_producer_windows.PrivilegedSaclCopyTests",),
            runner.SACL_TARGETS,
        )

    def test_coverage_include_lists_all_seven_root_modules(self) -> None:
        runner = _load_runner()
        self.assertEqual(7, len(runner.COVERAGE_INCLUDE_MODULES))
        for filename in runner.COVERAGE_INCLUDE_MODULES:
            self.assertTrue((ROOT / filename).is_file(), f"missing {filename}")

    def test_build_unittest_command_with_coverage(self) -> None:
        runner = _load_runner()
        cmd = runner.build_unittest_command("all", python_exe="python", coverage=True)
        self.assertEqual(
            ["python", "-m", "coverage", "run"],
            cmd[:4],
        )
        self.assertTrue(cmd[4].startswith("--include="))
        self.assertIn("build_review_bundle.py", cmd[4])
        self.assertIn("test_reuse_licensing", cmd)

    def test_attester_tier_discovers_the_whole_linux_suite(self) -> None:
        runner = _load_runner()
        self.assertEqual(
            ["python", "-B", runner.ATTESTER_SUITE],
            runner.build_attester_command("python"),
        )
        suite = (ROOT / runner.ATTESTER_SUITE).parent
        self.assertTrue((suite / "test_attester.py").is_file())
        self.assertEqual(0, runner.main(["--tier", "attester", "--dry-run"]))

    def test_dry_run_unit_and_all_coverage_succeed(self) -> None:
        runner = _load_runner()
        self.assertEqual(0, runner.main(["--tier", "pure", "--dry-run"]))
        self.assertEqual(0, runner.main(["--tier", "fs", "--dry-run"]))
        self.assertEqual(0, runner.main(["--tier", "unit", "--dry-run"]))
        self.assertEqual(
            0,
            runner.main(
                [
                    "--tier",
                    "all",
                    "--sacl",
                    "--coverage",
                    "--threshold",
                    "75",
                    "--dry-run",
                ]
            ),
        )


if __name__ == "__main__":
    unittest.main()
