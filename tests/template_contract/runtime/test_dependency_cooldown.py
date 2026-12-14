"""Contract tests for A09-RUNNERS-BOTS dependency cooldown & bot trust (SPEC-0056)."""

from __future__ import annotations

import subprocess
import sys
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO_ROOT / "scripts" / "lib"))

import dependency_cooldown as dc


class DependencyCooldownTests(unittest.TestCase):
    def setUp(self) -> None:
        self.policy = dc.load_dependency_policy(REPO_ROOT)

    def test_live_policy_defaults_and_runner_boundary(self) -> None:
        self.assertEqual(self.policy["schema_version"], "1.0.0")
        self.assertEqual(self.policy["patch_days"], 7)
        self.assertEqual(self.policy["minor_days"], 7)
        self.assertEqual(self.policy["major_days"], 14)
        self.assertEqual(self.policy["security_days"], 0)
        self.assertEqual(self.policy["trusted_default_days"], 2)
        self.assertFalse(self.policy["runner_boundary"]["self_hosted_registered"])
        self.assertEqual(
            self.policy["runner_boundary"]["public_derived_runner"], "github-hosted"
        )

    def test_priority_security_major_trusted_and_standard(self) -> None:
        sec = dc.evaluate_cooldown(
            policy=self.policy,
            ecosystem="pip",
            package="urllib3",
            update_type="minor",
            observed_at="2026-12-14T00:00:00Z",
            released_at="2026-12-14T00:00:00Z",
            timestamp_source="pypi",
            verified_advisory_id="GHSA-0000-0000-0001",
            verified_fixed_version=True,
        )
        self.assertEqual(sec.decision, "ALLOW_REVIEW")
        self.assertEqual(sec.required_days, 0)
        self.assertFalse(sec.auto_merge_allowed)

        trusted = [
            dc.TrustedEntry(
                ecosystem="pip",
                package="ruff",
                allowed_update_types=("patch", "minor"),
                owner="Platform Engineer",
                reason="Core linter",
                expires_at="2027-01-01T00:00:00Z",
                days=2,
            )
        ]
        # Trusted entry cannot lower major below 14d
        maj = dc.evaluate_cooldown(
            policy=self.policy,
            ecosystem="pip",
            package="ruff",
            update_type="major",
            observed_at="2026-12-14T00:00:00Z",
            released_at="2026-12-10T00:00:00Z",
            timestamp_source="pypi",
            trusted_entries=trusted,
        )
        self.assertEqual(maj.decision, "WAIT_COOLDOWN")
        self.assertEqual(maj.required_days, 14)

        # Trusted minor after 3 days passes 2d cooldown
        tr_ok = dc.evaluate_cooldown(
            policy=self.policy,
            ecosystem="pip",
            package="ruff",
            update_type="minor",
            observed_at="2026-12-14T00:00:00Z",
            released_at="2026-12-11T00:00:00Z",
            timestamp_source="pypi",
            trusted_entries=trusted,
        )
        self.assertEqual(tr_ok.decision, "ALLOW_REVIEW")
        self.assertEqual(tr_ok.required_days, 2)

    def test_rejects_untrusted_timestamp_future_and_mutated_digest(self) -> None:
        oci = dc.evaluate_cooldown(
            policy=self.policy,
            ecosystem="docker",
            package="python",
            update_type="digest",
            observed_at="2026-12-14T00:00:00Z",
            released_at="2026-12-01T00:00:00Z",
            timestamp_source="oci_image_created_annotation",
        )
        self.assertEqual(oci.decision, "BLOCK_UNVERIFIED")

        fut = dc.evaluate_cooldown(
            policy=self.policy,
            ecosystem="pip",
            package="pytest",
            update_type="minor",
            observed_at="2026-12-14T00:00:00Z",
            released_at="2026-12-20T00:00:00Z",
            timestamp_source="pypi",
        )
        self.assertEqual(fut.decision, "BLOCK_UNVERIFIED")

        mut = dc.evaluate_cooldown(
            policy=self.policy,
            ecosystem="github-actions",
            package="actions/checkout",
            update_type="digest",
            observed_at="2026-12-14T00:00:00Z",
            released_at="2026-11-01T00:00:00Z",
            timestamp_source="github_release",
            digest_changed_on_same_tag=True,
        )
        self.assertEqual(mut.decision, "BLOCK_UNVERIFIED")

    def test_bot_actor_cannot_bypass_checks_or_expose_fork_secrets(self) -> None:
        fork_block = dc.verify_bot_actor_boundary(
            actor="dependabot[bot]",
            is_fork=True,
            requests_secrets=True,
            required_checks_passed=True,
        )
        self.assertFalse(fork_block.allowed)

        bypass_block = dc.verify_bot_actor_boundary(
            actor="github-actions[bot]",
            is_fork=False,
            requests_secrets=False,
            required_checks_passed=False,
        )
        self.assertFalse(bypass_block.allowed)

    def test_cli_self_check(self) -> None:
        proc = subprocess.run(
            [sys.executable, str(REPO_ROOT / "scripts/lib/dependency_cooldown.py")],
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertEqual(proc.returncode, 0)
        self.assertIn("OK", proc.stdout)


if __name__ == "__main__":
    unittest.main()
