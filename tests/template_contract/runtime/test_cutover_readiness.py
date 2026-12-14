"""Contract tests for A12-PREPARE-CUTOVER readiness guard (SPEC-0058)."""

from __future__ import annotations

import subprocess
import sys
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO_ROOT / "scripts" / "lib"))

import cutover_readiness as cr


class CutoverReadinessTests(unittest.TestCase):
    def test_valid_derived_a12_preparation_plan_passes(self) -> None:
        plan = {
            "stage": "A12",
            "workspace_mode": "derived",
            "git_history_reset_excluded": True,
            "reset_git_history": False,
            "force_push_refs": [],
            "mutation_allowed": False,
            "writer_fence_active": False,
            "worktree_dirty": False,
            "managed_refs": [
                {
                    "ref": "refs/heads/main",
                    "expected_old_oid": "e4d5a0d000000000000000000000000000000000",
                    "observed_oid": "e4d5a0d000000000000000000000000000000000",
                }
            ],
            "cleanup_targets": [".workspace/governance-v6-cutover/rehearsal-tmp"],
        }
        self.assertEqual(cr.validate_cutover_plan(plan), [])

    def test_rejects_git_history_reset_in_derived_workspace(self) -> None:
        plan = {
            "stage": "A12",
            "workspace_mode": "derived",
            "git_history_reset_excluded": True,
            "reset_git_history": True,
            "force_push_refs": ["refs/heads/main"],
            "mutation_allowed": False,
            "writer_fence_active": False,
        }
        codes = {f.code for f in cr.validate_cutover_plan(plan)}
        self.assertIn("DERIVED_HISTORY_RESET_FORBIDDEN", codes)

    def test_rejects_premature_mutation_flags_in_a12(self) -> None:
        plan = {
            "stage": "A12",
            "workspace_mode": "derived",
            "git_history_reset_excluded": True,
            "mutation_allowed": True,
            "writer_fence_active": True,
        }
        codes = {f.code for f in cr.validate_cutover_plan(plan)}
        self.assertIn("PREMATURE_MUTATION_FLAG", codes)

    def test_rejects_oid_drift_dirty_worktree_and_protected_cleanup(self) -> None:
        plan = {
            "stage": "A12",
            "workspace_mode": "derived",
            "git_history_reset_excluded": True,
            "mutation_allowed": False,
            "writer_fence_active": False,
            "worktree_dirty": True,
            "managed_refs": [
                {
                    "ref": "refs/heads/main",
                    "expected_old_oid": "1" * 40,
                    "observed_oid": "2" * 40,
                }
            ],
            "cleanup_targets": [".workspace-memory", ".worktrees/active"],
        }
        codes = {f.code for f in cr.validate_cutover_plan(plan)}
        self.assertIn("DIRTY_WORKTREE", codes)
        self.assertIn("EXPECTED_OID_DRIFT", codes)
        self.assertIn("PROTECTED_PATH_IN_CLEANUP", codes)

    def test_cli_self_check(self) -> None:
        proc = subprocess.run(
            [sys.executable, str(REPO_ROOT / "scripts/lib/cutover_readiness.py")],
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertEqual(proc.returncode, 0)
        self.assertIn("OK", proc.stdout)


if __name__ == "__main__":
    unittest.main()
