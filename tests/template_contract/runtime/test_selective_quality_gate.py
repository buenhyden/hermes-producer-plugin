"""Contract tests for A08-QUALITY-GIT selective quality gate (SPEC-0055)."""

from __future__ import annotations

import subprocess
import sys
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO_ROOT / "scripts" / "lib"))

import selective_quality_gate as sqg


class SelectiveQualityGateTests(unittest.TestCase):
    def test_initial_root_and_truncated_diff_classification(self) -> None:
        init = sqg.classify_git_range(
            before_sha=sqg.ZERO_SHA,
            after_sha="a" * 40,
            has_parent=False,
        )
        self.assertEqual(init.kind, "INITIAL_ROOT")
        self.assertFalse(init.allow_empty_skip)

        trunc = sqg.classify_git_range(
            before_sha="a" * 40,
            after_sha="b" * 40,
            has_parent=True,
            diff_truncated=True,
        )
        self.assertEqual(trunc.kind, "ERROR_TRUNCATED_OR_UNRESOLVED")
        self.assertFalse(trunc.allow_empty_skip)

        missing = sqg.classify_git_range(
            before_sha="a" * 40,
            after_sha="b" * 40,
            has_parent=True,
            base_resolved=False,
        )
        self.assertEqual(missing.kind, "ERROR_TRUNCATED_OR_UNRESOLVED")

    def test_always_concluding_aggregate_verdict(self) -> None:
        ok = sqg.aggregate_ci_verdict(
            planned_required_leaves={"pre-commit", "windows"},
            planned_excluded_leaves={"coverage"},
            observed_jobs=[
                sqg.ObservedJob(leaf_id="pre-commit", status="pass"),
                sqg.ObservedJob(leaf_id="windows", status="pass"),
                sqg.ObservedJob(leaf_id="coverage", status="skipped"),
            ],
        )
        self.assertEqual(ok.outcome, "PASS")
        self.assertEqual(ok.excluded_leaves, ("coverage",))

        req_skip = sqg.aggregate_ci_verdict(
            planned_required_leaves={"pre-commit"},
            planned_excluded_leaves=set(),
            observed_jobs=[sqg.ObservedJob(leaf_id="pre-commit", status="skipped")],
        )
        self.assertEqual(req_skip.outcome, "FAIL")

        unassigned = sqg.aggregate_ci_verdict(
            planned_required_leaves={"pre-commit"},
            planned_excluded_leaves=set(),
            observed_jobs=[
                sqg.ObservedJob(
                    leaf_id="pre-commit",
                    status="fail",
                    runner_id=0,
                    steps_count=0,
                )
            ],
        )
        self.assertEqual(unassigned.outcome, "EXECUTION_UNAVAILABLE")

    def test_content_bound_evidence_reuse(self) -> None:
        base = sqg.EvidenceFingerprint(
            tree_digest="tree-1",
            consumer_closure_digest="closure-1",
            validator_version="1.0.0",
            policy_version="2.0.0",
            os_platform="linux",
            outcome="pass",
        )
        same = sqg.EvidenceFingerprint(
            tree_digest="tree-1",
            consumer_closure_digest="closure-1",
            validator_version="1.0.0",
            policy_version="2.0.0",
            os_platform="linux",
            outcome="not_run",
        )
        self.assertTrue(sqg.can_reuse_evidence(base, same))

        diff_os = sqg.EvidenceFingerprint(
            tree_digest="tree-1",
            consumer_closure_digest="closure-1",
            validator_version="1.0.0",
            policy_version="2.0.0",
            os_platform="windows",
            outcome="not_run",
        )
        self.assertFalse(sqg.can_reuse_evidence(base, diff_os))

        failed_prior = sqg.EvidenceFingerprint(
            tree_digest="tree-1",
            consumer_closure_digest="closure-1",
            validator_version="1.0.0",
            policy_version="2.0.0",
            os_platform="linux",
            outcome="fail",
        )
        self.assertFalse(sqg.can_reuse_evidence(failed_prior, same))

    def test_risk_tier_classification(self) -> None:
        self.assertEqual(
            sqg.classify_change_risk(["docs/03.specs/0055/spec.md"]), "low"
        )
        self.assertEqual(
            sqg.classify_change_risk(["scripts/lib/selective_quality_gate.py"]),
            "medium",
        )
        self.assertEqual(
            sqg.classify_change_risk([".github/workflows/ci-global.yml"]), "high"
        )

    def test_cli_self_check(self) -> None:
        proc = subprocess.run(
            [sys.executable, str(REPO_ROOT / "scripts/lib/selective_quality_gate.py")],
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertEqual(proc.returncode, 0)
        self.assertIn("OK", proc.stdout)


if __name__ == "__main__":
    unittest.main()
